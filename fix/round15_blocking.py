#!/usr/bin/env python3
"""Round-15 (audit round 9) BLOCKING + minor data fixes.

Scope: 2025/2026 source + academic-v2 (tab1/tab2/slots/tab3/tab4/
position/label/topic-pair) + handwriting.json only. No
language-lab.js/index/docs, no commit. Idempotent: exact-match
edits are no-ops once applied; corpus rules (tab2 attestation,
tab4 rebuilds, guided assembly) find nothing on re-run.

Run: python3 fix/round15_blocking.py && python3 fix/cloze_assembly.py \
  && python3 fix/round3_exercises.py && python3 fix/round3b_frames.py \
  && python3 fix/round7_vocab_hints.py && python3 fix/round15_blocking.py \
  && node fix/round13_check_fail.mjs && python3 fix/round15_blocking.py \
  && node check.js
(round15 runs last so its tab2-attestation, guided-assembly and
tab4-rebuild rules see the final slot sentences; round8 is omitted
because it can write lab-topics.js, outside this task's scope.)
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

def V(year, de, idx1, gloss=None, **kw):
    vocab(year, de, idx1 - 1, **kw)
    if gloss is not None:
        v = PROMPTS[(year, de)]["tab2_vocabulary"][idx1 - 1]
        if v["vi"] != gloss:
            v["vi"] = gloss
            bump("vocab_gloss")


def pitfall(year, de, idx, text):
    tab1_list(year, de, "pitfalls", idx, text)


def rebuild(year, de, *stances):
    for sid in stances or tuple(SRC[year][de]["stances"]):
        set_position(year, de, sid, rebuild=True)


def set_route(year, de, stance, section, route, slot, **kw):
    set_rec(year, de, stance, section, route, slot, **kw)


def idea_replace(year, de, old_idea, new_idea, stances=None):
    for stance, section, route, slot in all_records(year, de, stances):
        r = rec(year, de, stance, section, route, slot)
        if r["idea"] == old_idea:
            r["idea"] = new_idea
            touched.append((year, de, stance, section, route, slot))
            bump("idea_exact")

# =====================================================================
# 2025 BLOCKING
# =====================================================================
# --- de19 agree: narrow digital evidence for a general claim.
# Broaden intro/body2 evidence to recent training, questioning
# routines and a non-digital example, in every agree route copy. ---
AG19 = {"agree"}
rebuild(2025, "de19", "agree")
replace_matching(
    2025, "de19",
    "Although older leaders may bring valuable experience, I agree "
    "that younger leaders would generally be better, because they "
    "are more likely to bring recent technical knowledge, "
    "adaptability and openness to new ways of working.",
    en="Although older leaders may bring valuable experience, I "
       "agree that younger leaders would generally be better, "
       "because they are more likely to bring recent training, "
       "adaptability and openness to new ways of working.",
    vi="Dù lãnh đạo lớn tuổi có thể có kinh nghiệm quý giá, tôi "
       "đồng ý rằng lãnh đạo trẻ nhìn chung sẽ tốt hơn, vì họ dễ "
       "mang lại đào tạo cập nhật, khả năng thích nghi và sự cởi "
       "mở với cách làm việc mới.",
    words=["younger leaders would generally be better",
           "openness to new ways of working"],
    stances=AG19)
replace_matching(
    2025, "de19",
    "A younger candidate with recent experience in digital "
    "services may bring skills that are especially relevant to a "
    "changing organisation.",
    en="Younger leaders are also more likely to have recent "
       "training and to question routines that longer-serving "
       "colleagues may treat as fixed.",
    vi="Lãnh đạo trẻ cũng dễ có đào tạo cập nhật hơn và chất vấn "
       "những thói quen mà đồng nghiệp lâu năm có thể coi là cố "
       "định.",
    words=["recent training", "question routines"],
    structure="Younger leaders are also more likely to have "
              "[đào tạo cập nhật] and to question [thói quen cố "
              "định].",
    stances=AG19)
for old, en, vi, words in [
    ("When fresh ideas are combined with sound judgement, a "
     "younger leader can help an organisation test new services "
     "and adapt its strategy.",
     "When fresh ideas are combined with sound judgement, a "
     "younger leader can help an organisation test new approaches "
     "and adapt its strategy.",
     "Khi ý tưởng mới đi cùng phán đoán vững vàng, lãnh đạo trẻ "
     "có thể giúp tổ chức thử nghiệm cách làm mới và điều chỉnh "
     "chiến lược.",
     ["sound judgement", "test new approaches"]),
    ("By testing new services in this way, an organisation can "
     "learn what customers actually want before committing large "
     "resources to them.",
     "By testing new approaches in this way, an organisation can "
     "learn what staff and customers actually need before "
     "committing large resources to them.",
     "Bằng cách thử nghiệm cách làm mới như vậy, một tổ chức có "
     "thể biết nhân viên và khách hàng thực sự cần gì trước khi "
     "dành nguồn lực lớn cho chúng.",
     ["testing new approaches", "actually need"]),
    ("For example, a young founder who has built a digital "
     "product may understand its users well enough to lead an "
     "early-stage technology business.",
     "For example, a younger hospital manager who has recently "
     "trained in service design may reorganise appointment "
     "scheduling so that patients wait less and staff time is "
     "used better.",
     "Ví dụ, một quản lý bệnh viện trẻ vừa được đào tạo về thiết "
     "kế dịch vụ có thể sắp xếp lại lịch hẹn để bệnh nhân chờ ít "
     "hơn và thời gian nhân viên được dùng tốt hơn.",
     ["younger hospital manager", "appointment scheduling"]),
    ("A younger candidate with practical digital experience may "
     "recognise ways to simplify services that established "
     "procedures have made unnecessarily slow.",
     "A younger candidate with recent training may recognise ways "
     "to simplify procedures that established routines have made "
     "unnecessarily slow.",
     "Ứng viên trẻ có đào tạo cập nhật có thể nhận ra cách đơn "
     "giản hóa thủ tục mà thói quen lâu năm đã khiến chậm chạp "
     "không cần thiết.",
     ["recent training", "simplify procedures"]),
    ("By comparing user behaviour with operational data, this "
     "leader can test changes before committing the organisation "
     "to an expensive redesign.",
     "By comparing feedback from staff and customers with "
     "operational data, this leader can test changes before "
     "committing the organisation to an expensive redesign.",
     "Bằng cách đối chiếu phản hồi của nhân viên và khách hàng "
     "với dữ liệu vận hành, người lãnh đạo này có thể thử thay "
     "đổi trước khi đầu tư tái thiết kế tốn kém.",
     ["feedback from staff and customers", "test changes"]),
    ("For example, a manager who has built online booking systems "
     "might pilot a shorter application process at one branch "
     "before expanding it.",
     "For example, a younger manager might pilot a shorter "
     "application process at one branch, measure the result and "
     "expand it only if waiting times fall.",
     "Ví dụ, một quản lý trẻ có thể thử quy trình đăng ký ngắn "
     "hơn ở một chi nhánh, đo kết quả và chỉ nhân rộng nếu thời "
     "gian chờ giảm.",
     ["younger manager", "waiting times fall"]),
    ("For example, a newly promoted team leader could invite "
     "engineers and customer-service staff to trial a product "
     "feature and report problems.",
     "For example, a newly promoted team leader could invite "
     "frontline staff to trial a new rota and report problems "
     "before it is adopted across the organisation.",
     "Ví dụ, trưởng nhóm mới được thăng chức có thể mời nhân "
     "viên tuyến đầu thử lịch làm việc mới và báo vấn đề trước "
     "khi áp dụng trong toàn tổ chức.",
     ["newly promoted team leader", "trial a new rota"]),
]:
    replace_matching(2025, "de19", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(',')[0]} — cụm then "
                               f"chốt: {words[0]}.",
                     stances=AG19)
route_label(2025, "de19", "agree", "body2", "g7_full_young_digital",
            "Thay thế 1 — ứng viên trẻ có đào tạo cập nhật có thể "
            "nhận ra cách đơn giản hóa thủ tục mà thói quen lâu "
            "năm đã khiến chậm chạp")
set_position(
    2025, "de19", "agree",
    pos="Dù lãnh đạo lớn tuổi có thể có kinh nghiệm quý giá, tôi "
        "đồng ý rằng lãnh đạo trẻ nhìn chung tốt hơn, vì họ mang "
        "lại đào tạo cập nhật, khả năng thích nghi và sự cởi mở "
        "với cách làm việc mới.")

# --- de35 completely_agree: zero-impact redefinition. Responsible
# is not "leaving a place intact"; the impossibility claim now
# rests on induced demand / market selection / unverifiable chains
# defeating preservation of culture AND environment together. ---
CA35 = {"completely_agree"}
rebuild(2025, "de35", "completely_agree")
set_position(
    2025, "de35", "completely_agree",
    pos="Hoàn toàn đồng ý không thể là khách du lịch có trách "
        "nhiệm theo nghĩa bảo tồn cả văn hóa lẫn môi trường: "
        "thành công của du lịch tự nó kéo thêm khách và hạ tầng, "
        "thị trường chọn lọc văn hóa để bán, và du khách không "
        "kiểm chứng được chuỗi dịch vụ mình tài trợ.")
for old, en, vi, words in [
    ("Preserving a place means leaving its culture and "
     "environment intact, yet every visitor needs transport, "
     "water, food and waste disposal that the place must supply.",
     "Successful tourism also induces more tourism: a destination "
     "marketed as well preserved attracts further visitors, "
     "flights and building, so total pressure on water, land and "
     "residents grows rather than falls.",
     "Du lịch thành công cũng kéo theo thêm du lịch: điểm đến "
     "được quảng bá là bảo tồn tốt thu hút thêm khách, chuyến bay "
     "và xây dựng, nên tổng áp lực lên nước, đất và cư dân tăng "
     "thay vì giảm.",
     ["induces more tourism", "total pressure"]),
    ("Reducing that consumption does not remove it, so the "
     "visitor still fails the standard of preserving both "
     "culture and environment.",
     "One careful visitor therefore cannot preserve the place, "
     "because the visit helps sustain the demand and "
     "infrastructure that keep transforming it.",
     "Vì vậy một du khách cẩn thận không thể bảo tồn nơi đó, vì "
     "chuyến đi giúp duy trì nhu cầu và hạ tầng tiếp tục biến đổi "
     "nó.",
     ["cannot preserve the place", "sustain the demand"]),
    ("Visitors also cannot preserve a culture by consuming it, "
     "because their presence changes what residents produce, "
     "perform and prioritise.",
     "Visitors also cannot preserve a culture while a market for "
     "their spending rewards residents for changing what they "
     "produce, perform and prioritise.",
     "Du khách cũng không thể bảo tồn một nền văn hóa trong khi "
     "thị trường chi tiêu của họ thưởng cho cư dân vì thay đổi "
     "những gì họ sản xuất, trình diễn và ưu tiên.",
     ["cannot preserve a culture", "market for their spending"]),
    ("The culture that survives is therefore selected by the "
     "market for visitors, not preserved on the community's own "
     "terms.",
     "What survives is therefore selected for sale to visitors, "
     "which is the opposite of preserving the culture on the "
     "community's own terms.",
     "Vì vậy những gì còn lại được chọn để bán cho du khách, "
     "ngược với việc bảo tồn văn hóa theo điều kiện của chính "
     "cộng đồng.",
     ["selected for sale", "community's own terms"]),
    ("This disconnect limits how far an individual can claim "
     "that the entire journey meets a demanding environmental "
     "standard.",
     "Choosing a careful operator cannot offset that structural "
     "harm, because the flight and infrastructure remain part of "
     "what the visit finances.",
     "Chọn đơn vị vận hành cẩn thận không bù được tổn hại cấu "
     "trúc đó, vì chuyến bay và hạ tầng vẫn là một phần của "
     "những gì chuyến đi tài trợ.",
     ["cannot offset", "structural harm"]),
    ("No choice made at the table can make that hidden chain "
     "responsible, which is why individual goodwill cannot "
     "deliver responsible tourism.",
     "No choice made at the table can verify or govern that "
     "hidden chain, so the visitor cannot know that the visit "
     "preserves either the culture or the environment.",
     "Không lựa chọn nào tại bàn ăn kiểm chứng hay kiểm soát "
     "được chuỗi ẩn đó, nên du khách không thể biết chuyến đi có "
     "bảo tồn văn hóa hay môi trường hay không.",
     ["verify or govern", "hidden chain"]),
]:
    replace_matching(2025, "de35", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(',')[0]} — cụm then "
                               f"chốt: {words[0]}.",
                     stances=CA35)
route_label(2025, "de35", "completely_agree", "body1", "primary",
            "Chính — du lịch thành công kéo thêm khách và hạ tầng, "
            "tổng áp lực tăng thay vì giảm")

# --- de44 view_b: money criterion + "these benefits therefore"
# non sequitur. Replace with an explicit criterion: an important
# societal role would need a function society depends on and
# cannot readily obtain elsewhere; sport's benefits are optional,
# participant-bound and substitutable. ---
VB44 = {"view_b_stronger"}
rebuild(2025, "de44", "view_b_stronger")
for old, en, vi, words in [
    ("I regard sport as nothing more than a leisure activity for "
     "some people, because its benefits are personal rather than "
     "an important role in society as a whole.",
     "I regard sport as nothing more than a leisure activity for "
     "some people, because society does not depend on it in the "
     "way it depends on education, healthcare or transport, and "
     "its benefits can be obtained in other ways.",
     "Tôi coi thể thao chỉ là hoạt động giải trí đối với một số "
     "người, vì xã hội không phụ thuộc vào nó như phụ thuộc vào "
     "giáo dục, y tế hay giao thông, và lợi ích của nó có thể "
     "đạt được bằng cách khác.",
     ["nothing more than a leisure activity",
      "does not depend on it"]),
    ("Some critics argue that the massive amounts of money "
     "invested in sports could be better spent on healthcare, "
     "education, or poverty reduction.",
     "Participation is also optional and uneven: many people "
     "never play or watch sport, yet their health, friendships "
     "and standing in the community do not depend on it.",
     "Tham gia thể thao cũng là tự chọn và không đồng đều: nhiều "
     "người không bao giờ chơi hay xem thể thao, nhưng sức khỏe, "
     "tình bạn và vị thế cộng đồng của họ không phụ thuộc vào nó.",
     ["optional and uneven", "never play or watch sport"]),
    ("These benefits therefore remain personal and recreational, "
     "rather than evidence of an important role in society as a "
     "whole.",
     "The health and social benefits claimed for sport are also "
     "substitutable, since walking, dancing, volunteering and "
     "other clubs can provide exercise, discipline and "
     "companionship without competitive games.",
     "Lợi ích sức khỏe và xã hội được gán cho thể thao cũng có "
     "thể thay thế, vì đi bộ, khiêu vũ, tình nguyện và các câu "
     "lạc bộ khác có thể mang lại vận động, kỷ luật và giao lưu "
     "mà không cần trò chơi thi đấu.",
     ["also substitutable", "without competitive games"]),
    ("Sport is sometimes viewed as a distraction rather than a "
     "meaningful contribution to societal progress.",
     "A pastime whose absence would leave essential institutions "
     "intact, and whose benefits other activities can replace, "
     "is leisure for its enthusiasts rather than an important "
     "role in society.",
     "Một trò tiêu khiển mà sự vắng mặt của nó vẫn để các thể "
     "chế thiết yếu nguyên vẹn, và lợi ích của nó hoạt động khác "
     "thay thế được, là giải trí cho người yêu thích chứ không "
     "phải vai trò quan trọng trong xã hội.",
     ["essential institutions intact", "leisure for its "
      "enthusiasts"]),
    ("A government facing urgent housing or healthcare shortages "
     "may be criticised for directing a very large budget "
     "towards a short sporting event.",
     "For example, a town whose football club closed would lose "
     "a popular pastime, but its schools, clinics and workplaces "
     "would continue to serve everyone, including residents who "
     "never attended a match.",
     "Ví dụ, một thị trấn đóng cửa câu lạc bộ bóng đá sẽ mất một "
     "trò tiêu khiển phổ biến, nhưng trường học, phòng khám và "
     "nơi làm việc vẫn phục vụ mọi người, kể cả cư dân không bao "
     "giờ xem trận đấu nào.",
     ["popular pastime", "never attended a match"]),
]:
    replace_matching(2025, "de44", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(',')[0]} — cụm then "
                               f"chốt: {words[0]}.",
                     stances=VB44)
route_label(2025, "de44", "view_b_stronger", "body2", "primary",
            "Chính — tham gia tự chọn, lợi ích thay thế được, xã "
            "hội không phụ thuộc vào thể thao")

# --- de46 integrated position VI: "tăng cả hai phía" reads as
# strengthening crime too. ---
set_position(
    2025, "de46", "integrated",
    pos="Công nghệ vừa hỗ trợ phòng ngừa và điều tra vừa tạo cơ "
        "hội tội phạm mạng; chính sách cần phát huy công cụ phòng "
        "ngừa đồng thời tăng cường bảo vệ số và thực thi pháp "
        "luật.",
    rebuild=True)

# --- de56 largely (both): STEM narrows scientific research;
# maximise is an unsupported superlative; tab4 "dành riêng" +
# added fields (food/environment) contradict largely+exceptions. ---
for old, en, vi, words in [
    ("Concentrating a larger share of scarce research funding in "
     "STEM could accelerate medical and technological advances "
     "with clear public benefits.",
     "Reserving most scarce research funding for scientific "
     "research, while retaining the exceptions above, could "
     "accelerate medical and technological advances with clear "
     "public benefits.",
     "Dành phần lớn ngân sách nghiên cứu khan hiếm cho nghiên "
     "cứu khoa học, đồng thời giữ các ngoại lệ trên, có thể đẩy "
     "nhanh các tiến bộ y tế và công nghệ mang lại lợi ích công "
     "rõ ràng.",
     ["most scarce research funding", "scientific research"]),
    ("By directing limited funds towards STEM fields, governments "
     "can maximise the social return on public investment.",
     "Supporters argue that directing limited funds towards "
     "scientific research can increase the public return on "
     "that investment.",
     "Người ủng hộ cho rằng hướng ngân sách hạn chế vào nghiên "
     "cứu khoa học có thể tăng lợi ích công từ khoản đầu tư đó.",
     ["scientific research", "public return"]),
]:
    replace_matching(2025, "de56", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(',')[0]} — cụm then "
                               f"chốt: {words[0]}.",
                     stances={"largely_agree", "largely_disagree"})
route_label(2025, "de56", "largely_disagree", "body1", "primary",
            "Chính — người ủng hộ cho rằng hướng ngân sách vào "
            "khoa học tăng lợi ích công")
rebuild(2025, "de56", "largely_agree", "largely_disagree")

# --- de67 view_b: view is focus ONLY on certain species; the
# conclusion's "basic protection" for others is integrated drift.
# Also wildlife gloss includes plants (tab2 section below). ---
VB67 = {"view_b_stronger"}
rebuild(2025, "de67", "view_b_stronger")
set_position(
    2025, "de67", "view_b_stronger",
    pos="Nguồn lực bảo tồn hạn chế nên chỉ tập trung vào những "
        "loài có nguy cơ tuyệt chủng cao nhất, thay vì dàn trải "
        "cho mọi loài.",
    label="Quan điểm B mạnh hơn: chỉ tập trung loài nguy cơ cao "
          "nhất")
for old, en, vi, words in [
    ("While some emphasise connections between species as a "
     "reason to protect all wildlife, I believe limited "
     "conservation resources should focus on species facing the "
     "greatest extinction risk.",
     "While some emphasise connections between species as a "
     "reason to protect all wildlife, I believe limited "
     "conservation resources should focus only on species facing "
     "the greatest extinction risk.",
     "Dù một số người nhấn mạnh mối liên hệ giữa các loài để ủng "
     "hộ bảo vệ mọi động vật hoang dã, tôi tin nguồn lực bảo tồn "
     "hạn chế nên chỉ tập trung vào những loài có nguy cơ tuyệt "
     "chủng cao nhất.",
     ["focus only on species", "greatest extinction risk"]),
    ("I believe that limited conservation resources should focus "
     "on endangered species facing imminent extinction.",
     "I believe that limited conservation resources should focus "
     "only on endangered species facing imminent extinction.",
     "Tôi cho rằng nguồn lực bảo tồn hạn chế nên chỉ tập trung "
     "vào các loài có nguy cơ tuyệt chủng đối mặt với nguy hiểm "
     "sắp xảy ra.",
     ["focus only on", "imminent extinction"]),
    ("On balance, limited conservation resources should be "
     "concentrated on species facing the greatest risk of "
     "extinction because targeted protection can produce "
     "stronger outcomes, even though other wildlife still "
     "deserves basic protection.",
     "On balance, limited conservation resources should be "
     "concentrated only on species facing the greatest risk of "
     "extinction, because spreading them across every species "
     "would save fewer of those closest to disappearing.",
     "Xét tổng thể, nên chỉ tập trung nguồn lực bảo tồn vào "
     "những loài có nguy cơ tuyệt chủng cao nhất, vì dàn trải "
     "cho mọi loài sẽ cứu được ít loài sắp biến mất hơn.",
     ["concentrated only on species", "spreading them across "
      "every species"]),
]:
    replace_matching(2025, "de67", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(',')[0]} — cụm then "
                               f"chốt: {words[0]}.",
                     stances=VB67)

# --- de70 largely_disagree: "permanently free" strawman (the
# question sets no duration) + conclusion drops largely. ---
LD70 = {"largely_disagree"}
rebuild(2025, "de70", "largely_disagree")
set_position(
    2025, "de70", "largely_disagree",
    pos="Bảo đảm chỗ ở cơ bản nhưng phần lớn không đồng ý chính "
        "phủ cung cấp nhà miễn phí cho mọi người không đủ khả "
        "năng chi trả; hỗ trợ nên điều chỉnh theo nhu cầu và hoàn "
        "cảnh.",
    label="Phần lớn không đồng ý: hỗ trợ theo nhu cầu thay nhà "
          "miễn phí cho mọi người")
for old, en, vi, words in [
    ("Although governments should ensure access to basic shelter "
     "for those unable to afford it, I largely disagree with a "
     "blanket promise of permanently free homes for everyone "
     "unable to afford one; support should instead be targeted "
     "and adjusted to need, costs and available resources.",
     "Although governments should ensure access to basic shelter "
     "for those unable to afford it, I largely disagree that "
     "they should provide free housing for everyone who cannot "
     "afford it; support should instead be targeted and adjusted "
     "to need, costs and available resources.",
     "Dù chính phủ nên bảo đảm tiếp cận chỗ ở cơ bản cho người "
     "không đủ khả năng chi trả, tôi phần lớn không đồng ý rằng "
     "chính phủ nên cung cấp nhà miễn phí cho mọi người không đủ "
     "khả năng chi trả; thay vào đó hỗ trợ nên có mục tiêu và "
     "điều chỉnh theo nhu cầu, chi phí và nguồn lực.",
     ["largely disagree", "free housing for everyone"]),
    ("However, I largely oppose a promise of permanently free "
     "housing for every household unable to afford it, because "
     "limited resources may be better used for assistance "
     "adjusted to circumstances and actual need.",
     "However, I largely disagree that governments should "
     "provide free housing for every household unable to afford "
     "it, because limited resources may be better used for "
     "assistance adjusted to circumstances and actual need.",
     "Tuy nhiên, tôi phần lớn không đồng ý rằng chính phủ nên "
     "cung cấp nhà miễn phí cho mọi hộ không đủ khả năng chi "
     "trả, vì nguồn lực hữu hạn có thể phù hợp hơn với hỗ trợ "
     "điều chỉnh theo hoàn cảnh và nhu cầu thực tế.",
     ["largely disagree", "free housing for every household"]),
    ("I oppose a promise of permanently free housing for "
     "everyone currently unable to afford it because it may "
     "exceed available supply and funding; support matched to "
     "actual need is more flexible.",
     "I largely disagree that governments should provide free "
     "housing for everyone who cannot afford it, because such a "
     "commitment may exceed available supply and funding; "
     "support matched to actual need is more flexible.",
     "Tôi phần lớn không đồng ý rằng chính phủ nên cung cấp nhà "
     "miễn phí cho mọi người không đủ khả năng chi trả, vì cam "
     "kết như vậy có thể vượt nguồn cung và ngân sách; hỗ trợ "
     "theo nhu cầu thực tế linh hoạt hơn.",
     ["largely disagree", "free housing for everyone"]),
    ("A promise exceeding available supply can create long "
     "waiting lists or deteriorating accommodation, preventing "
     "intended benefits from reaching everyone in need.",
     "A commitment to free housing for everyone unable to afford "
     "it can exceed available supply, creating long waiting "
     "lists or deteriorating accommodation and preventing "
     "intended benefits from reaching everyone in need.",
     "Cam kết nhà miễn phí cho mọi người không đủ khả năng chi "
     "trả có thể vượt nguồn cung, tạo hàng chờ dài hoặc chỗ ở "
     "xuống cấp và khiến lợi ích dự kiến không đến được với mọi "
     "người cần giúp.",
     ["free housing for everyone", "long waiting lists"]),
]:
    replace_matching(2025, "de70", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(',')[0]} — cụm then "
                               f"chốt: {words[0]}.",
                     stances=LD70)

# --- de83 largely (both): idea/tab4 absolute "hoàn toàn không bị
# ảnh hưởng" contradicts the largely claim and the slot itself. ---
idea_replace(
    2025, "de83",
    "Ý nghĩa rộng hơn: Một số người dường như hoàn toàn không bị "
    "ảnh hưởng bởi quảng cáo khi đưa ra lựa chọn mua sắm",
    "Ý nghĩa rộng hơn: Người có tiêu chí rõ ràng có thể mua theo "
    "nhu cầu và giá thay vì theo quảng cáo họ thích hay ghét",
    stances={"largely_agree", "largely_disagree"})
rebuild(2025, "de83", "largely_agree", "largely_disagree")

# --- de84 largely (both): memorise example proves neither the
# curriculum-time nor the family-responsibility objection. ---
replace_matching(
    2025, "de84",
    "For example, a pupil asked to memorise the definition of "
    "interest rates for a test may still have no idea how to "
    "compare two bank accounts when she leaves school.",
    en="For example, a school that adds a weekly finance period "
       "may have to cut reading support, while a standard lesson "
       "on saving may clash with how a family on an irregular "
       "income actually budgets.",
    vi="Ví dụ, một trường thêm tiết tài chính hằng tuần có thể "
       "phải cắt hỗ trợ đọc, trong khi bài học chuẩn về tiết kiệm "
       "có thể xung đột với cách một gia đình có thu nhập không "
       "đều thực sự lập ngân sách.",
    words=["weekly finance period", "cut reading support"],
    structure="For example, [trường thêm tiết tài chính] may "
              "have to cut [hỗ trợ đọc], while [bài học chuẩn] "
              "may clash with [cách gia đình lập ngân sách].",
    stances={"largely_agree", "largely_disagree"})
rebuild(2025, "de84", "largely_agree", "largely_disagree")

# =====================================================================
# 2026 BLOCKING
# =====================================================================
# --- de27: completely tab4 argues a different case from its slots
# (rebuild); largely/completely evidence only contributes to an
# existing sports centre, not providing sports AND social
# facilities; largely conclusion is conditional. ---
for old, en, vi, words in [
    ("A company can help extend the opening hours of a local "
     "sports centre that residents already use.",
     "A large company can provide a sports hall and community "
     "rooms that residents can use for exercise, meetings and "
     "local groups.",
     "Một công ty lớn có thể cung cấp nhà thi đấu và phòng sinh "
     "hoạt cộng đồng để cư dân tập luyện, họp mặt và sinh hoạt "
     "nhóm địa phương.",
     ["provide a sports hall", "community rooms"]),
    ("If a contribution pays for staffing in the evenings, "
     "families who previously could not attend may be able to "
     "use it after work.",
     "If those facilities stay open in the evenings, families "
     "who previously had nowhere affordable to go may be able to "
     "use them after work.",
     "Nếu các cơ sở đó mở cửa buổi tối, các gia đình trước đây "
     "không có nơi vừa túi tiền để đến có thể sử dụng sau giờ "
     "làm.",
     ["stay open in the evenings", "after work"]),
    ("A regular service provides more value to those families "
     "than a launch event followed by little practical access.",
     "Regular access to both sporting and social space gives "
     "those families more value than a launch event followed by "
     "little practical access.",
     "Tiếp cận đều đặn cả không gian thể thao lẫn sinh hoạt xã "
     "hội mang lại cho các gia đình đó nhiều giá trị hơn một lễ "
     "ra mắt rồi sau đó khó sử dụng.",
     ["sporting and social space", "Regular access"]),
    ("A company can support shared meeting space for local "
     "groups that cannot afford premises of their own.",
     "A company can provide shared sports and meeting space for "
     "local groups that cannot afford premises of their own.",
     "Doanh nghiệp có thể cung cấp không gian thể thao và họp "
     "mặt dùng chung cho các nhóm địa phương không đủ tiền có "
     "chỗ riêng.",
     ["provide shared sports", "meeting space"]),
    ("Joint funding can support a facility that both local "
     "employees and other residents would struggle to maintain "
     "separately.",
     "A large company can provide sports and social facilities "
     "that local employees and other residents could not "
     "maintain separately.",
     "Một công ty lớn có thể cung cấp cơ sở thể thao và sinh "
     "hoạt xã hội mà nhân viên địa phương và cư dân khác không "
     "thể tự duy trì riêng lẻ.",
     ["provide sports and social facilities",
      "could not maintain separately"]),
    ("A company and a local association could share the cost of "
     "equipment for classes that are open to the whole "
     "neighbourhood.",
     "The company could equip the hall and rooms for classes "
     "and meetings that are open to the whole neighbourhood.",
     "Doanh nghiệp có thể trang bị nhà thi đấu và các phòng cho "
     "lớp học cùng buổi họp mở cho toàn khu dân cư.",
     ["equip the hall", "whole neighbourhood"]),
    ("Workers living nearby can then take part alongside "
     "neighbours without the employer having to build an "
     "exclusive staff facility.",
     "Workers living nearby can then take part alongside "
     "neighbours in facilities provided for the community rather "
     "than only for staff.",
     "Nhân viên sống gần đó khi ấy có thể tham gia cùng hàng xóm "
     "trong cơ sở được cung cấp cho cộng đồng chứ không chỉ cho "
     "nhân viên.",
     ["provided for the community", "rather than only for "
      "staff"]),
    ("An employer that helps fund a local facility can also help "
     "make its hours compatible with staff schedules.",
     "An employer that provides local sports and social "
     "facilities can also make their hours compatible with "
     "staff schedules.",
     "Doanh nghiệp cung cấp cơ sở thể thao và sinh hoạt xã hội "
     "tại địa phương cũng có thể bố trí giờ mở cửa phù hợp với "
     "lịch của nhân viên.",
     ["provides local sports and social facilities",
      "staff schedules"]),
    ("Large companies should provide sports and social "
     "facilities to local communities when the benefits to "
     "residents and business relationships justify the "
     "investment.",
     "I largely agree that large companies should provide "
     "sports and social facilities to local communities, because "
     "residents gain places to exercise and meet while the "
     "company builds goodwill, even though governments retain "
     "responsibility for public services.",
     "Tôi phần lớn đồng ý rằng các công ty lớn nên cung cấp cơ "
     "sở thể thao và sinh hoạt xã hội cho cộng đồng địa phương, "
     "vì cư dân có nơi tập luyện và gặp gỡ trong khi doanh "
     "nghiệp tạo thiện cảm, dù chính phủ vẫn chịu trách nhiệm "
     "về dịch vụ công.",
     ["largely agree", "provide sports and social facilities"]),
]:
    replace_matching(2026, "de27", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(',')[0]} — cụm then "
                               f"chốt: {words[0]}.")
route_label(2026, "de27", "largely_agree", "body2", "primary",
            "Chính — doanh nghiệp cung cấp nhà thi đấu và phòng "
            "sinh hoạt cộng đồng mở buổi tối")
route_label(2026, "de27", "largely_agree", "body2", "alternative",
            "Thay thế — công ty lớn cung cấp cơ sở thể thao và "
            "sinh hoạt xã hội cho cả khu dân cư")
route_label(2026, "de27", "completely_agree", "body1", "primary",
            "Chính — doanh nghiệp cung cấp nhà thi đấu và phòng "
            "sinh hoạt cộng đồng mở buổi tối")
route_label(2026, "de27", "completely_agree", "body1",
            "alternative",
            "Thay thế — doanh nghiệp cung cấp không gian thể thao "
            "và họp mặt dùng chung cho nhóm địa phương")
route_label(2026, "de27", "completely_agree", "body2",
            "alternative",
            "Thay thế — doanh nghiệp cung cấp cơ sở thể thao và "
            "sinh hoạt xã hội với giờ mở cửa phù hợp lịch nhân viên")
rebuild(2026, "de27")

# --- de11 completely_disagree body1 contradicts its topic
# sentence: online feedback praised under "cannot observe/correct/
# guarantee". Rewrite body1 evidence to support the topic. ---
CD11 = {"completely_disagree"}
rebuild(2026, "de11", "completely_disagree")
for old, en, vi, words in [
    ("Students can now learn from online courses, educational "
     "videos, and interactive platforms that were unavailable to "
     "previous generations.",
     "Online courses, videos and platforms can present material, "
     "but presenting material is not the same as teaching a "
     "particular child.",
     "Khóa học, video và nền tảng trực tuyến có thể trình bày "
     "tài liệu, nhưng trình bày tài liệu không giống dạy một trẻ "
     "cụ thể.",
     ["present material", "not the same as teaching"]),
    ("An older learner can pause a lesson, try a problem and "
     "return to the part of the explanation that addresses the "
     "result.",
     "A child working alone may skip the difficult part of a "
     "lesson, guess through a problem or stop altogether, and "
     "no teacher is there to notice.",
     "Trẻ học một mình có thể bỏ qua phần khó của bài, đoán mò "
     "qua một bài tập hoặc dừng hẳn, và không có giáo viên ở đó "
     "để nhận ra.",
     ["skip the difficult part", "no teacher is there to "
      "notice"]),
    ("If the course gives useful feedback, the learner can "
     "decide which step needs more time without waiting for a "
     "whole class to revisit it.",
     "Automated feedback usually marks an answer right or wrong "
     "without seeing why the child chose it, so the underlying "
     "misunderstanding can survive every attempt.",
     "Phản hồi tự động thường chỉ chấm đáp án đúng hay sai mà "
     "không thấy vì sao trẻ chọn nó, nên hiểu lầm gốc rễ có thể "
     "còn nguyên qua mọi lần thử.",
     ["Automated feedback", "underlying misunderstanding"]),
    ("A learner who can organise their own work can use that "
     "feedback to adjust the pace and test progress on a fresh "
     "problem.",
     "Access alone therefore cannot guarantee that children "
     "study, still less that they study as effectively as they "
     "would under a teacher's supervision.",
     "Vì vậy, chỉ tiếp cận thôi không bảo đảm trẻ học, càng "
     "không bảo đảm học hiệu quả như dưới sự giám sát của giáo "
     "viên.",
     ["cannot guarantee", "teacher's supervision"]),
    ("Low-cost online lessons can give a family access to a "
     "subject for which it cannot arrange private instruction.",
     "Even a well-made online lesson cannot see whether a child "
     "is attentive, confused or copying an answer from another "
     "tab.",
     "Ngay cả bài học trực tuyến làm tốt cũng không thấy trẻ có "
     "chú ý, bối rối hay chép đáp án từ thẻ khác hay không.",
     ["cannot see whether", "copying an answer"]),
    ("A student can try the material and see whether the level "
     "and teaching style are suitable before committing to a "
     "longer course.",
     "Without a teacher present, nobody adjusts the explanation "
     "to that child's mistake or requires the child to try again.",
     "Không có giáo viên hiện diện, không ai điều chỉnh lời giải "
     "thích theo lỗi của trẻ đó hay yêu cầu trẻ thử lại.",
     ["Without a teacher present", "adjusts the explanation"]),
    ("To benefit consistently, the student still needs a device, "
     "a workable place to study and some way to check progress.",
     "The material may be excellent, but schooling requires "
     "observation, correction and compulsion that a screen at "
     "home does not supply.",
     "Tài liệu có thể rất tốt, nhưng việc học ở trường cần quan "
     "sát, sửa chữa và sự bắt buộc mà màn hình ở nhà không cung "
     "cấp.",
     ["observation, correction and compulsion",
      "does not supply"]),
]:
    replace_matching(2026, "de11", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(',')[0]} — cụm then "
                               f"chốt: {words[0]}.",
                     stances=CD11)
route_label(2026, "de11", "completely_disagree", "body1",
            "primary",
            "Chính — trẻ học một mình có thể bỏ phần khó, phản hồi "
            "tự động không thấy hiểu lầm gốc rễ")
route_label(2026, "de11", "completely_disagree", "body1",
            "alternative",
            "Thay thế — bài học trực tuyến không thấy trẻ chú ý, "
            "bối rối hay chép đáp án")

# --- de100 largely_agree: whole-network 24/7 claim, evidence
# shrinks to a well-chosen overnight route/corridor. ---
LA100 = {"largely_agree"}
rebuild(2026, "de100", "largely_agree")
for old, en, vi, words in [
    ("Free and round-the-clock services can reduce car "
     "dependence where they remove a fare barrier or make a "
     "complete public-transport journey possible for late-shift "
     "workers.",
     "Free services available across the whole network, 24 hours "
     "a day and seven days a week, can reduce car dependence by "
     "removing the fare barrier and making complete "
     "public-transport journeys possible for late-shift workers "
     "in every district.",
     "Dịch vụ miễn phí khả dụng trên toàn mạng lưới, 24 giờ một "
     "ngày và bảy ngày một tuần, có thể giảm phụ thuộc vào ô tô "
     "bằng cách bỏ rào cản giá vé và giúp lao động ca muộn ở mọi "
     "khu vực hoàn thành trọn chuyến đi bằng giao thông công "
     "cộng.",
     ["across the whole network", "seven days a week"]),
    ("A reliable daytime service may attract price-sensitive "
     "drivers once fares disappear, while a well-chosen "
     "overnight route can help travellers who otherwise could "
     "not return home by bus.",
     "Reliable daytime services across the network may attract "
     "price-sensitive drivers once fares disappear, while "
     "overnight services on all routes can help travellers who "
     "otherwise could not return home by bus.",
     "Dịch vụ ban ngày đáng tin cậy trên toàn mạng lưới có thể "
     "thu hút người lái nhạy cảm về giá khi vé bị bỏ, còn dịch "
     "vụ ban đêm trên mọi tuyến có thể giúp hành khách vốn không "
     "thể về nhà bằng xe buýt.",
     ["across the network", "overnight services on all routes"]),
    ("A hospital worker may be able to reach an evening shift by "
     "bus but find that the last service leaves before the shift "
     "ends.",
     "Hospital, warehouse and hospitality workers in different "
     "districts may reach an evening shift by bus but find that "
     "the last service leaves before the shift ends.",
     "Nhân viên bệnh viện, kho hàng và dịch vụ ở các khu vực "
     "khác nhau có thể đến ca tối bằng xe buýt nhưng thấy chuyến "
     "cuối rời đi trước lúc hết ca.",
     ["different districts", "last service leaves"]),
    ("A fare-free overnight service on that corridor would make "
     "the return possible and could also remove one car trip "
     "from the busier evening period.",
     "Fare-free overnight services across the network would make "
     "those returns possible and could also remove car trips "
     "from the busier evening period.",
     "Dịch vụ ban đêm miễn vé trên toàn mạng lưới sẽ giúp những "
     "chuyến về đó khả thi và cũng có thể loại bỏ chuyến ô tô "
     "khỏi giờ tối đông hơn.",
     ["across the network", "make those returns possible"]),
]:
    replace_matching(2026, "de100", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(',')[0]} — cụm then "
                               f"chốt: {words[0]}.",
                     stances=LA100)
for _stance, _section, _route, _slot in all_records(
        2026, "de100", LA100):
    _r = rec(2026, "de100", _stance, _section, _route, _slot)
    if "24 hours a day" in _r["words"]:
        set_rec(2026, "de100", _stance, _section, _route, _slot,
                en=_r["en"], vi=_r["vi"],
                words=["across the whole network",
                       "seven days a week"],
                structure="Free services available across the "
                          "whole network, [24 giờ/ngày, 7 "
                          "ngày/tuần], can reduce [phụ thuộc ô tô].")
route_label(2026, "de100", "largely_agree", "body2",
            "editorial_2026_alternative",
            "Thay thế — nhân viên ca tối ở các khu vực khác nhau "
            "cần dịch vụ đêm trên toàn mạng lưới để về nhà")

# --- de104 view_b intro: no allocation (spend more / larger
# share) although position and conclusion allocate. ---
VB104 = {"view_b_stronger"}
rebuild(2026, "de104", "view_b_stronger")
replace_matching(
    2026, "de104",
    "Although funding elite sports facilities can benefit a "
    "country, I believe facilities for ordinary people generate "
    "broader public value because they allow far more citizens "
    "to be physically active.",
    en="Although funding elite sports facilities can benefit a "
       "country, I believe governments should spend more on "
       "facilities for ordinary people, because the larger share "
       "of public funds then removes barriers to activity for "
       "far more citizens.",
    vi="Mặc dù đầu tư cơ sở thể thao cho vận động viên đỉnh cao "
       "có thể có lợi cho đất nước, tôi cho rằng chính phủ nên "
       "chi nhiều hơn cho cơ sở dành cho người dân thường, vì "
       "phần ngân sách công lớn hơn khi ấy gỡ rào cản vận động "
       "cho nhiều công dân hơn.",
    words=["spend more on facilities for ordinary people",
           "larger share of public funds"],
    structure="Although [nhượng bộ phía elite], I believe "
              "governments should spend more on [cơ sở cho người "
              "dân thường], because [phần ngân sách lớn hơn gỡ "
              "rào cản cho nhiều người hơn].",
    stances=VB104)
replace_matching(
    2026, "de104",
    "Facilities for ordinary people generate broader public "
    "value because they allow far more citizens to be "
    "physically active.",
    en="Governments should therefore give the larger share of "
       "sports funding to facilities for ordinary people, which "
       "allow far more citizens to be physically active.",
    vi="Vì vậy chính phủ nên dành phần ngân sách thể thao lớn "
       "hơn cho cơ sở dành cho người dân thường, nơi cho phép "
       "nhiều công dân hơn tham gia hoạt động thể chất.",
    words=["larger share of sports funding",
           "facilities for ordinary people"],
    structure="Governments should therefore give the larger "
              "share of [ngân sách thể thao] to [cơ sở cho người "
              "dân thường].",
    stances=VB104)

# --- de24 tab4 truncation/attribution drop, all stances: rebuild
# full chains from slot sentences. ---
rebuild(2026, "de24")

# =====================================================================
# 2026 MINORS
# =====================================================================
# de124 paraphrase[1] drops the why/how tasks.
tab1(2026, "de124", 1,
     en="Bicycle use as a means of transport has declined, "
        "raising questions about the reasons for this trend and "
        "how it can be reversed.",
     vi="Việc sử dụng xe đạp làm phương tiện đi lại đã giảm, đặt "
        "ra câu hỏi về nguyên nhân của xu hướng này và cách đảo "
        "ngược nó.",
     note="Giữ cả hai nhiệm vụ why (reasons) và how (how it can "
          "be reversed); bicycle use là danh từ, khác cycling.")

# de18 advantages / de123 both: conditional outweigh verdicts ->
# unconditional verdicts (reasons may stay conditional).
replace_matching(
    2026, "de18",
    "It is true that pressure to conform can lead young people "
    "to ignore their own judgement and take harmful risks. "
    "However, I believe the advantages outweigh the "
    "disadvantages where young people can form supportive "
    "friendships without losing the freedom to refuse, because "
    "constructive peer pressure then encourages positive habits.",
    en="It is true that pressure to conform can lead young "
       "people to ignore their own judgement and take harmful "
       "risks. However, I believe the advantages of peer "
       "pressure outweigh the disadvantages, because constructive "
       "expectations among friends encourage positive habits and "
       "confidence.",
    vi="Đúng là áp lực phải tuân theo số đông có thể khiến người "
       "trẻ bỏ qua phán đoán của bản thân và chấp nhận rủi ro gây "
       "hại. Tuy nhiên, tôi tin lợi ích của áp lực đồng trang lứa "
       "vượt bất lợi, vì kỳ vọng mang tính xây dựng giữa bạn bè "
       "khuyến khích thói quen tích cực và sự tự tin.",
    words=["advantages of peer pressure outweigh",
           "constructive expectations"],
    structure="It is true that [nhượng bộ]. However, I believe "
              "the advantages outweigh the disadvantages, "
              "because [lý do].",
    stances={"advantages_outweigh"})
replace_matching(
    2026, "de18",
    "On balance, I believe the advantages outweigh the "
    "disadvantages where young people can form supportive "
    "friendships without losing the freedom to refuse. Harmful "
    "pressure can have serious consequences, but constructive "
    "expectations can build habits and confidence.",
    en="On balance, I believe the advantages outweigh the "
       "disadvantages. Harmful pressure can have serious "
       "consequences, but constructive expectations among "
       "friends build habits and confidence more often than "
       "pressure to conform causes lasting harm.",
    vi="Xét chung, tôi cho rằng lợi ích lớn hơn bất lợi. Áp lực "
       "có hại có thể để lại hậu quả nghiêm trọng, nhưng kỳ vọng "
       "mang tính xây dựng giữa bạn bè xây dựng thói quen và sự tự "
       "tin thường xuyên hơn mức áp lực tuân theo số đông gây hại "
       "lâu dài.",
    words=["advantages outweigh the disadvantages",
           "constructive expectations"],
    structure="On balance, I believe the advantages outweigh "
              "the disadvantages. [cân nhắc hai phía].",
    stances={"advantages_outweigh"})
set_position(
    2026, "de18", "advantages_outweigh",
    pos="Đúng là áp lực phải tuân theo số đông có thể khiến "
        "người trẻ bỏ qua phán đoán của bản thân và chấp nhận rủi "
        "ro gây hại. Tuy nhiên, lợi ích vượt bất lợi vì kỳ vọng "
        "mang tính xây dựng giữa bạn bè khuyến khích thói quen "
        "tích cực và sự tự tin.",
    label="Lợi ích lớn hơn",
    rebuild=True)
for stance, old_intro, en_intro, vi_intro, old_concl, en_concl, \
        vi_concl, pos in [
    ("advantages_outweigh",
     "Although rapid growth can weaken family care and mutual "
     "support, I believe the advantages outweigh the "
     "disadvantages where development improves housing and "
     "essential services for people who have long lacked them.",
     "Although rapid growth can weaken family care and mutual "
     "support, I believe the advantages of economic development "
     "outweigh the disadvantages, because higher incomes and "
     "stronger public services improve housing and essential "
     "services for people who have long lacked them.",
     "Dù tăng trưởng nhanh có thể làm suy yếu việc chăm sóc "
     "trong gia đình và hỗ trợ lẫn nhau, tôi cho rằng lợi ích "
     "của phát triển kinh tế lớn hơn bất lợi, vì thu nhập cao "
     "hơn và dịch vụ công mạnh hơn cải thiện nhà ở cùng dịch vụ "
     "thiết yếu cho những người lâu nay chưa được đáp ứng đủ.",
     "On balance, I consider the advantages greater where "
     "growth improves basic living conditions and access to "
     "services. Weaker family or community ties are a serious "
     "cost, but that cost depends partly on how work and "
     "migration are organised and need not erase the benefits.",
     "On balance, I consider the advantages greater than the "
     "disadvantages. Weaker family or community ties are a "
     "serious cost, but improved living conditions, housing and "
     "access to services benefit far more people and need not "
     "erase mutual support.",
     "Xét chung, tôi coi lợi ích lớn hơn bất lợi. Quan hệ gia "
     "đình hay cộng đồng yếu đi là cái giá đáng kể, nhưng điều "
     "kiện sống, nhà ở và tiếp cận dịch vụ được cải thiện mang "
     "lại lợi ích cho nhiều người hơn và không nhất thiết xóa bỏ "
     "hỗ trợ lẫn nhau.",
     "Dù tăng trưởng nhanh có thể làm suy yếu việc chăm sóc "
     "trong gia đình và hỗ trợ lẫn nhau, tôi cho rằng lợi ích "
     "lớn hơn bất lợi vì thu nhập cao hơn và dịch vụ công mạnh "
     "hơn cải thiện nhà ở cùng dịch vụ thiết yếu."),
    ("disadvantages_outweigh",
     "Although economic development can raise living standards, "
     "I consider the disadvantages greater where long working "
     "hours and migration erode everyday care and mutual "
     "support that higher incomes or better public services "
     "cannot fully replace.",
     "Although economic development can raise living standards, "
     "I consider the disadvantages greater than the advantages, "
     "because long working hours and migration erode everyday "
     "care and mutual support that higher incomes or better "
     "public services cannot fully replace.",
     "Dù phát triển kinh tế có thể nâng mức sống, tôi cho rằng "
     "bất lợi lớn hơn lợi ích, vì giờ làm kéo dài và di cư làm "
     "mai một việc chăm sóc cùng giúp đỡ nhau hằng ngày mà thu "
     "nhập cao hơn hoặc dịch vụ công tốt hơn khó thay thế hoàn "
     "toàn.",
     "On balance, I consider the disadvantages greater where "
     "economic growth undermines lasting sources of care and "
     "mutual support. Higher earnings and better services have "
     "real value, but they cannot always replace the "
     "relationships people rely on in everyday life.",
     "On balance, I consider the disadvantages greater than the "
     "advantages. Higher earnings and better services have real "
     "value, but they cannot replace the lasting care and mutual "
     "support that economic growth undermines.",
     "Xét chung, tôi coi bất lợi lớn hơn lợi ích. Thu nhập cao "
     "và dịch vụ tốt có giá trị thật, nhưng không thay được việc "
     "chăm sóc và hỗ trợ lẫn nhau lâu dài mà tăng trưởng kinh tế "
     "làm suy yếu.",
     "Dù phát triển kinh tế có thể nâng mức sống, tôi cho rằng "
     "bất lợi lớn hơn lợi ích vì giờ làm kéo dài và di cư làm "
     "mai một việc chăm sóc cùng giúp đỡ nhau hằng ngày mà thu "
     "nhập cao hơn khó thay thế."),
]:
    replace_matching(
        2026, "de123", old_intro, en=en_intro, vi=vi_intro,
        words=["outweigh the disadvantages"]
        if stance == "advantages_outweigh"
        else ["disadvantages greater than the advantages"],
        structure="Although [nhượng bộ], I believe the "
                  "[phán quyết outweigh vô điều kiện], because "
                  "[lý do].",
        stances={stance})
    replace_matching(
        2026, "de123", old_concl, en=en_concl, vi=vi_concl,
        words=["advantages greater than the disadvantages"]
        if stance == "advantages_outweigh"
        else ["disadvantages greater than the advantages"],
        structure="On balance, I consider the [phán quyết vô "
                  "điều kiện]. [cân nhắc hai phía].",
        stances={stance})
    set_position(2026, "de123", stance, pos=pos, rebuild=True)

# de16 mental narrow: data claimed mental wider than cognitive
# (emotion) while the essay argues concentration/cognition only.
# Mental abilities = cognitive abilities; broaden the largely
# claim beyond concentration alone and correct tab1/tab2/VI.
phrase_replace(
    2026, "de16",
    en_pairs=[("may weaken children's concentration when",
               "may weaken children's mental abilities, including "
               "concentration, memory and sustained reasoning, "
               "when")],
    vi_pairs=[("có thể làm suy giảm khả năng tập trung của trẻ "
               "khi",
               "có thể làm suy giảm năng lực nhận thức của trẻ, "
               "gồm tập trung, trí nhớ và suy luận bền bỉ, khi"),
              ("năng lực trí tuệ và tâm lý của trẻ",
               "năng lực nhận thức của trẻ")])
set_position(
    2026, "de16", "largely_agree",
    pos="Dù một số chương trình và trò chơi giúp phát triển kỹ "
        "năng suy luận, tôi phần lớn đồng ý rằng thời gian dùng "
        "màn hình quá nhiều có thể làm suy giảm năng lực nhận "
        "thức của trẻ, gồm tập trung, trí nhớ và suy luận bền bỉ, "
        "khi thường xuyên lấn vào giấc ngủ hoặc việc luyện tư "
        "duy bền bỉ.",
    rebuild=True)
set_position(
    2026, "de16", "largely_disagree",
    pos="Dù xem và chơi game quá nhiều có thể làm giảm khả năng "
        "tập trung, tôi phần lớn không đồng ý rằng các hoạt động "
        "này nhìn chung gây hại cho năng lực nhận thức của trẻ, "
        "vì nội dung phù hợp có thể rèn khả năng suy luận và ngôn "
        "ngữ.",
    rebuild=True)
_p16 = PROMPTS[(2026, "de16")]["tab1_paraphrase"]
for _t in _p16["paraphrases"]:
    if "rộng hơn cognitive" in _t["note"]:
        _t["note"] = ("Giữ quy chiếu some people believe và mental "
                      "abilities (năng lực nhận thức: tập trung, "
                      "trí nhớ, suy luận, ngôn ngữ).")
        bump("tab1_note")
_p16["analysis"] = [
    a.replace("Mental rộng hơn cognitive: gồm cảm xúc/tâm lý.",
              "Mental abilities là năng lực nhận thức (tập trung, "
              "trí nhớ, suy luận, ngôn ngữ), không phải cảm xúc.")
    for a in _p16["analysis"]]

# Telegraphic tab4: rebuild full chains, every stance.
for _de in ("de99", "de102", "de111", "de114", "de153", "de155"):
    rebuild(2026, _de)

# de136 conclusion undeveloped + VI shorthand: develop cause and
# verdict from the body (continuous updates, repeated alerts,
# anxiety/misinformation before verification, verified warnings).
replace_matching(
    2026, "de136",
    "News influences people more because it arrives during "
    "ordinary activities and is repeatedly shared by people "
    "they know. I regard that greater influence as mainly "
    "negative because prominence distorts perceptions of risk "
    "and unverified reports spread, although accurate warnings "
    "can make the same speed valuable.",
    en="News influences people more than before because "
       "continuous digital updates reach them during ordinary "
       "activities and are repeatedly shared by people they "
       "know. I regard that greater influence as mainly "
       "negative, because repeated alerts amplify anxiety and "
       "unverified reports can spread before verification "
       "catches up, even though accurate warnings show that the "
       "same speed can be valuable.",
    vi="Tin tức ảnh hưởng đến mọi người nhiều hơn trước đây vì "
       "các cập nhật số liên tục đến với họ trong hoạt động hằng "
       "ngày và được người quen chia sẻ lặp lại. Tôi coi ảnh "
       "hưởng lớn hơn đó chủ yếu là tiêu cực, vì cảnh báo lặp "
       "lại khuếch đại lo âu và tin chưa kiểm chứng có thể lan "
       "rộng trước khi việc kiểm chứng theo kịp, dù cảnh báo "
       "chính xác cho thấy cùng tốc độ đó có thể có ích.",
    idea="Khép lập luận: Cập nhật liên tục và chia sẻ lặp lại "
         "khiến tin ảnh hưởng hơn; ảnh hưởng đó chủ yếu tiêu cực "
         "vì lo âu và tin chưa kiểm chứng lan nhanh hơn kiểm "
         "chứng",
    words=["continuous digital updates", "mainly negative",
           "unverified reports"],
    structure="[Nguyên nhân: cập nhật liên tục, chia sẻ lặp "
              "lại]. I regard that greater influence as mainly "
              "negative, because [lo âu và tin chưa kiểm chứng], "
              "even though [cảnh báo chính xác].",
    stances={"default"})
rebuild(2026, "de136", "default")

# =====================================================================
# GUIDED (2026 de1 + handwriting.json)
# =====================================================================
# intro1 assembly splits "pen, pencil or brush" and makes the
# subject fragment movable. Fixed chunking for every stance
# carrying that sentence (default/positive/guided both): only the
# fronted PP is movable. Applied after cloze regeneration because
# round15 runs last in the pipeline.
GUIDED_ASSEMBLY = {
    "chunks": [
        {"id": "c1", "role": "prepositional_phrase",
         "text": "In everyday life,"},
        {"id": "c2", "role": "subject_np",
         "text": "writing by hand with a pen, pencil or brush"},
        {"id": "c3", "role": "verb_phrase", "text": "is becoming"},
        {"id": "c4", "role": "complement",
         "text": "less and less common"},
    ],
    "precedence": [["c2", "c3"], ["c3", "c4"]],
    "movable": [{"ids": ["c1"], "variants": {"c1": {
        "initial": "In everyday life,",
        "final": ", in everyday life"}}}],
    "equivalent": [],
}
for _sid, _st in PROMPTS[(2026, "de1")]["stances"].items():
    for _t in _st["tab3_sentence_structure"]:
        if _t["slot"] == "intro1" and _t["assembly"] != \
                GUIDED_ASSEMBLY:
            _t["assembly"] = json.loads(json.dumps(
                GUIDED_ASSEMBLY))
            bump("guided_assembly")

# guided-negative conclusion: en because vs vi khi / structure
# when. Align handwriting + academic guided/default + source.
_hn = HAND["negative"]["conclusion"]
_hn_new = {
    "en": "Digital communication has reduced the practical need "
          "to write by hand, but the decline is mainly negative "
          "because it removes useful opportunities to practise "
          "writing and process information actively.",
    "vi": "Giao tiếp số đã làm giảm nhu cầu viết tay trong thực "
          "tế, nhưng xu hướng này chủ yếu tiêu cực vì nó làm mất "
          "những cơ hội hữu ích để luyện viết và chủ động xử lý "
          "thông tin.",
    "idea": "Khép lập luận: Giao tiếp số đã làm giảm nhu cầu viết "
            "tay trong thực tế, nhưng xu hướng này chủ yếu tiêu "
            "cực vì nó làm mất những cơ hội hữu ích để luyện viết "
            "và chủ động xử lý thông tin",
    "structure": "[Nguyên nhân] has reduced [nhu cầu], but the "
                 "decline is mainly negative because [lý do].",
}
for _k, _v in _hn_new.items():
    if _hn.get(_k) != _v:
        _hn[_k] = _v
        bump("handwriting_conclusion")
for _sid in ("guided-negative", "default"):
    _st = PROMPTS[(2026, "de1")]["stances"][_sid]
    for _s in _st["slots"]:
        if _s["slot"] == "conclusion":
            for _k in ("en", "vi", "idea"):
                if _s[_k] != _hn_new[_k]:
                    _s[_k] = _hn_new[_k]
                    bump("guided_conclusion_slot")
            if _sid == "guided-negative" and \
                    _s["structure"] != _hn_new["structure"]:
                _s["structure"] = _hn_new["structure"]
                bump("guided_conclusion_structure")
    for _t in _st["tab3_sentence_structure"]:
        if _t["slot"] == "conclusion":
            if _t["example_en"] != _hn_new["en"]:
                _t["example_en"] = _hn_new["en"]
                bump("guided_conclusion_tab3")
            if _sid == "guided-negative" and \
                    _t["formula"] != _hn_new["structure"]:
                _t["formula"] = _hn_new["structure"]
                bump("guided_conclusion_formula")
    _st["tab4_argument_chain"] = [
        c.replace("chủ yếu tiêu cực khi nó làm mất",
                  "chủ yếu tiêu cực vì nó làm mất")
        for c in _st["tab4_argument_chain"]]
phrase_replace(
    2026, "de1",
    vi_pairs=[("chủ yếu tiêu cực khi nó làm mất những cơ hội hữu "
               "ích",
               "chủ yếu tiêu cực vì nó làm mất những cơ hội hữu "
               "ích")],
    stances={"default"})

# =====================================================================
# TAB2 semantic exact
# =====================================================================
def pair(year, de, **fields):
    pr = PROMPTS[(year, de)]["topic_pair_correction"]
    for k, val in fields.items():
        if pr.get(k) != val:
            pr[k] = val
            bump("topic_pair")


# de62 topic pair gloss narrowed free education to tuition only.
pair(2026, "de62", vi="giáo dục miễn phí")
# de115 disposable income: after tax, not after essentials
# (that is discretionary income).
V(2026, "de115", 2, gloss="thu nhập sau thuế",
  near_synonym_conditions="Disposable income là thu nhập còn "
  "lại sau thuế và các khoản đóng bắt buộc; spare money là tiền "
  "dư theo cách nói khẩu ngữ, không phải thuật ngữ kinh tế.")
_v = PROMPTS[(2026, "de115")]["tab2_vocabulary"][1]
if _v["example_vi"] != "Thu nhập sau thuế nhiều hơn làm chuyến " \
        "đi vừa túi tiền.":
    _v["example_vi"] = ("Thu nhập sau thuế nhiều hơn làm chuyến "
                        "đi vừa túi tiền.")
    bump("vocab_vi")
# de103 cross-border is not only neighbouring countries.
pair(2026, "de103",
     near_synonym_conditions="Cross-border nhấn việc vượt qua "
     "một biên giới cụ thể, không chỉ giữa các nước lân cận; "
     "international collaboration là hợp tác giữa các nước nói "
     "chung, có thể ở quy mô toàn cầu.")
# de141 vehicle-free scope: question bans private vehicles from
# city centres; gloss/condition must not claim every vehicle
# everywhere, nor that bicycles are only implicitly excluded.
V(2026, "de141", 1,
  gloss="ngày cấm phương tiện cá nhân vào trung tâm thành phố",
  near_synonym_conditions="Trong đề, vehicle-free days là ngày "
  "cấm phương tiện cá nhân vào trung tâm thành phố; cụm này "
  "không tự nó nói mọi phương tiện bị cấm ở mọi nơi.",
  en="Some cities now hold vehicle-free days, on which private "
     "vehicles are banned from the city centre.",
  vi="Một số thành phố nay tổ chức ngày cấm phương tiện cá nhân "
     "vào trung tâm thành phố.")
pair(2026, "de141", vi="ngày cấm phương tiện cá nhân vào trung "
                       "tâm thành phố",
     near_synonym_conditions="Chỉ như cách diễn giải trong phạm "
     "vi đề: phương tiện cá nhân bị cấm vào trung tâm thành phố "
     "trong ngày được chỉ định; days without motor traffic có "
     "thể xảy ra vì bất kỳ lý do nào.")
# de114 academic demands is workload/requirements, not pressure.
V(2025, "de114", 1, gloss="yêu cầu và khối lượng học tập",
  near_synonym_conditions="Academic pressure nhấn cảm giác căng "
  "thẳng; academic demands là yêu cầu và khối lượng công việc "
  "học tập đặt lên người học.",
  en="Academic demands rise sharply at university.",
  vi="Yêu cầu và khối lượng học tập tăng mạnh ở đại học.")
pair(2025, "de114", vi="yêu cầu và khối lượng học tập")
# de2 extensive example VI added excess ("quá dài"); specialist
# staff VI narrowed staff to teachers.
V(2026, "de2", 10, gloss="có quy mô/phạm vi lớn; nhiều",
  near_synonym_conditions="Lengthy chỉ độ dài thời gian và dễ "
  "mang sắc thái chê; extensive nói quy mô, phạm vi hoặc lượng "
  "lớn, không tự nó có nghĩa quá dài.",
  vi="Phải thừa nhận rằng một chương trình mỹ thuật bắt buộc có "
     "thời lượng và nội dung lớn có thể hạn chế lựa chọn môn học "
     "của học sinh hoặc gây áp lực lên những trường thiếu nguồn "
     "lực giảng dạy.")
_v = PROMPTS[(2026, "de2")]["tab2_vocabulary"][7]
if "thiếu giáo viên chuyên môn" in _v["example_vi"]:
    _v["example_vi"] = _v["example_vi"].replace(
        "thiếu giáo viên chuyên môn", "thiếu đội ngũ chuyên môn")
    bump("vocab_vi")
# de67 wildlife includes plants; gloss omitted them.
V(2025, "de67", 1,
  gloss="bảo tồn sinh vật hoang dã và sinh cảnh của chúng",
  near_synonym_conditions="Protection of wild animals hẹp ở "
  "động vật; wildlife conservation gồm cả động vật, thực vật "
  "hoang dã và sinh cảnh của chúng.",
  en="Wildlife conservation needs limited resources.",
  vi="Bảo tồn sinh vật hoang dã và sinh cảnh của chúng cần "
     "nguồn lực giới hạn.")
pair(2025, "de67",
     vi="bảo tồn sinh vật hoang dã và sinh cảnh của chúng",
     near_synonym_conditions="Protection of wild animals hẹp ở "
     "động vật; wildlife conservation gồm cả động vật, thực vật "
     "hoang dã và sinh cảnh của chúng, và là cụm danh từ.")
# de16 tab2 mental/cognitive conditions (see minor above).
V(2026, "de16", 1,
  near_synonym_conditions="Cognitive development là phát triển "
  "nhận thức (tập trung, trí nhớ, suy luận); mental development "
  "là cách nói rộng hơn về phát triển trí tuệ nói chung.")
V(2026, "de16", 2, gloss="phát triển trí tuệ",
  near_synonym_conditions="Mental development nói phát triển "
  "trí tuệ nói chung; cognitive development cụ thể hơn ở tập "
  "trung, trí nhớ và suy luận.")
_v = PROMPTS[(2026, "de16")]["tab2_vocabulary"][1]
if _v["example_vi"] != "Vui chơi hỗ trợ phát triển trí tuệ của " \
        "trẻ cũng như sức khỏe thể chất.":
    _v["example_vi"] = ("Vui chơi hỗ trợ phát triển trí tuệ của "
                        "trẻ cũng như sức khỏe thể chất.")
    bump("vocab_vi")
V(2026, "de16", 3, gloss="năng lực nhận thức",
  near_synonym_conditions="Cognitive skills là kỹ năng nhận "
  "thức rèn được; mental abilities là năng lực nhận thức nói "
  "chung, gồm tập trung, trí nhớ và suy luận.")
_v = PROMPTS[(2026, "de16")]["tab2_vocabulary"][2]
if _v["example_vi"] != "Đọc sách và vui chơi phát triển năng " \
        "lực nhận thức của trẻ.":
    _v["example_vi"] = ("Đọc sách và vui chơi phát triển năng "
                        "lực nhận thức của trẻ.")
    bump("vocab_vi")

# =====================================================================
# TAB3 data exact + minors
# =====================================================================
# de73 (2025) intro1 VI invents "some people" attribution.
phrase_replace(
    2025, "de73",
    vi_pairs=[("Một số người cho rằng sự phổ biến của thời trang "
               "và hàng tiêu dùng phản ánh rõ xu hướng bắt chước "
               "người khác của con người.",
               "Xu hướng bắt chước lẫn nhau của con người thể "
               "hiện ở sự phổ biến của thời trang và hàng tiêu "
               "dùng.")])
rebuild(2025, "de73")
# de80 (2025) for which: limits are ON extraction, not FOR it.
replace_matching(
    2025, "de80",
    "The defensible boundary is between essential household "
    "use, which should remain accessible, and wasteful or "
    "high-volume extraction, for which transparent limits "
    "protect the wider community.",
    en="The defensible boundary is between essential household "
       "use, which should remain accessible, and wasteful or "
       "high-volume extraction, which transparent limits should "
       "restrain to protect the wider community.",
    vi="Ranh giới hợp lý nằm giữa nhu cầu sử dụng thiết yếu của "
       "hộ gia đình, vốn cần được bảo đảm tiếp cận, và việc khai "
       "thác quá mức hoặc lãng phí, vốn cần giới hạn minh bạch để "
       "bảo vệ cộng đồng rộng hơn.",
    idea="Tổng hợp hai phía: Ranh giới hợp lý nằm giữa nhu cầu "
         "thiết yếu được bảo đảm tiếp cận và khai thác lãng phí "
         "bị giới hạn minh bạch để bảo vệ cộng đồng",
    words=["essential household use", "transparent limits"],
    structure="[tổng hợp hai phía] + which [mệnh đề quan hệ bổ "
              "nghĩa] + which [mệnh đề quan hệ bổ nghĩa] — cụm "
              "then chốt: transparent limits.",
    stances={"integrated"})
rebuild(2025, "de80", "integrated")
# de114 (2026) idea carries English "challenge".
idea_replace(
    2026, "de114", "Tòa độc lập, dịch vụ, challenge lạm quyền",
    "Lý do trực tiếp: Tòa án độc lập, dịch vụ dễ tiếp cận và "
    "cách rõ ràng để người dân phản đối việc lạm quyền")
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

# Sync every academic slot of a rebuilt stance from its source
# representative record first: a stale slot (e.g. de60 disagree
# b2s1 still "largely/phần lớn") would otherwise be rebuilt
# verbatim into tab4 even though the source was already fixed.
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

# =====================================================================
# TAB2 attestation corpus-wide (audit round 9): usage_kind must
# match verbatim attestation of the term in the question or the
# academic slot sentences learners see. in_sentence but not
# verbatim -> expansion; expansion but verbatim -> in_sentence.
# Runs after slot sync/tab4 rebuild so it sees final sentences.
# =====================================================================
for prompt in ACAD["prompts"]:
    corpus = (prompt["question"] + "\n" + "\n".join(
        s["en"] for st in prompt["stances"].values()
        for s in st["slots"])).lower()
    for v in prompt["tab2_vocabulary"]:
        attested = v["term"].lower() in corpus
        want = "in_sentence" if attested else "expansion"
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
