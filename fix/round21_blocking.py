#!/usr/bin/env python3
"""Round-21 (audit round 15) BLOCKING + minor data fixes.

Scope: 2025/2026 source + academic-v2 (tab1/tab2/slots/tab3/tab4/
position/label/route_labels) + handwriting.json.
No language-lab.js/index/docs, no commit. check.js guards match.

2025: de80 view A as they like; de35 impossible; de39 largely
partial (basic-test) condition.
2026: de138 tab1 integrated vs separate; de108 overall crime;
de5 chain discontinuity; de12 completely conditional; de56 most
condition; de61 ensure; de95 reasons. Minors attribution
de140/133/137, de2, de70 entitled, de28, de57, de58, de155.
Tab2: de18 just as effectively substitution; de12 increase/raise
warning condition (corpus scan); de68 transitional housing; de75
classroom instruction gloss; de96 irreversible loss example; minors.
Alt words cues corpus: agreement/boundary/mid-phrase trailing
prep/adj/object severed (exact sampled forms + corpus scan);
idea de86/de11; minors cues/structure.
Idempotent: exact-match/phrase edits no-op once applied; cue/idea
corpus rules find nothing on re-run; tab4 rebuild, attestation and
IPA canonicalisation are corpus sync.

Run: python3 fix/round21_blocking.py && python3 fix/cloze_assembly.py \
  && python3 fix/round3_exercises.py && python3 fix/round3b_frames.py \
  && python3 fix/round7_vocab_hints.py \
  && python3 fix/round10_tab3_data.py \
  && python3 fix/round15_blocking.py \
  && python3 fix/round16_blocking.py \
  && python3 fix/round17_blocking.py \
  && python3 fix/round18_blocking.py \
  && python3 fix/round19_blocking.py \
  && python3 fix/round20_blocking.py \
  && python3 fix/round21_blocking.py && node check.js
(round21 last so its propositions/tab2/cues see final slot
sentences after cloze regeneration. Round8 omitted: it can write
lab-topics.js.)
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
# de80 view A as they like: view A had been softened to household
# choice / basic-needs access / voluntary conservation, with alt
# routes capping unlimited waste in drought. That is the integrated
# boundary, not the right to use fresh water as they like. Restore
# the discretionary right wherever view A is presented (view_a body2,
# view_b/integrated body1, shared alt routes); view B intro/conclusion
# likewise say strictly control, not merely regulate.
phrase_replace(
    2025, "de80",
    en_pairs=[
        ("I give greater weight to people's right to decide how they use fresh water",
         "I give greater weight to people's right to use fresh water as they like"),
        ("I believe governments must regulate fresh-water use to limit waste",
         "I believe governments must strictly control fresh-water use to limit waste"),
        ("governments must regulate fresh-water use to ensure long-term sustainability",
         "governments must strictly control fresh-water use to ensure long-term sustainability"),
    ],
    vi_pairs=[
        ("tôi coi trọng hơn quyền của người dân quyết định cách dùng nước ngọt",
         "tôi coi trọng hơn quyền của người dân dùng nước ngọt theo ý mình"),
        ("tôi tin chính quyền phải điều tiết việc sử dụng nước ngọt để hạn chế lãng phí",
         "tôi tin chính phủ phải kiểm soát nghiêm việc sử dụng nước ngọt để hạn chế lãng phí"),
        ("chính quyền cần điều tiết việc sử dụng nước ngọt để đảm bảo nguồn cung lâu dài",
         "chính phủ phải kiểm soát nghiêm việc sử dụng nước ngọt để đảm bảo nguồn cung lâu dài"),
    ])
replace_matching(
    2025, "de80",
    "I favour people's right to use fresh water as they like because rigid quotas may fail to reflect differences in household needs.",
    vi="Tôi ủng hộ quyền của người dân dùng nước ngọt theo ý mình, vì hạn mức cứng có thể không phản ánh nhu cầu khác nhau của các hộ.",
    idea="Quan điểm A: quyền dùng nước ngọt theo ý mình",
    words=["right to use fresh water as they like", "rigid quotas"])
replace_matching(
    2025, "de80",
    "Supporters of household choice in water use emphasise access to water for daily living and worry that rigid restrictions may disadvantage households with different needs.",
    also_old=("Supporters of household choice in water use favour household choice and voluntary conservation rather than rigid consumption quotas.",),
    en="Supporters of the right to use fresh water as they like argue that people should be given that right because households and farmers know their own needs better than a central authority.",
    vi="Người ủng hộ quyền dùng nước ngọt theo ý mình cho rằng người dân nên được trao quyền đó vì hộ gia đình và nông dân hiểu nhu cầu của mình hơn cơ quan trung ương.",
    idea="Quan điểm A: quyền dùng theo ý mình, người dùng hiểu nhu cầu hơn",
    words=["right to use fresh water as they like", "know their own needs"])
replace_matching(
    2025, "de80",
    "In many rural communities, farmers and households depend entirely on local water sources for drinking, farming, and daily survival.",
    en="A large family, a small farm and a single resident may legitimately use very different amounts of water in the same week.",
    vi="Một gia đình đông người, một nông trại nhỏ và một người sống một mình có thể dùng lượng nước rất khác nhau trong cùng một tuần một cách chính đáng.",
    idea="Nhu cầu dùng nước khác nhau chính đáng giữa các hộ",
    words=["very different amounts of water", "small farm"])
replace_matching(
    2025, "de80",
    "On this view, reducing procedures and charges for basic household water helps people meet essential needs without unnecessary barriers.",
    en="On this view, people should decide for themselves how much water to use and for what purpose, rather than seeking permission under rigid quotas.",
    vi="Theo quan điểm này, người dân nên tự quyết định dùng bao nhiêu nước và dùng vào việc gì, thay vì phải xin phép theo hạn mức cứng.",
    idea="Quan điểm A: tự quyết lượng nước và mục đích dùng",
    words=["decide for themselves", "rigid quotas"])
replace_matching(
    2025, "de80",
    "Safeguarding access for essential household use and small-scale farming can protect basic health and rural livelihoods without permitting unlimited consumption.",
    en="Protecting that right lets households and small farms meet differing needs without being penalised for using more than an identical allowance.",
    vi="Bảo vệ quyền đó giúp hộ gia đình và nông trại nhỏ đáp ứng nhu cầu khác nhau mà không bị phạt vì dùng nhiều hơn một định mức giống hệt nhau.",
    idea="Quyền dùng theo ý mình tránh phạt nhu cầu khác nhau",
    words=["Protecting that right", "identical allowance"])
replace_matching(
    2025, "de80",
    "Clear information about local supply, combined with voluntary conservation, lets users adjust their own consumption without rigid quotas or heavy procedures for basic use.",
    en="Clear information about local supply, combined with voluntary conservation, lets users adjust their own consumption without rigid quotas or official permission for ordinary use.",
    vi="Thông tin rõ về nguồn cung địa phương, kết hợp tiết kiệm tự nguyện, giúp người dùng tự điều chỉnh mức dùng mà không cần hạn mức cứng hay xin phép chính thức cho việc dùng thường ngày.",
    idea="Thông tin + tự nguyện thay hạn mức cứng và xin phép",
    words=["voluntary conservation", "rigid quotas"])
replace_matching(
    2025, "de80",
    "Protecting this choice avoids penalising large households and small farms whose essential use is higher than average.",
    en="Protecting this choice avoids penalising large households and small farms whose use is higher than average.",
    vi="Bảo vệ lựa chọn này tránh phạt hộ đông người và nông trại nhỏ có mức dùng cao hơn trung bình.",
    idea="Quyền lựa chọn tránh phạt mức dùng cao hơn trung bình",
    words=["Protecting this choice", "higher than average"])
replace_matching(
    2025, "de80",
    "For example, a large household may need more basic water than a single resident, so an identical rigid quota would not reflect their needs.",
    en="For example, a large household may choose to use more water than a single resident, so an identical rigid quota would not reflect how each household uses water as it likes.",
    vi="Ví dụ, một hộ đông người có thể chọn dùng nhiều nước hơn hộ một người, nên hạn mức cứng giống nhau sẽ không phản ánh cách mỗi hộ dùng nước theo ý mình.",
    idea="Hạn mức giống nhau không phản ánh quyền dùng theo ý mình",
    words=["choose to use more water", "rigid quota"])
replace_matching(
    2025, "de80",
    "Flexible household access can account for differences in essential needs that rigid uniform limits may overlook.",
    en="Flexible access lets people use water as they like for differing household and farming needs that rigid uniform limits may overlook.",
    vi="Quyền tiếp cận linh hoạt giúp người dân dùng nước theo ý mình cho nhu cầu hộ gia đình và nông nghiệp khác nhau mà hạn mức cứng nhắc đồng loạt dễ bỏ qua.",
    idea="Tiếp cận linh hoạt: dùng nước theo ý mình, nhu cầu khác nhau",
    words=["use water as they like", "rigid uniform limits"])
replace_matching(
    2025, "de80",
    "For instance, a household caring for several children may need more water for hygiene than one person living alone.",
    en="For instance, a household caring for several children may choose to use more water for washing and a garden than one person living alone.",
    vi="Chẳng hạn, gia đình chăm sóc nhiều trẻ có thể chọn dùng nhiều nước hơn cho giặt giũ và vườn tược so với một người sống một mình.",
    idea="Ví dụ chọn dùng nhiều nước hơn cho giặt giũ, vườn tược",
    words=["choose to use more water", "washing and a garden"])
replace_matching(
    2025, "de80",
    "A fair system can therefore protect ordinary choice in daily use without allowing unlimited waste during drought.",
    en="A fair system can therefore protect people's right to use fresh water as they like rather than imposing strict government control on ordinary choices.",
    vi="Vì vậy, hệ thống công bằng có thể bảo vệ quyền của người dân dùng nước ngọt theo ý mình thay vì áp kiểm soát nghiêm của chính phủ lên lựa chọn thường ngày.",
    idea="Bảo vệ quyền dùng theo ý mình, không kiểm soát nghiêm",
    words=["right to use fresh water as they like",
           "strict government control"])
route_label_phrase(2025, "de80", [
    ("quyền tiếp cận linh hoạt của hộ gia đình có thể tính đến nhu cầu thiết yếu khác nhau mà hạn mức cứng nhắc đồng loạt dễ bỏ qua",
     "quyền tiếp cận linh hoạt giúp người dân dùng nước theo ý mình cho nhu cầu khác nhau mà hạn mức cứng nhắc đồng loạt dễ bỏ qua"),
    ("theo quan điểm này, giảm thủ tục và chi phí đối với lượng nước sinh hoạt cơ bản giúp người dân đáp ứng nhu cầu mà không gặp rào cản không cần thiết",
     "theo quan điểm này, người dân tự quyết định dùng bao nhiêu nước và dùng vào việc gì thay vì xin phép theo hạn mức cứng"),
    ("ở nhiều cộng đồng nông thôn, nông dân và hộ gia đình phụ thuộc hoàn toàn vào nguồn nước địa phương cho uống, canh tác và sinh tồn hàng ngày",
     "gia đình đông người, nông trại nhỏ và người sống một mình dùng lượng nước rất khác nhau một cách chính đáng"),
])
set_position(
    2025, "de80", "view_b_stronger",
    pos="Dù một số người nhấn mạnh quyền dùng nước ngọt theo ý mình, tôi tin chính phủ phải kiểm soát nghiêm việc sử dụng nước ngọt để hạn chế lãng phí và bảo vệ nguồn cung lâu dài, đồng thời bảo đảm đủ nước cho nhu cầu cơ bản.")

# de35 impossible: largely_agree redefined the proposition with
# "fully", critics in largely_disagree softened impossible to
# extremely difficult, tab1 added truly. Restore impossible.
phrase_replace(
    2025, "de35",
    en_pairs=[
        ("impossible to be a fully responsible tourist",
         "impossible to be a responsible tourist"),
    ],
    vi_pairs=[
        ("không thể trở thành du khách hoàn toàn có trách nhiệm",
         "không thể trở thành du khách có trách nhiệm"),
        ("Phần lớn đồng ý với không thể ở mức chịu trách nhiệm hoàn toàn",
         "Phần lớn đồng ý rằng không thể trở thành du khách có trách nhiệm"),
        ("xác định dịch vụ thực sự có trách nhiệm hơn",
         "xác định dịch vụ có trách nhiệm"),
    ])
replace_matching(
    2025, "de35",
    "Critics argue that being a truly responsible tourist is extremely difficult because modern travel is inherently environmentally damaging.",
    en="Critics argue that it is impossible to be a responsible tourist because modern travel is inherently environmentally damaging.",
    vi="Các nhà phê bình cho rằng không thể trở thành du khách có trách nhiệm vì du lịch hiện đại vốn gây hại cho môi trường.",
    idea="Quan điểm đối lập: không thể là du khách có trách nhiệm",
    words=["impossible to be a responsible tourist",
           "inherently environmentally damaging"])
tab1(2025, "de35", 1,
     en="Although some travellers now pay attention to protecting local culture and the environment, others argue that a responsible tourist cannot exist.",
     vi="Dù một số du khách nay chú ý bảo vệ văn hóa địa phương và môi trường, những người khác cho rằng du khách có trách nhiệm không thể tồn tại.",
     note="Cannot exist giữ tính bất khả thi của impossible; không thêm truly/fully và không làm mềm thành difficult/unrealistic.")
set_position(
    2025, "de35", "largely_agree",
    pos="Dù thừa nhận lựa chọn có ý thức có thể giảm tác hại, tôi phần lớn đồng ý rằng không thể trở thành du khách có trách nhiệm, vì du khách ít kiểm soát tác động vận chuyển và chuỗi cung ứng địa phương.")

# de39 largely partial condition: largely_agree only supported a
# basic test; completely_agree alt routes added short/affordable.
# The proposition is requiring cyclists to pass a test.
replace_matching(
    2025, "de39",
    "While I acknowledge that mandatory testing may discourage cycling without fixing unsafe roads, I largely support a basic test because it can check essential knowledge and encourage preparation before using public roads.",
    en="While I acknowledge that mandatory testing may discourage cycling without fixing unsafe roads, I largely agree that cyclists should be required to pass a test before using public roads, because it can check essential knowledge and encourage preparation.",
    vi="Dù thừa nhận kiểm tra bắt buộc có thể làm giảm việc đi xe đạp mà không sửa được đường nguy hiểm, tôi phần lớn đồng ý rằng người đi xe đạp nên phải vượt qua một bài kiểm tra trước khi dùng đường công cộng, vì nó có thể xác nhận kiến thức thiết yếu và khuyến khích chuẩn bị.",
    idea="Phần lớn đồng ý: bắt buộc vượt qua bài kiểm tra trước khi dùng đường công cộng",
    words=["I largely agree", "required to pass a test"],
    stances={"largely_agree"})
replace_matching(
    2025, "de39",
    "I largely support a basic test to verify knowledge and encourage preparation, although barriers to cycling and unsafe road conditions still need attention.",
    en="I largely agree that cyclists should be required to pass a test before using public roads, because the requirement verifies knowledge and encourages preparation, although barriers to cycling and unsafe road conditions still need attention.",
    vi="Tôi phần lớn đồng ý rằng người đi xe đạp nên phải vượt qua một bài kiểm tra trước khi dùng đường công cộng, vì yêu cầu đó xác nhận kiến thức và khuyến khích chuẩn bị, dù vẫn cần xử lý những rào cản khiến người dân ngại đi xe đạp cũng như các điều kiện đường sá nguy hiểm.",
    idea="Kết phần lớn đồng ý: bắt buộc vượt qua bài kiểm tra",
    words=["I largely agree", "required to pass a test"],
    stances={"largely_agree"})
phrase_replace(
    2025, "de39",
    en_pairs=[
        ("A basic test could cover signalling",
         "The test could cover signalling"),
        ("A basic assessment can reveal misunderstandings",
         "An assessment can reveal misunderstandings"),
    ],
    vi_pairs=[
        ("Một bài kiểm tra cơ bản có thể bao gồm tín hiệu",
         "Bài kiểm tra đó có thể bao gồm tín hiệu"),
        ("Bài đánh giá cơ bản có thể bộc lộ hiểu nhầm",
         "Một bài đánh giá có thể bộc lộ hiểu nhầm"),
    ])
route_label_phrase(2025, "de39", [
    ("một bài kiểm tra cơ bản có thể bao gồm tín hiệu",
     "bài kiểm tra đó có thể bao gồm tín hiệu"),
    ("bài đánh giá cơ bản có thể bộc lộ hiểu nhầm",
     "một bài đánh giá có thể bộc lộ hiểu nhầm"),
])
replace_matching(
    2025, "de39",
    "A short practical test can set beginners a clear, achievable target: a handful of essential skills to practise rather than a long list of rules to memorise.",
    en="A practical test can set beginners a clear target: essential skills to practise rather than a long list of rules to memorise.",
    vi="Một bài kiểm tra thực hành có thể đặt ra cho người mới một mục tiêu rõ ràng: các kỹ năng thiết yếu cần luyện tập thay vì một danh sách dài các quy tắc phải ghi nhớ.",
    idea="Bài kiểm tra thực hành đặt mục tiêu kỹ năng thiết yếu",
    words=["practical test", "essential skills to practise"],
    stances={"completely_agree"})
replace_matching(
    2025, "de39",
    "Keeping the requirement short and affordable also makes beginners more likely to complete it, so the safety benefit reaches the riders who need preparation most.",
    en="Requiring every beginner to pass it also makes preparation universal, so the safety benefit reaches the riders who need preparation most.",
    vi="Yêu cầu mọi người mới phải vượt qua bài kiểm tra cũng khiến việc chuẩn bị trở nên phổ quát, nhờ đó lợi ích an toàn đến được với những người cần chuẩn bị nhất.",
    idea="Yêu cầu phổ quát khiến chuẩn bị phổ quát",
    words=["Requiring every beginner to pass it", "preparation universal"],
    stances={"completely_agree"})
replace_matching(
    2025, "de39",
    "For example, a beginner might pass a brief practical check at a local centre in a single morning, then ride to work the same week with the signalling and observation habits the test required.",
    en="For example, a beginner who passes a practical check at a local centre can then ride to work with the signalling and observation habits the test required.",
    vi="Ví dụ, một người mới vượt qua bài kiểm tra thực hành tại trung tâm địa phương sau đó có thể đạp xe đi làm với thói quen ra hiệu và quan sát mà bài kiểm tra yêu cầu.",
    idea="Ví dụ vượt qua kiểm tra thực hành, thói quen ra hiệu/quan sát",
    words=["passes a practical check", "signalling and observation habits"],
    stances={"completely_agree"})
set_position(
    2025, "de39", "largely_agree",
    pos="Dù thừa nhận kiểm tra bắt buộc có thể làm giảm việc đi xe đạp mà không sửa được đường nguy hiểm, tôi phần lớn đồng ý rằng người đi xe đạp nên phải vượt qua một bài kiểm tra trước khi dùng đường công cộng, vì nó có thể xác nhận kiến thức thiết yếu và khuyến khích chuẩn bị.")

# =====================================================================
# 2026 BLOCKING
# =====================================================================
# de138 tab1 integrated vs separate: tab1 analysis listed embedding
# as a third prompt view, supporters presented learning news (not as
# a subject), view_a conclusion conditioned on a short course, and
# the geography-embedding chain sat in view_a's concession body while
# integrated body2 never argued integration. Separate subject is
# view A, waste of valuable time is view B, embedding is only the
# integrated own opinion.
def tab1_list_edit(year, de, field, idx, text):
    lst = PROMPTS[(year, de)]["tab1_paraphrase"][field]
    if lst[idx] != text:
        lst[idx] = text
        bump("tab1_list")


tab1_list_edit(2026, "de138", "analysis", 0,
               "Quan điểm A: học tin tức quốc tế như một môn riêng trong thời khóa biểu để phát triển tư duy phản biện/nhận thức toàn cầu qua hướng dẫn.")
tab1_list_edit(2026, "de138", "analysis", 1,
               "Quan điểm B: học như một môn riêng lãng phí thời gian quý báu vì thời gian chương trình hạn chế, tin thay đổi nhanh.")
tab1_list_edit(2026, "de138", "analysis", 2,
               "Ý kiến tích hợp (không phải quan điểm của đề): lồng tin vào môn hiện có thay vì tạo môn riêng; phải nêu rõ ranh giới này, không trình bày việc lồng ghép như quan điểm A.")
tab1_list_edit(2026, "de138", "pitfalls", 0,
               "Thêm compulsory làm đổi cả hai view; gọi lồng ghép vào môn hiện có là quan điểm A cũng đổi đề, vì A là học như một môn riêng.")
replace_matching(
    2026, "de138",
    "Supporters of teaching international news argue that learning international news can bring significant benefits and broaden students' horizons.",
    en="Supporters of studying international news as a subject argue that a dedicated subject can bring significant benefits and broaden students' horizons.",
    vi="Người ủng hộ học tin tức quốc tế như một môn riêng cho rằng một môn chuyên biệt có thể mang lại lợi ích đáng kể và mở rộng tầm nhìn của học sinh.",
    idea="Quan điểm A: môn riêng mang lại lợi ích, mở rộng tầm nhìn",
    words=["studying international news as a subject", "dedicated subject"])
replace_matching(
    2026, "de138",
    "On balance, a short, regular international-news course deserves a place in secondary schools if it develops source-checking and global understanding rather than testing pupils on memorised headlines.",
    en="On balance, secondary school students should study international news as a subject, because a dedicated subject develops source-checking and global understanding rather than wasting valuable time.",
    vi="Xét tổng thể, học sinh trung học nên học tin tức quốc tế như một môn riêng, vì một môn chuyên biệt phát triển kỹ năng kiểm tra nguồn tin và hiểu biết toàn cầu thay vì lãng phí thời gian quý báu.",
    idea="Kết quan điểm A: học như môn riêng, không lãng phí thời gian",
    words=["study international news as a subject", "dedicated subject"],
    stances={"view_a_stronger"})
# view_a concession alt: embedding chain -> waste-of-time chain.
replace_matching(
    2026, "de138",
    "A geography teacher can use a current report about a drought during an existing unit on water supply.",
    en="A separate weekly period must be taken from somewhere else in an already crowded timetable.",
    vi="Một tiết riêng hằng tuần phải lấy thời gian từ phần khác trong thời khóa biểu vốn đã chật.",
    idea="Quan điểm B: tiết riêng chiếm thời gian môn khác",
    words=["separate weekly period", "crowded timetable"],
    stances={"view_a_stronger"})
replace_matching(
    2026, "de138",
    "The lesson already gives pupils concepts they can use to ask why the event happened and who was affected.",
    en="The displaced lesson may be one in which pupils still need guided practice in a core skill.",
    vi="Bài học bị thay thế có thể là bài mà học sinh vẫn cần luyện tập có hướng dẫn cho một kỹ năng cốt lõi.",
    idea="Quan điểm B: mất luyện tập kỹ năng cốt lõi",
    words=["displaced lesson", "core skill"],
    stances={"view_a_stronger"})
replace_matching(
    2026, "de138",
    "The report gives the topic a real application without requiring a separate period each week.",
    en="That loss is why critics call the separate subject a waste of valuable time rather than a harmless addition.",
    vi="Mất mát đó là lý do người phê phán gọi môn riêng là lãng phí thời gian quý báu thay vì một phần bổ sung vô hại.",
    idea="Quan điểm B: môn riêng lãng phí thời gian quý báu",
    words=["waste of valuable time", "separate subject"],
    stances={"view_a_stronger"})
# integrated body2 primary: critics chain -> integration mechanism.
replace_matching(
    2026, "de138",
    "Critics of making international news a separate school subject argue that making international news a separate subject at school is a waste of academic time.",
    en="Integrating international news into existing lessons captures its benefits without creating a separate subject that wastes valuable time.",
    vi="Lồng ghép tin tức quốc tế vào bài học hiện có giữ được lợi ích của nó mà không tạo môn riêng lãng phí thời gian quý báu.",
    idea="Tích hợp: lồng vào bài hiện có, không tạo môn riêng",
    words=["Integrating international news into existing lessons",
           "separate subject"],
    stances={"integrated"})
replace_matching(
    2026, "de138",
    "International events change rapidly, and some political conflicts may be difficult for secondary-school students to understand without careful guidance.",
    en="Teachers can select reports that fit the concepts already being taught, so rapidly changing events are met with the guidance pupils need.",
    vi="Giáo viên có thể chọn bản tin khớp khái niệm đang dạy, để sự kiện thay đổi nhanh được tiếp cận với hướng dẫn học sinh cần.",
    idea="Tích hợp: chọn tin khớp khái niệm đang dạy",
    words=["select reports", "concepts already being taught"],
    stances={"integrated"})
replace_matching(
    2026, "de138",
    "A school that adds a weekly news lesson must find time for it in an already crowded timetable.",
    en="A geography teacher can use a current report about a drought during an existing unit on water supply.",
    vi="Giáo viên địa lý có thể dùng bản tin mới về hạn hán trong bài học sẵn có về nguồn nước.",
    idea="Ví dụ tích hợp: bản tin hạn hán trong bài nguồn nước",
    words=["current report about a drought", "existing unit"],
    stances={"integrated"})
replace_matching(
    2026, "de138",
    "If the slot replaces a reading workshop, pupils who still need guided practice may lose regular help with a core skill.",
    en="The lesson already gives pupils concepts they can use to ask why the event happened and who was affected.",
    vi="Bài học sẵn có cho học sinh khái niệm để hỏi vì sao sự kiện xảy ra và ai bị ảnh hưởng.",
    idea="Tích hợp: khái niệm sẵn có giúp phân tích bản tin",
    words=["concepts they can use", "who was affected"],
    stances={"integrated"})
replace_matching(
    2026, "de138",
    "The same pupils may then struggle to interpret the news reports that the new subject asks them to read.",
    en="The report gives the topic a real application without requiring a separate period each week.",
    vi="Bản tin cho chủ đề một ứng dụng thực tế mà không cần tiết riêng hằng tuần.",
    idea="Tích hợp: ứng dụng thực tế, không cần tiết riêng",
    words=["real application", "separate period"],
    stances={"integrated"})
route_label(2026, "de138", "integrated", "body2", "primary",
            "Chính — giáo viên địa lý dùng bản tin hạn hán trong bài học sẵn có về nguồn nước, không tạo môn riêng")
route_label(2026, "de138", "view_a_stronger", "body1", "alternative",
            "Thay thế — tiết riêng hằng tuần lấy thời gian từ thời khóa biểu đã chật, lãng phí thời gian quý báu")

# de108 alt detail slot: chained replaces once duplicated the result
# sentence into detail; restore the evidence-use step there.
_r108 = rec(2026, "de108", "completely_agree", "body2",
            "alternative", "b2_six_a_detail")
if _r108["en"].startswith("That route into lawful work"):
    set_rec(2026, "de108", "completely_agree", "body2",
            "alternative", "b2_six_a_detail",
            en="That evidence can then be used to apply for work or continue training without repeating the entire course.",
            vi="Bằng chứng đó sau đó có thể dùng để ứng tuyển việc làm hoặc học tiếp mà không phải lặp lại toàn bộ khóa học.",
            idea="Chứng chỉ cộng đồng dùng để ứng tuyển, học tiếp",
            words=["apply for work", "continue training"])

# de108 overall crime: largely/completely agree were narrowed to
# long-term / non-dangerous offenders, never more effective overall
# in addressing crime; completely alt used in-prison courses.
replace_matching(
    2026, "de108",
    "While imprisonment remains necessary for serious crimes, I largely agree that better education is a more effective long-term way to reduce crime because it addresses the root causes of offending.",
    en="While imprisonment remains necessary for serious crimes, I largely agree that better education is more effective overall in addressing crime because it addresses the root causes of offending.",
    vi="Dù tù giam vẫn cần thiết với tội nghiêm trọng, tôi phần lớn đồng ý rằng giáo dục tốt hơn hiệu quả hơn nói chung trong xử lý tội phạm vì nó xử lý nguyên nhân gốc rễ của phạm tội.",
    idea="Phần lớn đồng ý: giáo dục hiệu quả hơn nói chung",
    words=["I largely agree", "more effective overall"],
    stances={"largely_agree"})
replace_matching(
    2026, "de108",
    "However, I largely agree that better education is a more effective long-term solution because it addresses the root causes of crime.",
    en="However, I largely agree that better education is more effective overall in addressing crime because it addresses the root causes of crime.",
    vi="Tuy nhiên, tôi phần lớn đồng ý rằng giáo dục tốt hơn hiệu quả hơn nói chung trong xử lý tội phạm vì nó giải quyết nguyên nhân gốc rễ của tội phạm.",
    idea="Giáo dục hiệu quả hơn nói chung, xử lý nguyên nhân gốc",
    words=["more effective overall", "root causes of crime"],
    stances={"largely_agree"})
replace_matching(
    2026, "de108",
    "I give greater weight to education as a long-term way to reduce crime because it can expand lawful opportunities and help young people learn to handle conflict, though imprisonment remains necessary for serious threats.",
    en="I largely agree that better education is more effective overall in addressing crime because it can expand lawful opportunities and help young people learn to handle conflict, though imprisonment remains necessary for serious threats.",
    vi="Tôi phần lớn đồng ý rằng giáo dục tốt hơn hiệu quả hơn nói chung trong xử lý tội phạm vì nó có thể mở rộng cơ hội hợp pháp và giúp người trẻ học cách xử lý xung đột, dù việc giam giữ vẫn cần thiết khi có mối đe dọa nghiêm trọng.",
    idea="Kết phần lớn đồng ý: giáo dục hiệu quả hơn nói chung",
    words=["I largely agree", "more effective overall"],
    stances={"largely_agree"})
replace_matching(
    2026, "de108",
    "I completely agree that better education is more effective than prison, because it prevents offending by widening legitimate opportunities and, for non-dangerous offenders, community-based education and vocational training reduce reoffending better than custody.",
    en="I completely agree that better education is more effective overall in addressing crime than prison, because it prevents offending by widening legitimate opportunities and community-based education and vocational training reduce reoffending better than custody.",
    vi="Tôi hoàn toàn đồng ý rằng giáo dục tốt hơn hiệu quả hơn nói chung trong xử lý tội phạm so với tù giam, vì nó phòng ngừa phạm tội bằng cách mở rộng cơ hội hợp pháp và giáo dục cùng đào tạo nghề trong cộng đồng giảm tái phạm tốt hơn giam giữ.",
    idea="Hoàn toàn đồng ý: giáo dục hiệu quả hơn nói chung",
    words=["I completely agree", "more effective overall"],
    stances={"completely_agree"})
replace_matching(
    2026, "de108",
    "Better education is a more effective long-term solution because it addresses some root causes of offending.",
    en="Better education is more effective overall in addressing crime because it addresses the root causes of offending.",
    vi="Giáo dục tốt hơn hiệu quả hơn nói chung trong xử lý tội phạm vì nó xử lý nguyên nhân gốc rễ của hành vi phạm tội.",
    idea="Giáo dục hiệu quả hơn nói chung, nguyên nhân gốc",
    words=["more effective overall", "root causes of offending"],
    stances={"completely_agree"})
replace_matching(
    2026, "de108",
    "For non-dangerous offenders, education and vocational training in the community can reduce reoffending by improving legitimate employment prospects without the disruption of custody.",
    en="For people who have offended, education and vocational training in the community can reduce reoffending by improving legitimate employment prospects without the disruption of custody.",
    vi="Với người đã phạm tội, giáo dục và đào tạo nghề trong cộng đồng có thể giảm tái phạm bằng cách cải thiện cơ hội việc làm hợp pháp mà không gây gián đoạn như giam giữ.",
    idea="Đào tạo trong cộng đồng giảm tái phạm",
    words=["education and vocational training in the community",
           "reduce reoffending"],
    stances={"completely_agree"})
replace_matching(
    2026, "de108",
    "In conclusion, better education is more effective than prison: it prevents offending by expanding legitimate opportunities, and community-based training helps non-dangerous offenders into lawful work instead of returning them from custody with the same disadvantages.",
    en="In conclusion, I completely agree that better education is more effective overall in addressing crime than prison: it prevents offending by expanding legitimate opportunities, and community-based training helps people who have offended into lawful work instead of returning them from custody with the same disadvantages.",
    vi="Tóm lại, tôi hoàn toàn đồng ý rằng giáo dục tốt hơn hiệu quả hơn nói chung trong xử lý tội phạm so với tù giam: nó phòng ngừa phạm tội bằng cách mở rộng cơ hội hợp pháp, và đào tạo trong cộng đồng giúp người đã phạm tội vào việc làm hợp pháp thay vì trả họ từ giam giữ về với cùng bất lợi cũ.",
    idea="Kết hoàn toàn đồng ý: giáo dục hiệu quả hơn nói chung",
    words=["I completely agree", "more effective overall"],
    stances={"completely_agree"})
# completely alt: in-prison course chain -> community course chain.
replace_matching(
    2026, "de108",
    "Prisoners who leave custody with weak qualifications and limited work experience may struggle to obtain lawful employment.",
    en="People who leave custody with weak qualifications and limited work experience may struggle to obtain lawful employment, which is one reason custody alone performs poorly.",
    vi="Người ra tù với bằng cấp yếu và ít kinh nghiệm làm việc có thể khó tìm việc hợp pháp, đó là một lý do giam giữ đơn thuần kém hiệu quả.",
    idea="Giam giữ đơn thuần để lại bằng cấp yếu, khó tìm việc",
    words=["weak qualifications", "lawful employment"],
    stances={"completely_agree"})
replace_matching(
    2026, "de108",
    "A short course in custody has limited value if employers cannot tell what standard its certificate represents.",
    en="A community course assessed to a recognised standard gives the learner evidence of skills that employers can understand.",
    vi="Khóa học trong cộng đồng được đánh giá theo chuẩn được công nhận cho người học bằng chứng kỹ năng mà nhà tuyển dụng hiểu được.",
    idea="Khóa cộng đồng theo chuẩn được công nhận",
    words=["community course", "recognised standard"],
    stances={"completely_agree"})
replace_matching(
    2026, "de108",
    "Using the same assessment as a recognised vocational course gives the learner evidence of skills that can be understood outside prison.",
    en="That evidence can then be used to apply for work or continue training without repeating the entire course.",
    vi="Bằng chứng đó sau đó có thể dùng để ứng tuyển việc làm hoặc học tiếp mà không phải lặp lại toàn bộ khóa học.",
    idea="Chứng chỉ cộng đồng dùng để ứng tuyển, học tiếp",
    words=["apply for work", "continue training"],
    stances={"completely_agree"})
replace_matching(
    2026, "de108",
    "The learner can then use that evidence to apply for work or continue training without repeating the entire course.",
    en="That route into lawful work is exactly what custody by itself does not provide.",
    vi="Con đường vào việc làm hợp pháp đó chính là điều giam giữ đơn thuần không cung cấp.",
    idea="Đào tạo mở đường việc làm hợp pháp, giam giữ không",
    words=["route into lawful work", "custody by itself"],
    stances={"completely_agree"})
replace_matching(
    2026, "de108",
    "For example, a prisoner who completes a welding course assessed to the same national standard as a college course can show a local employer a certificate whose meaning the employer already understands.",
    en="For example, a learner who completes a community welding course assessed to the same national standard as a college course can show a local employer a certificate whose meaning the employer already understands.",
    vi="Ví dụ, người học hoàn thành khóa hàn trong cộng đồng được đánh giá theo cùng chuẩn quốc gia như khóa ở trường cao đẳng có thể cho nhà tuyển dụng địa phương xem chứng chỉ mà họ đã hiểu ý nghĩa.",
    idea="Ví dụ khóa hàn cộng đồng theo chuẩn quốc gia",
    words=["community welding course", "national standard"],
    stances={"completely_agree"})
set_position(
    2026, "de108", "largely_agree",
    pos="Dù tù giam vẫn cần thiết với tội nghiêm trọng, tôi phần lớn đồng ý rằng giáo dục tốt hơn hiệu quả hơn nói chung trong xử lý tội phạm vì mở cơ hội hợp pháp và xử lý xung đột trước bạo lực.")
set_position(
    2026, "de108", "completely_agree",
    pos="Tôi hoàn toàn đồng ý rằng giáo dục tốt hơn hiệu quả hơn nói chung trong xử lý tội phạm so với tù giam: phòng ngừa từ trường học/cộng đồng và đào tạo nghề ngoài tù giảm phạm tội và tái phạm tốt hơn giam giữ.")

# de5 chain discontinuity: primary national-action chain jumped from
# local climate adaptation (flood/heat) to vehicle emissions/cleaner
# air. Align branch/detail/result on the city air-pollution example.
replace_matching(
    2026, "de5",
    "Local adaptation to climate change illustrates the limit of the claim: flood defences and heat plans are decided within one jurisdiction, even though the underlying risk is global.",
    also_old=("Local adaptation to climate change illustrates this point: flood defences and heat plans are decided within one jurisdiction, even though the underlying risk is global.",),
    en="Urban air pollution illustrates the limit of the claim: the vehicles and factories producing a city's emissions sit within one jurisdiction, even though the health risk is worldwide.",
    vi="Ô nhiễm không khí đô thị cho thấy giới hạn của khẳng định: phương tiện và nhà máy tạo khí thải của một thành phố nằm trong một khu vực pháp lý, dù rủi ro sức khỏe mang tính toàn thế giới.",
    idea="Ví dụ ô nhiễm đô thị: nguồn thải trong một khu vực pháp lý",
    words=["Urban air pollution", "one jurisdiction"])
route_label_phrase(2026, "de5", [
    ("thích ứng khí hậu ở địa phương cho thấy giới hạn của khẳng định: đê chống lũ và kế hoạch ứng phó nắng nóng được quyết định trong phạm vi một khu vực pháp lý, dù rủi ro nền tảng mang tính toàn cầu",
     "ô nhiễm không khí đô thị: nguồn thải trong một khu vực pháp lý, rủi ro sức khỏe toàn thế giới"),
    ("thích ứng khí hậu ở địa phương minh họa điểm này: đê chống lũ và kế hoạch ứng phó nắng nóng được quyết định trong phạm vi một khu vực pháp lý, dù rủi ro nền tảng mang tính toàn cầu",
     "ô nhiễm không khí đô thị: nguồn thải trong một khu vực pháp lý, rủi ro sức khỏe toàn thế giới"),
])

# de12 completely conditional: completely_disagree only defended
# targeted investment when it creates reusable methods (value must
# be demonstrated first); completely_agree body2 only argued to
# limit spending. Make both unconditional on the proposition.
phrase_replace(
    2026, "de12",
    en_pairs=[
        ("is not justified merely because other needs exist",
         "is not justified because there are more beneficial ways to spend it"),
        ("whose benefits justify the spending alongside essential public services",
         "whose benefits justify the spending"),
    ],
    vi_pairs=[
        ("là không chính đáng chỉ vì còn những nhu cầu khác",
         "là không chính đáng vì có những cách chi tiêu có lợi hơn"),
        ("với lợi ích biện minh cho khoản chi song song với dịch vụ công thiết yếu",
         "với lợi ích biện minh cho khoản chi"),
        ("cần so sánh khoản chi lớn cho một nhiệm vụ bổ sung với khoản đầu tư trực tiếp để cải thiện điều kiện sống và sức khỏe",
         "cần so sánh tiền chi cho phát triển công nghệ cho một nhiệm vụ khám phá vũ trụ với cải thiện trực tiếp điều kiện sống và sức khỏe"),
    ])
replace_matching(
    2026, "de12",
    "Targeted investment in space technology can be worthwhile when it creates research methods that can be tested and reused beyond a single mission.",
    en="Money spent on developing technology for space exploration is justified because it creates research methods that can be tested and reused beyond a single mission.",
    vi="Tiền chi cho phát triển công nghệ khám phá vũ trụ là chính đáng vì nó tạo ra phương pháp nghiên cứu có thể kiểm nghiệm và tái sử dụng ngoài một sứ mệnh duy nhất.",
    idea="Hoàn toàn không đồng ý: chi công nghệ vũ trụ chính đáng, phương pháp tái sử dụng",
    words=["Money spent on developing technology for space exploration",
           "reused beyond a single mission"],
    stances={"completely_disagree"})
replace_matching(
    2026, "de12",
    "Unlike a one-off result, a documented technique can benefit other researchers, although its wider value must be demonstrated before it is used to justify the initial expense.",
    en="Unlike a one-off result, a documented technique can benefit other researchers, and that wider value is part of what justifies the initial expense.",
    vi="Khác với kết quả chỉ dùng một lần, một kỹ thuật được mô tả đầy đủ có thể hữu ích cho những nhóm nghiên cứu khác, và giá trị mở rộng đó là một phần biện minh cho chi phí ban đầu.",
    idea="Kỹ thuật tái sử dụng biện minh chi phí ban đầu",
    words=["documented technique", "justifies the initial expense"],
    stances={"completely_disagree"})
replace_matching(
    2026, "de12",
    "A separate reason to limit spending on new space technology is that its practical benefits can be uncertain and slow to materialise.",
    en="A separate reason why this spending is not justified is that its practical benefits can be uncertain and slow to materialise.",
    vi="Một lý do riêng khiến khoản chi này không chính đáng là lợi ích thực tế của nó có thể không chắc chắn và đến chậm.",
    idea="Chi không chính đáng: lợi ích không chắc chắn, đến chậm",
    words=["not justified", "uncertain and slow to materialise"],
    stances={"completely_agree"})
set_position(
    2026, "de12", "completely_disagree",
    pos="Tôi hoàn toàn không đồng ý rằng tiền chi cho phát triển công nghệ khám phá vũ trụ là không chính đáng vì có những cách chi tiêu có lợi hơn: phát triển công nghệ này tạo ra phương pháp nghiên cứu và tài liệu giáo dục dùng lại được, với lợi ích biện minh cho khoản chi.")

# de56 most condition: largely_agree majority only if practical-gap
# costs exceeded other shortfalls, after essential teaching protected;
# completely_disagree only rejected a general rule; completely_agree
# body1 said largest share, not most. Restore most = more than half.
replace_matching(
    2026, "de56",
    "A majority allocation for science is not defensible if it prevents schools from teaching other essential subjects adequately.",
    en="Other essential subjects still need adequate teaching, but that requirement does not by itself rule out a majority allocation for science.",
    vi="Các môn thiết yếu khác vẫn cần được dạy đầy đủ, nhưng yêu cầu đó tự nó không loại trừ việc phân bổ quá nửa ngân sách cho khoa học.",
    idea="Nhượng bộ: môn khác cần dạy đầy đủ, không loại trừ đa số cho khoa học",
    words=["majority allocation for science", "adequate teaching"],
    stances={"largely_agree"})
replace_matching(
    2026, "de56",
    "Nevertheless, giving science more than half the teaching budget can be justified if closing verified practical-training gaps would cost more than all the urgent shortfalls across other subjects.",
    en="Nevertheless, most government funding should be invested in teaching science subjects rather than other subjects, because practical training for national development is costly and skills shortages are pressing.",
    vi="Tuy vậy, phần lớn kinh phí của chính phủ nên được đầu tư vào dạy các môn khoa học thay vì các môn khác, vì đào tạo thực hành phục vụ phát triển quốc gia tốn kém và thiếu nhân lực là vấn đề cấp bách.",
    idea="Phần lớn đồng ý: đa số kinh phí cho dạy khoa học",
    words=["most government funding", "teaching science subjects"],
    stances={"largely_agree"})
replace_matching(
    2026, "de56",
    "I largely agree that most government funding should be invested in teaching science subjects rather than other subjects to promote national development, after essential non-science teaching is protected.",
    en="I largely agree that most government funding should be invested in teaching science subjects rather than other subjects to promote national development, with essential non-science teaching funded from the remaining share.",
    vi="Tôi phần lớn đồng ý rằng phần lớn kinh phí của chính phủ nên được đầu tư vào dạy các môn khoa học thay vì các môn khác để thúc đẩy phát triển quốc gia, với các môn ngoài khoa học thiết yếu được tài trợ từ phần ngân sách còn lại.",
    idea="Kết phần lớn đồng ý: đa số cho khoa học, phần còn lại cho môn thiết yếu",
    words=["most government funding", "remaining share"],
    stances={"largely_agree"})
replace_matching(
    2026, "de56",
    "Science deserves the largest share of teaching funds because national development requires practical expertise that cannot be built through inexpensive classroom instruction alone.",
    en="Science should receive most government teaching funds because national development requires practical expertise that cannot be built through inexpensive classroom instruction alone.",
    vi="Khoa học nên nhận phần lớn kinh phí giảng dạy của chính phủ vì phát triển quốc gia cần chuyên môn thực hành, vốn không thể hình thành chỉ qua việc dạy lý thuyết ít tốn kém trên lớp.",
    idea="Hoàn toàn đồng ý: khoa học nhận phần lớn kinh phí",
    words=["most government teaching funds", "practical expertise"],
    stances={"completely_agree"})
phrase_replace(
    2026, "de56",
    en_pairs=[
        ("I largely disagree that most government funding should be invested in teaching science subjects, because balanced support",
         "I largely disagree that most government funding should be invested in teaching science subjects rather than other subjects to promote national development, because balanced support"),
        ("I largely disagree with prioritising science above all other subjects",
         "I largely disagree that science should receive most government funding rather than other subjects"),
        ("I completely disagree that science should receive most education funding as a general rule; languages, humanities and the arts also build economic, cultural and civic capacities, so allocations should follow assessed needs across the curriculum.",
         "I completely disagree that most government funding should be invested in teaching science subjects rather than other subjects to promote national development; languages, humanities and the arts also build the economic, cultural and civic capacities national development requires."),
        ("I completely disagree with a general funding preference for science because decisions should consider specific needs and the economic, cultural and civic value created across disciplines.",
         "I completely disagree that science should receive most government funding, because other subjects create economic, cultural and civic value that national development also needs."),
        ("Non-STEM subjects also create economic, cultural and civic value and should not automatically receive a smaller funding allocation.",
         "Non-STEM subjects also create economic, cultural and civic value, so confining them to the smaller share of funding would weaken national development itself."),
    ],
    vi_pairs=[
        ("tôi phần lớn không đồng ý rằng phần lớn kinh phí nhà nước nên dành cho dạy các môn khoa học, vì cân bằng nguồn lực",
         "tôi phần lớn không đồng ý rằng phần lớn kinh phí nhà nước nên đầu tư vào dạy các môn khoa học thay vì các môn khác để thúc đẩy phát triển quốc gia, vì cân bằng nguồn lực"),
        ("tôi phần lớn không đồng ý ưu tiên khoa học trên mọi môn khác",
         "tôi phần lớn không đồng ý rằng khoa học nên nhận phần lớn kinh phí của chính phủ thay vì các môn khác"),
        ("Tôi hoàn toàn không đồng ý với nguyên tắc chung rằng khoa học nên nhận phần lớn ngân sách giáo dục; ngôn ngữ, nhân văn và nghệ thuật cũng xây dựng năng lực kinh tế, văn hóa và công dân, nên phân bổ phải dựa trên nhu cầu được đánh giá trong toàn chương trình.",
         "Tôi hoàn toàn không đồng ý rằng phần lớn kinh phí của chính phủ nên đầu tư vào dạy các môn khoa học thay vì các môn khác để thúc đẩy phát triển quốc gia; ngôn ngữ, nhân văn và nghệ thuật cũng xây dựng năng lực kinh tế, văn hóa và công dân mà phát triển quốc gia cần."),
        ("Tôi hoàn toàn không đồng ý với quy tắc mặc định dành ưu tiên kinh phí cho khoa học, vì cần cân nhắc nhu cầu cụ thể và những giá trị kinh tế, văn hóa, công dân mà nhiều lĩnh vực cùng tạo ra.",
         "Tôi hoàn toàn không đồng ý rằng khoa học nên nhận phần lớn kinh phí của chính phủ, vì các môn khác tạo giá trị kinh tế, văn hóa và công dân mà phát triển quốc gia cũng cần."),
        ("Các môn ngoài STEM cũng tạo giá trị kinh tế, văn hóa và công dân nên không nên mặc định nhận phần ngân sách thấp hơn.",
         "Các môn ngoài STEM cũng tạo giá trị kinh tế, văn hóa và công dân, nên giam chúng trong phần ngân sách nhỏ hơn sẽ làm yếu chính phát triển quốc gia."),
    ])
set_position(
    2026, "de56", "completely_disagree",
    pos="Tôi hoàn toàn không đồng ý rằng phần lớn kinh phí của chính phủ nên đầu tư vào dạy các môn khoa học thay vì các môn khác để thúc đẩy phát triển quốc gia; ngôn ngữ, nhân văn và nghệ thuật cũng xây dựng năng lực kinh tế, văn hóa và công dân mà phát triển quốc gia cần.")

# de61 ensure: largely_agree softened ensure to help ensure, added
# provided-accessible/adapted and short-course conditions, and denied
# the guarantee; largely_disagree added every parent / good parenting.
replace_matching(
    2026, "de61",
    "Although families need different forms of support, I largely agree that parents should take parenting courses every year to help ensure a happy family life for children, because children's needs change rapidly and timely guidance can help parents deal with difficulties before they grow, provided the course is accessible and adapted to each developmental stage.",
    en="Although families need different forms of support, I largely agree that parents should take parenting courses every year to ensure a happy family life for children, because children's needs change rapidly and timely guidance can help parents deal with difficulties before they grow.",
    vi="Mặc dù các gia đình cần những hình thức hỗ trợ khác nhau, tôi phần lớn đồng ý rằng cha mẹ nên tham gia khóa học làm cha mẹ mỗi năm để bảo đảm đời sống gia đình hạnh phúc cho trẻ, vì nhu cầu của trẻ thay đổi nhanh chóng và hướng dẫn kịp thời có thể giúp cha mẹ xử lý khó khăn trước khi chúng trở nên nghiêm trọng.",
    idea="Phần lớn đồng ý: khóa học mỗi năm để bảo đảm đời sống hạnh phúc",
    words=["I largely agree", "every year",
           "ensure a happy family life for children"],
    stances={"largely_agree"})
replace_matching(
    2026, "de61",
    "I largely agree that parents should take parenting courses every year to help ensure a happy family life for children, provided the content changes with children’s needs and attendance is made practical. Such sessions can help families anticipate difficulties, though a standard class cannot guarantee a happy home or replace individual support.",
    en="I largely agree that parents should take parenting courses every year to ensure a happy family life for children. Such sessions help families anticipate difficulties as children's needs change, even though families also need other forms of support.",
    vi="Tôi phần lớn đồng ý cha mẹ nên tham gia khóa học làm cha mẹ mỗi năm để bảo đảm đời sống gia đình hạnh phúc cho trẻ. Các buổi đó giúp gia đình đón trước khó khăn khi nhu cầu của trẻ thay đổi, dù gia đình cũng cần những hình thức hỗ trợ khác.",
    idea="Kết phần lớn đồng ý: mỗi năm, bảo đảm đời sống hạnh phúc",
    words=["every year", "ensure a happy family life for children"],
    stances={"largely_agree"})
phrase_replace(
    2026, "de61",
    en_pairs=[
        ("I favour a short annual course because",
         "I largely agree that parents should take a parenting course every year because"),
        ("I largely disagree with expecting every parent to take a course each year, because family needs vary widely and attendance alone cannot guarantee good parenting.",
         "I largely disagree that parents should take parenting courses every year to ensure a happy family life for children, because family needs vary widely and attendance alone cannot ensure that outcome."),
        ("I largely disagree with expecting every parent to attend a course each year.",
         "I largely disagree that parents should take parenting courses every year to ensure a happy family life for children."),
        ("Expecting every parent to take a course each year is excessive because family needs vary and attendance does not guarantee good parenting.",
         "Requiring parents to take a course each year to ensure a happy family life is excessive because family needs vary and attendance does not ensure that outcome."),
    ],
    vi_pairs=[
        ("Tôi ủng hộ một khóa học ngắn hằng năm vì",
         "Tôi phần lớn đồng ý rằng cha mẹ nên tham gia khóa học làm cha mẹ mỗi năm vì"),
        ("tôi phần lớn không đồng ý kỳ vọng mọi cha mẹ học một khóa mỗi năm, vì nhu cầu gia đình khác nhau rất nhiều và chỉ đi học thôi không thể bảo đảm nuôi dạy con tốt.",
         "tôi phần lớn không đồng ý rằng cha mẹ nên tham gia khóa học làm cha mẹ mỗi năm để bảo đảm đời sống gia đình hạnh phúc cho trẻ, vì nhu cầu gia đình khác nhau rất nhiều và chỉ đi học thôi không thể bảo đảm kết quả đó."),
        ("Tôi phần lớn không đồng ý kỳ vọng mọi cha mẹ học hằng năm.",
         "Tôi phần lớn không đồng ý rằng cha mẹ nên tham gia khóa học làm cha mẹ mỗi năm để bảo đảm đời sống gia đình hạnh phúc cho trẻ."),
        ("Kỳ vọng mọi cha mẹ học mỗi năm là quá mức vì nhu cầu gia đình khác nhau và việc tham dự không bảo đảm nuôi dạy con tốt.",
         "Yêu cầu cha mẹ học mỗi năm để bảo đảm đời sống gia đình hạnh phúc là quá mức vì nhu cầu gia đình khác nhau và việc tham dự không bảo đảm kết quả đó."),
    ])
set_position(
    2026, "de61", "largely_agree",
    pos="Tôi phần lớn đồng ý rằng cha mẹ nên tham gia khóa học làm cha mẹ mỗi năm để bảo đảm đời sống gia đình hạnh phúc cho trẻ vì nhu cầu trẻ đổi nhanh và hướng dẫn kịp thời giúp xử lý khó khăn trước khi nghiêm trọng.")
set_position(
    2026, "de61", "largely_disagree",
    pos="Tôi phần lớn không đồng ý rằng cha mẹ nên tham gia khóa học làm cha mẹ mỗi năm để bảo đảm đời sống gia đình hạnh phúc cho trẻ: nhu cầu gia đình khác nhau và tham dự không bảo đảm kết quả đó; hỗ trợ đúng lúc/đúng nhu cầu hơn lịch cố định.")

# de95 reasons: tab1.1 dropped both reasons (no useful purpose, can
# be damaging); largely_agree conceded useful functions/media funding
# without replacing them; largely_disagree conditioned on truthful ads.
tab1(2026, "de95", 1,
     en="The question is whether society would benefit from a complete ban on advertising because it serves no useful purpose and can be damaging.",
     vi="Vấn đề là liệu xã hội có hưởng lợi từ lệnh cấm quảng cáo toàn diện hay không, vì quảng cáo không phục vụ mục đích hữu ích nào và có thể gây hại.",
     note="Complete ban giữ mức all forms và giữ cả hai lý do: no useful purpose, can be damaging, cùng mệnh đề society would benefit.")
replace_matching(
    2026, "de95",
    "Although advertising can inform consumers and fund media services, I largely agree that society would benefit from a ban on all forms of advertising, because its useful information can be provided without commercial persuasion while its manipulation and pressure cause lasting damage.",
    en="Although advertising can inform consumers and fund media services, I largely agree that society would benefit from a ban on all forms of advertising, because advertising serves no useful purpose that requires commercial persuasion and it can be damaging through manipulation and pressure.",
    vi="Dù quảng cáo có thể thông tin cho người tiêu dùng và tài trợ dịch vụ truyền thông, tôi phần lớn đồng ý rằng xã hội sẽ hưởng lợi từ lệnh cấm mọi hình thức quảng cáo, vì quảng cáo không phục vụ mục đích hữu ích nào cần đến thuyết phục thương mại và nó có thể gây hại qua thao túng và áp lực.",
    idea="Phần lớn đồng ý: không mục đích hữu ích cần thuyết phục, có thể gây hại",
    words=["society would benefit", "serves no useful purpose",
           "can be damaging"],
    stances={"largely_agree"})
replace_matching(
    2026, "de95",
    "That information is genuinely useful, but a public directory or review platform could provide it without persuading anyone to buy.",
    en="That information is genuinely useful, but a public directory or review platform could provide it, and media could be funded by subscriptions or public support, without persuading anyone to buy.",
    vi="Thông tin đó thực sự hữu ích, nhưng danh bạ công cộng hay nền tảng đánh giá có thể cung cấp nó, và truyền thông có thể được tài trợ bằng đăng ký trả phí hoặc hỗ trợ công, mà không thuyết phục ai mua.",
    idea="Thông tin và tài trợ truyền thông thay được không cần quảng cáo",
    words=["public directory", "subscriptions or public support"],
    stances={"largely_agree"})
replace_matching(
    2026, "de95",
    "I largely support banning advertising in every form: consumers can still obtain factual information from non-commercial sources, while society would be spared manipulation, pressure on children and wasteful consumption.",
    en="I largely agree that society would benefit from a ban on all forms of advertising: factual information and media funding can come from non-commercial sources, while society would be spared the damage of manipulation, pressure on children and wasteful consumption.",
    vi="Tôi phần lớn đồng ý rằng xã hội sẽ hưởng lợi từ lệnh cấm mọi hình thức quảng cáo: thông tin thực tế và tài trợ truyền thông có thể đến từ nguồn phi thương mại, trong khi xã hội tránh được thiệt hại từ thao túng, áp lực lên trẻ em và tiêu dùng lãng phí.",
    idea="Kết phần lớn đồng ý: xã hội hưởng lợi, hai lý do giữ nguyên",
    words=["society would benefit", "ban on all forms of advertising"],
    stances={"largely_agree"})
phrase_replace(
    2026, "de95",
    en_pairs=[
        ("I largely disagree with banning it in every form because truthful advertisements help people discover services",
         "I largely disagree that society would benefit from a ban on all forms of advertising, because advertising does serve a useful purpose by helping people discover services"),
        ("I largely disagree with a complete ban because truthful advertisements can help people discover services",
         "I largely disagree that society would benefit from a complete ban, because advertising serves a useful purpose by helping people discover services"),
    ],
    vi_pairs=[
        ("tôi phần lớn không đồng ý với việc cấm mọi hình thức vì quảng cáo trung thực giúp người dân tìm ra dịch vụ",
         "tôi phần lớn không đồng ý rằng xã hội sẽ hưởng lợi từ lệnh cấm mọi hình thức quảng cáo, vì quảng cáo thực sự phục vụ mục đích hữu ích bằng cách giúp người dân tìm ra dịch vụ"),
        ("Tôi phần lớn không đồng ý với lệnh cấm toàn diện vì quảng cáo trung thực có thể giúp người dân tìm được dịch vụ",
         "Tôi phần lớn không đồng ý rằng xã hội sẽ hưởng lợi từ lệnh cấm toàn diện, vì quảng cáo phục vụ mục đích hữu ích bằng cách giúp người dân tìm được dịch vụ"),
    ])
set_position(
    2026, "de95", "largely_agree",
    pos="Tôi phần lớn đồng ý rằng xã hội sẽ hưởng lợi từ lệnh cấm mọi hình thức quảng cáo: quảng cáo không phục vụ mục đích hữu ích nào cần thuyết phục thương mại (thông tin và tài trợ truyền thông thay được bằng nguồn phi thương mại) và có thể gây hại qua thao túng, áp lực lên trẻ em và tiêu dùng lãng phí.")
set_position(
    2026, "de95", "largely_disagree",
    pos="Dù quảng cáo có thể gây hại, tôi phần lớn không đồng ý rằng xã hội sẽ hưởng lợi từ lệnh cấm mọi hình thức, vì quảng cáo phục vụ mục đích hữu ích giúp người dân tìm ra dịch vụ và duy trì khả năng tiếp cận thông tin địa phương; giới hạn chọn lọc xử lý phần gây hại.")

# =====================================================================
# 2026 MINORS: attribution de140/133/137, de2, de70, de28, de57,
# de58, de155
# =====================================================================
# Attribution vi said "quan diem nay" while en named the view.
phrase_replace(
    2026, "de140",
    vi_pairs=[
        ("Những người ủng hộ quan điểm này cho rằng giáo dục nên chuẩn bị con người đóng góp cho xã hội",
         "Người ủng hộ quan điểm hữu ích cho xã hội cho rằng giáo dục nên chuẩn bị con người đóng góp cho xã hội"),
        ("Những người ủng hộ quan điểm này cho rằng giáo dục cũng nên giúp cá nhân theo đuổi tham vọng riêng",
         "Người ủng hộ quan điểm tham vọng cá nhân cho rằng giáo dục nên giúp cá nhân theo đuổi tham vọng riêng"),
    ],
    en_pairs=[
        ("education should also help individuals pursue personal ambitions because learners differ",
         "education should help individuals achieve personal ambitions because learners differ"),
    ])
phrase_replace(
    2026, "de133",
    vi_pairs=[
        ("Những người ủng hộ quan điểm này cho rằng sản xuất trong nước quan trọng",
         "Người ủng hộ sản xuất trong nước cho rằng sản xuất trong nước quan trọng"),
    ],
    en_pairs=[
        ("I give priority to imported programmes because they can reveal",
         "I give priority to importing and showing foreign films and TV programmes because they can reveal"),
        ("I give greater weight to showing foreign programmes because they can broaden",
         "I give greater weight to importing and showing foreign films and TV programmes because they can broaden"),
    ])
phrase_replace(
    2026, "de137",
    vi_pairs=[
        ("Những người ủng hộ quan điểm này cho rằng cùng các cửa hàng và sản phẩm giống hệt nhau có thể có lợi",
         "Người ủng hộ quan điểm tích cực cho rằng cùng các cửa hàng và sản phẩm giống hệt nhau có thể có lợi"),
        ("Những người ủng hộ quan điểm này cho rằng sự đồng nhất toàn cầu có thể làm suy yếu",
         "Người ủng hộ quan điểm tiêu cực cho rằng sự đồng nhất toàn cầu có thể làm suy yếu"),
        ("Các cửa hàng và sản phẩm tương tự có thể có lợi cho người tiêu dùng",
         "Cùng các cửa hàng và sản phẩm giống hệt nhau có thể có lợi cho người tiêu dùng"),
    ])

# de2: short-course condition, can-be-as-valuable softening, missing
# largely in conclusion; largely_disagree misread the comparison as
# compulsory status and added an especially-where condition.
phrase_replace(
    2026, "de2",
    en_pairs=[
        ("I largely agree that art can be as valuable as other subjects for students’ development and should be a short compulsory part of high-school education, although schools need flexibility in timetabling it.",
         "I largely agree that art classes such as painting and drawing are as important to a child's development as other subjects and should therefore be compulsory in high schools, although schools need flexibility in timetabling them."),
        ("On balance, I support a short compulsory art course in high school.",
         "On balance, I largely agree that art classes should be compulsory in high schools."),
        ("even a short compulsory art course can restrict students’ subject choices or strain schools with limited teaching resources if timetabling is inflexible.",
         "compulsory art classes can restrict students’ subject choices or strain schools with limited teaching resources."),
        ("I largely disagree that it should have the same compulsory status as other subjects in high school, especially where this limits older students’ choices.",
         "I largely disagree that art classes should therefore be compulsory in high schools, because a fixed requirement limits older students’ choices."),
        ("I largely disagree that it should have the same compulsory status as other subjects, particularly when a fixed requirement can restrict pupils’ choices in their final years.",
         "I largely disagree that art classes should therefore be compulsory in high schools, because a fixed requirement can restrict pupils’ choices in their final years."),
    ],
    vi_pairs=[
        ("Tôi phần lớn đồng ý rằng nghệ thuật có thể có giá trị đối với sự phát triển của học sinh không kém các môn khác và nên là một khóa ngắn bắt buộc ở trường trung học, dù nhà trường cần linh hoạt khi xếp thời khóa biểu.",
         "Tôi phần lớn đồng ý rằng các lớp mỹ thuật như hội họa và vẽ quan trọng đối với sự phát triển của trẻ ngang các môn học khác và do đó nên bắt buộc ở trường trung học, dù nhà trường cần linh hoạt khi xếp thời khóa biểu."),
        ("Xét chung, tôi ủng hộ một khóa mỹ thuật ngắn bắt buộc ở trung học phổ thông.",
         "Xét chung, tôi phần lớn đồng ý rằng các lớp mỹ thuật nên bắt buộc ở trường trung học."),
        ("ngay cả một khóa mỹ thuật ngắn bắt buộc cũng có thể hạn chế lựa chọn môn học của học sinh hoặc gây áp lực lên những trường thiếu nguồn lực giảng dạy nếu thời khóa biểu thiếu linh hoạt.",
         "các lớp mỹ thuật bắt buộc có thể hạn chế lựa chọn môn học của học sinh hoặc gây áp lực lên những trường thiếu nguồn lực giảng dạy."),
        ("tôi phần lớn không đồng ý rằng môn này phải có vị thế bắt buộc như các môn học khác ở trung học, nhất là khi điều đó hạn chế lựa chọn của học sinh lớn hơn.",
         "tôi phần lớn không đồng ý rằng các lớp mỹ thuật do đó nên bắt buộc ở trường trung học, vì yêu cầu cố định hạn chế lựa chọn của học sinh lớn hơn."),
        ("tôi phần lớn không đồng ý rằng môn này nên có cùng vị thế bắt buộc như các môn học khác, đặc biệt khi yêu cầu cố định có thể hạn chế lựa chọn của học sinh vào những năm cuối cấp.",
         "tôi phần lớn không đồng ý rằng các lớp mỹ thuật do đó nên bắt buộc ở trường trung học, vì yêu cầu cố định có thể hạn chế lựa chọn của học sinh vào những năm cuối cấp."),
    ])
set_position(
    2026, "de2", "largely_agree",
    pos="Tôi phần lớn đồng ý rằng các lớp mỹ thuật như hội họa và vẽ quan trọng đối với sự phát triển của trẻ ngang các môn học khác và do đó nên bắt buộc ở trường trung học, dù nhà trường cần linh hoạt khi xếp thời khóa biểu.")
set_position(
    2026, "de2", "largely_disagree",
    pos="Dù nghệ thuật giúp phát triển kỹ năng thị giác và sáng tạo, tôi phần lớn không đồng ý rằng các lớp mỹ thuật do đó nên bắt buộc ở trường trung học, vì yêu cầu cố định hạn chế lựa chọn của học sinh lớn hơn.")

# de70 entitled: basic right/entitlement condition; tab1 allowed
# weaker than entitled; body2 dropped all/time off at birth.
tab1(2026, "de70", 1,
     en="It is argued that all fathers should be entitled to time off work when their children are born.",
     vi="Có ý kiến cho rằng mọi người cha nên có quyền nghỉ làm khi con mình chào đời.",
     note="Entitled là quyền, không phải được phép tùy doanh nghiệp; giữ all và when their children are born.")
phrase_replace(
    2026, "de70",
    en_pairs=[
        ("all fathers should have a basic right to take time off",
         "all fathers should be entitled to time off work"),
        ("all fathers should have a basic entitlement to time off",
         "all fathers should be entitled to time off work"),
        ("Fathers should be entitled to parental leave because",
         "All fathers should be entitled to time off work when their children are born because"),
    ],
    vi_pairs=[
        ("mọi người cha nên có quyền nghỉ làm cơ bản khi con chào đời",
         "mọi người cha nên có quyền nghỉ làm khi con chào đời"),
        ("mọi người cha nên có quyền nghỉ cơ bản khi con chào đời",
         "mọi người cha nên có quyền nghỉ làm khi con chào đời"),
        ("Người cha nên có quyền nghỉ chăm con vì",
         "Mọi người cha nên có quyền nghỉ làm khi con chào đời vì"),
    ])

# de28: qualifications/career success/rather-than dropped in stance
# sentences; conclusion vi lost largely.
phrase_replace(
    2026, "de28",
    en_pairs=[
        ("I largely disagree because traditional academic subjects build",
         "I largely disagree that schools should focus more on qualifications and employment skills for career success rather than traditional academic subjects, because traditional academic subjects build"),
        ("I largely disagree with giving career preparation priority over traditional subjects.",
         "I largely disagree that schools should focus more on qualifications and employment skills for career success rather than traditional academic subjects."),
        ("I largely agree that schools should give greater priority to employment preparation so that students can apply their knowledge and enter realistic training or work pathways.",
         "I largely agree that schools should focus more on qualifications and employment skills for career success rather than traditional academic subjects, so that students can apply their knowledge and enter realistic training or work pathways."),
        ("I largely agree that schools should give more weight to employment preparation.",
         "I largely agree that schools should focus more on qualifications and employment skills for career success rather than traditional academic subjects."),
        ("Schools should give greater priority to practical career preparation than to traditional academic subjects because",
         "Schools should focus more on qualifications and employment skills for career success rather than traditional academic subjects because"),
    ],
    vi_pairs=[
        ("tôi phần lớn không đồng ý vì các môn học thuật truyền thống xây dựng",
         "tôi phần lớn không đồng ý rằng trường học nên tập trung hơn vào chứng chỉ nghề và kỹ năng việc làm cho thành công nghề nghiệp thay vì các môn học thuật truyền thống, vì các môn học thuật truyền thống xây dựng"),
        ("Tôi phần lớn không đồng ý ưu tiên chuẩn bị nghề hơn môn học truyền thống.",
         "Tôi phần lớn không đồng ý rằng trường học nên tập trung hơn vào chứng chỉ nghề và kỹ năng việc làm cho thành công nghề nghiệp thay vì các môn học thuật truyền thống."),
        ("tôi phần lớn đồng ý rằng trường học nên ưu tiên hơn việc chuẩn bị cho nghề nghiệp để học sinh có thể áp dụng kiến thức và bước vào lộ trình đào tạo hoặc việc làm thực tế.",
         "tôi phần lớn đồng ý rằng trường học nên tập trung hơn vào chứng chỉ nghề và kỹ năng việc làm cho thành công nghề nghiệp thay vì các môn học thuật truyền thống, để học sinh có thể áp dụng kiến thức và bước vào lộ trình đào tạo hoặc việc làm thực tế."),
        ("Tôi nghiêng về việc trường nên coi trọng hơn khâu chuẩn bị đi làm.",
         "Tôi phần lớn đồng ý rằng trường học nên tập trung hơn vào chứng chỉ nghề và kỹ năng việc làm cho thành công nghề nghiệp thay vì các môn học thuật truyền thống."),
        ("Trường học nên ưu tiên chuẩn bị nghề nghiệp thực tế hơn các môn học thuật truyền thống vì",
         "Trường học nên tập trung hơn vào chứng chỉ nghề và kỹ năng việc làm cho thành công nghề nghiệp thay vì các môn học thuật truyền thống vì"),
    ])
set_position(
    2026, "de28", "largely_agree",
    pos="Dù nền tảng học thuật vẫn thiết yếu, tôi phần lớn đồng ý rằng trường học nên tập trung hơn vào chứng chỉ nghề và kỹ năng việc làm cho thành công nghề nghiệp thay vì các môn học thuật truyền thống.")
set_position(
    2026, "de28", "largely_disagree",
    pos="Dù trường học nên trang bị thực tiễn cho nghề nghiệp, tôi phần lớn không đồng ý rằng trường học nên tập trung hơn vào chứng chỉ nghề và kỹ năng việc làm cho thành công nghề nghiệp thay vì các môn học thuật truyền thống, vì các môn học thuật truyền thống xây dựng kiến thức và năng lực suy luận có thể chuyển đổi.")

# de57: mainly/when-clearly-poor condition and outweigh verdict.
phrase_replace(
    2026, "de57",
    en_pairs=[
        ("this is mainly a negative development when young people admire them despite clearly poor behaviour.",
         "this is a negative development because young people admire media and sports stars even when they do not set a good example."),
        ("I regard the trend as mainly negative because fame makes poor behaviour seem acceptable to some young fans and makes provocation look like a route to recognition. The value of learning from a star's talent or persistence does not outweigh those effects.",
         "I regard the trend as a negative development because fame makes poor behaviour seem acceptable to some young fans and makes provocation look like a route to recognition, even though a star's talent or persistence can still inspire ambition."),
    ],
    vi_pairs=[
        ("đây chủ yếu là một xu hướng tiêu cực khi người trẻ vẫn ngưỡng mộ họ dù họ có hành vi rõ ràng không tốt.",
         "đây là một diễn biến tiêu cực vì người trẻ ngưỡng mộ ngôi sao truyền thông và thể thao ngay cả khi họ không làm gương tốt."),
        ("Tôi xem đây chủ yếu là xu hướng tiêu cực vì danh tiếng có thể khiến một số người hâm mộ trẻ thấy hành vi xấu là chấp nhận được và coi việc gây sốc là một cách để được chú ý. Lợi ích của việc học hỏi tài năng hay sự kiên trì của người nổi tiếng chưa đủ để bù cho những tác động đó.",
         "Tôi xem đây là diễn biến tiêu cực vì danh tiếng có thể khiến một số người hâm mộ trẻ thấy hành vi xấu là chấp nhận được và coi việc gây sốc là một cách để được chú ý, dù tài năng hay sự kiên trì của ngôi sao vẫn có thể truyền cảm hứng về hoài bão."),
    ])
set_position(
    2026, "de57", "default",
    pos="Mặc dù những người nổi tiếng có tài năng có thể truyền cảm hứng về hoài bão, đây là một diễn biến tiêu cực vì người trẻ ngưỡng mộ ngôi sao truyền thông và thể thao ngay cả khi họ không làm gương tốt.")

# de58: view_a was integrated (ebooks for most use, print still
# important); supporters of electronic books never presented the
# no-longer-needed/stored-electronically view.
replace_matching(
    2026, "de58",
    "Supporters of electronic books argue that electronic books offer greater convenience, accessibility and lower distribution costs.",
    en="Supporters of electronic storage argue that printed books are no longer needed in the digital era because writing can be stored electronically and accessed with greater convenience and lower distribution costs.",
    vi="Người ủng hộ lưu trữ điện tử cho rằng sách in không còn cần thiết trong kỷ nguyên số vì văn bản có thể lưu điện tử và truy cập thuận tiện hơn với chi phí phân phối thấp hơn.",
    idea="Quan điểm A: sách in không còn cần, văn bản lưu điện tử",
    words=["printed books are no longer needed", "stored electronically"])
replace_matching(
    2026, "de58",
    "Although printed books offer a distinctive reading experience, I favour electronic books for most everyday use because they combine portability, rapid access and lower distribution costs.",
    en="Although printed books offer a distinctive reading experience, I believe printed books are no longer needed in the digital era because writing can be stored electronically and accessed anywhere.",
    vi="Dù sách in đem lại trải nghiệm đọc riêng, tôi tin sách in không còn cần thiết trong kỷ nguyên số vì văn bản có thể lưu điện tử và truy cập ở bất cứ đâu.",
    idea="Quan điểm A mạnh hơn: sách in không còn cần thiết",
    words=["printed books are no longer needed", "stored electronically"],
    stances={"view_a_stronger"})
replace_matching(
    2026, "de58",
    "I believe that electronic books offer greater convenience, accessibility and lower distribution costs.",
    en="I believe printed books are no longer needed because electronic storage gives greater convenience, accessibility and lower distribution costs.",
    vi="Tôi tin sách in không còn cần thiết vì lưu trữ điện tử đem lại sự tiện lợi, khả năng tiếp cận và chi phí phân phối thấp hơn.",
    idea="Sách in không còn cần: lưu trữ điện tử tiện, rẻ hơn",
    words=["printed books are no longer needed", "electronic storage"],
    stances={"view_a_stronger"})
replace_matching(
    2026, "de58",
    "On balance, electronic formats are more practical in the digital era because they offer greater accessibility, portability and lower distribution costs. However, printed books still serve important educational and cultural functions.",
    en="On balance, printed books are no longer needed in the digital era because writing stored electronically offers greater accessibility, portability and lower distribution costs.",
    vi="Xét tổng thể, sách in không còn cần thiết trong kỷ nguyên số vì văn bản lưu điện tử đem lại khả năng tiếp cận, tính di động và chi phí phân phối thấp hơn.",
    idea="Kết quan điểm A: sách in không còn cần thiết",
    words=["printed books are no longer needed", "stored electronically"],
    stances={"view_a_stronger"})
set_position(
    2026, "de58", "view_a_stronger",
    pos="Dù sách in đem lại trải nghiệm đọc riêng, tôi tin sách in không còn cần thiết trong kỷ nguyên số vì văn bản có thể lưu điện tử và truy cập thuận tiện với chi phí phân phối thấp hơn.")

# de155: well-chosen / clear-purpose / affordable-upkeep conditions;
# body2 lead dropped large + governments should spend.
phrase_replace(
    2026, "de155",
    en_pairs=[
        ("because a well-chosen artwork can give a shared space",
         "because large pieces of public art can give a shared space"),
        ("Commissions still need a clear purpose, affordable upkeep and protection for essential services.",
         "That shared benefit is why government spending on them is justified alongside essential services."),
        ("Public art can be a legitimate use of government funds because shared spaces benefit from cultural identity and visual interest as well as purely functional infrastructure.",
         "Governments should spend money on large pieces of public art such as sculptures because shared spaces benefit from cultural identity and visual interest as well as purely functional infrastructure."),
        ("Admittedly, public art can be a legitimate use of government funds because shared spaces benefit from cultural identity and visual interest as well as purely functional infrastructure.",
         "Admittedly, governments spending money on large pieces of public art such as sculptures can benefit shared spaces through cultural identity and visual interest as well as purely functional infrastructure."),
    ],
    vi_pairs=[
        ("vì một tác phẩm được chọn kỹ có thể mang lại cho không gian chung",
         "vì các tác phẩm nghệ thuật công cộng lớn có thể mang lại cho không gian chung"),
        ("Dự án đặt làm vẫn cần mục đích rõ, bảo trì vừa ngân sách và bảo vệ dịch vụ thiết yếu.",
         "Lợi ích chung đó là lý do chi ngân sách chính phủ cho chúng là chính đáng bên cạnh dịch vụ thiết yếu."),
        ("Nghệ thuật công cộng có thể là cách dùng ngân sách hợp lý vì không gian chung hưởng lợi từ bản sắc văn hóa và giá trị thị giác bên cạnh hạ tầng thuần chức năng.",
         "Chính phủ nên chi tiền cho các tác phẩm nghệ thuật công cộng lớn như tượng điêu khắc vì không gian chung hưởng lợi từ bản sắc văn hóa và giá trị thị giác bên cạnh hạ tầng thuần chức năng."),
        ("Phải thừa nhận rằng nghệ thuật công cộng có thể là cách dùng ngân sách hợp lý vì không gian chung hưởng lợi từ bản sắc văn hóa và giá trị thị giác bên cạnh hạ tầng thuần chức năng.",
         "Phải thừa nhận rằng chính phủ chi tiền cho các tác phẩm nghệ thuật công cộng lớn như tượng điêu khắc có thể đem lại lợi ích cho không gian chung qua bản sắc văn hóa và giá trị thị giác bên cạnh hạ tầng thuần chức năng."),
    ])
set_position(
    2026, "de155", "largely_agree",
    pos="Mặc dù tác phẩm nghệ thuật lớn không nên được ưu tiên hơn dịch vụ công thiết yếu, tôi phần lớn đồng ý rằng chính phủ nên chi tiền cho các tác phẩm nghệ thuật công cộng lớn như tượng điêu khắc, vì chúng mang lại cho không gian chung một điểm hẹn dễ nhận biết và cảm giác về bản sắc địa phương.")

# =====================================================================
# TAB2
# =====================================================================
# de18 just as effectively substitution: equally effectively cannot
# be substituted into the just as ... as frame.
V(2025, "de18", 3,
  near_synonym_conditions="Không thay trực tiếp trong khung just as effectively ... as ...: equally effectively cần đổi cấu trúc (study equally effectively at home and at school). Effectively (đạt kết quả) khác efficiently (tiết kiệm nguồn lực/thời gian).")
# de12 increase/raise warning condition + corpus scan: raise is
# transitive (raise sales, never sales raise; sales rise/increase),
# increase is transitive or intransitive, noun stress differs.
# Same warning on every boost/increase sales entry and topic pair;
# clear raise-collocation errors in examples corpus-wide fixed.
for _y, _de in ((2025, "de12"), (2026, "de148")):
    V(_y, _de, 1,
      near_synonym_conditions="Boost sales nhấn đẩy tăng mạnh; increase sales trung tính. Cảnh báo: raise/increase đều cần tân ngữ khi nói làm tăng (raise sales), không nói sales raise — doanh số tự tăng là sales rise/increase. Động từ increase /ɪnˈkriːs/, danh từ /ˈɪŋkriːs/.")
    V(_y, _de, 2,
      near_synonym_conditions="Raise sales thay được vì raise là ngoại động từ cần tân ngữ (raise sales); không nói sales raise, doanh số tự tăng là sales rise/increase. Increase dùng cả ngoại/nội động từ, trung tính; trọng âm động từ âm tiết hai /ɪnˈkriːs/, danh từ /ˈɪŋkriːs/.")
    _pair = PROMPTS[(_y, _de)].get("topic_pair_correction")
    if _pair and _pair.get("term") == "boost sales":
        _want = ("Boost sales nhấn đẩy tăng mạnh; increase sales trung tính. "
                 "Cảnh báo: raise/increase đều cần tân ngữ khi nói làm tăng "
                 "(raise sales), không nói sales raise — doanh số tự tăng "
                 "là sales rise/increase. Động từ increase /ɪnˈkriːs/, "
                 "danh từ /ˈɪŋkriːs/.")
        if _pair.get("near_synonym_conditions") != _want:
            _pair["near_synonym_conditions"] = _want
            bump("pair_increase_raise_warning")
for _y, _de, _i, _en, _vi in (
        (2025, "de5", 10, "Convenience can improve quality of life.",
         "Sự tiện lợi có thể cải thiện chất lượng cuộc sống."),
        (2025, "de68", 5, "Exclusion after release increases reoffending.",
         "Loại trừ sau khi ra tù làm tăng tái phạm."),
        (2025, "de53", 1,
         "Economic growth can increase tax receipts for public services.",
         "Tăng trưởng kinh tế có thể làm tăng nguồn thu thuế cho dịch vụ công."),
        (2025, "de77", 12,
         "Urban population growth increases housing demand.",
         "Tăng dân số đô thị làm tăng nhu cầu nhà ở."),
        (2025, "de86", 7, "Free tuition increases public expenditure every year.",
         "Miễn học phí làm tăng chi tiêu công mỗi năm."),
        (2025, "de95", 9, "An inherited condition can increase the risk of illness.",
         "Bệnh di truyền có thể làm tăng nguy cơ mắc bệnh."),
        (2025, "de97", 8, "Longer schooling can raise attainment levels.",
         "Học lâu hơn có thể nâng mức thành tích học tập."),
        (2026, "de51", 7,
         "Longer schooling can raise attainment levels when teaching quality is high.",
         "Học lâu hơn có thể nâng mức thành tích khi chất lượng giảng dạy cao."),
        (2025, "de103", 9, "Work can help young people mature.",
         "Công việc có thể giúp người trẻ trưởng thành hơn."),
        (2026, "de18", 10,
         "Constructive expectations from coaches can increase effort without humiliating players.",
         "Kỳ vọng mang tính xây dựng từ huấn luyện viên có thể tăng nỗ lực mà không làm cầu thủ xấu hổ."),
        (2026, "de21", 2, "A long supply chain can increase transport emissions.",
         "Chuỗi cung ứng dài có thể làm tăng khí thải vận tải."),
        (2026, "de63", 6,
         "Licence suspension increases the cost of risky choices.",
         "Đình chỉ giấy phép làm tăng chi phí của lựa chọn rủi ro."),
):
    V(_y, _de, _i, en=_en, vi=_vi)
# de68 transitional housing example: stabilise release is not a
# collocation; housing helps people settle after release.
V(2025, "de68", 8,
  near_synonym_conditions="Temporary accommodation chỉ ở tạm; transitional housing là nhà ở tạm thời có hỗ trợ để chuyển sang ở ổn định, thường sau khi ra tù hoặc vô gia cư.",
  en="Transitional housing can help former prisoners settle after release.",
  vi="Nhà ở chuyển tiếp có thể giúp cựu tù nhân ổn định chỗ ở sau khi ra tù.")
# de75 classroom instruction gloss: instruction here is teaching,
# not guidance; example must show teaching, not feedback provision.
V(2026, "de75", 5, gloss="giảng dạy trong lớp học",
  near_synonym_conditions="Teacher-led lessons nhấn giáo viên dẫn dắt từng buổi học; classroom instruction là việc giảng dạy trong lớp nói chung. Instruction ở đây là giảng dạy, không phải hướng dẫn/chỉ dẫn.",
  en="Classroom instruction lets a teacher demonstrate a technique and correct errors immediately.",
  vi="Giảng dạy trong lớp giúp giáo viên trình diễn kỹ thuật và sửa lỗi ngay.")
V(2026, "de75", 12, gloss="giảng dạy có cấu trúc",
  near_synonym_conditions="Organised teaching nhấn tổ chức buổi học; structured instruction là giảng dạy theo trình tự nội dung rõ ràng. Instruction ở đây là giảng dạy, không phải hướng dẫn.",
  en="Complex skills justify structured instruction.",
  vi="Kỹ năng phức tạp cần giảng dạy có cấu trúc.")
# de96 irreversible loss example: a loss cannot wait; extinction is
# the irreversible loss.
V(2026, "de96", 12,
  near_synonym_conditions="Permanent loss nhấn mất vĩnh viễn; irreversible loss nhấn không thể khôi phục lại trạng thái trước, như tuyệt chủng. Không dùng irreversible cho mất mát chỉ khó đảo ngược.",
  en="The extinction of a species is an irreversible loss for its ecosystem.",
  vi="Tuyệt chủng của một loài là mất mát không thể đảo ngược đối với hệ sinh thái của nó.")
# Tab2 minors in the same prompts.
V(2025, "de18", 8,
  near_synonym_conditions="Safeguarding rộng hơn child protection: gồm phòng ngừa, nhận diện và ứng xử trước nguy cơ tổn hại trong trường học; child protection là hệ thống bảo vệ trẻ khi đã có nguy cơ/tổn hại.")
V(2025, "de12", 3,
  en="The main purpose of the campaign is to increase sales.",
  vi="Mục đích chính của chiến dịch là tăng doanh số.")
V(2026, "de75", 9,
  en="Safety-critical skills justify expert instruction.",
  vi="Kỹ năng quan trọng về an toàn biện minh cho việc cần giảng dạy của chuyên gia.")
V(2026, "de96", 5,
  vi="Chức năng hệ sinh thái gồm tái tạo đất và thụ phấn.")
V(2026, "de96", 10,
  near_synonym_conditions="Downstream là từ trái nghĩa (hạ nguồn), không thay được cho upstream (thượng nguồn, phía nguồn nước chảy tới).")



# Residual condition/guarantee-denial cleanups (round21 audit).
phrase_replace(2026, "de61", en_pairs=[(
    "Admittedly, a repeated generic course may be unhelpful, and attendance alone cannot guarantee good parenting.",
    "Admittedly, a repeated generic course may be unhelpful if it ignores each family's changing circumstances.")])
phrase_replace(2026, "de155", en_pairs=[(
    "A well-chosen artwork can give a shared space a recognisable meeting point",
    "A large artwork can give a shared space a recognisable meeting point")])

# =====================================================================
# ALT WORDS CUES CORPUS + IDEA + STRUCTURE MINORS
# =====================================================================
# Exact sampled severed forms first (agreement/boundary/mid-phrase
# trailing prep/adj/object), then a corpus scan for the same shapes:
# trailing preposition/function word with its complement following,
# cue starting mid-phrase (that/and/or/but, who/which/whose without
# antecedent), cue ending in an adjective/modifier/determiner or a
# transitive verb whose head/object follows in the sentence, and
# subject-verb agreement that only looks wrong because the true
# subject was severed. Repairs trim to the complete head or extend
# to the head/object in the sentence; stranded prepositions and
# complete relative clauses are kept. Idempotent: a repaired cue no
# longer matches any severed shape.
_CUE_EXACT = {
    "that making international": "making international news",
    "and policy": "regulation and policy",
    "or cinema": "music or cinema",
    "but constant availability can displace":
        "constant availability can displace rest",
    "which cultural sites require":
        "which cultural sites require particular etiquette",
    "which evidence supports each":
        "which evidence supports each point",
    "which working conditions produced":
        "which working conditions produced the problem",
    "which models": "which models the shop accepts",
    "whose peer": "teenager whose peer group",
    "who cannot give": "people who cannot give up several years of earnings",
    "who face long medical": "Residents who face long medical waits",
    "measures addressing dangerous road-user":
        "measures addressing dangerous road-user behaviour",
    "changing personal needs rather": "changing personal needs",
    "links makes international events":
        "Tracing those links makes international events easier",
    "social attitudes developed helps": "how social attitudes developed",
    "consumer culture often dominate": "consumer culture",
    "technologically assisted surveillance allow":
        "technologically assisted surveillance",
    "world’s environmental problems remains":
        "world’s environmental problems",
    "right to use fresh water as they":
        "right to use fresh water as they like",
    "use water as they": "use water as they like",
    "residents cannot reliably obtain":
        "services residents cannot reliably obtain online",
    "school until": "remain at school",
    "who still need": "Those who still need to fly",
    "viewing-time view argue": "viewing-time view",
    "business view argue": "business view",
    "by 2050": "predict that by 2050",
    "whereas educational initiatives generally":
        "whereas educational initiatives generally require time",
    "If workers expect the state":
        "If workers expect the state to replace most of their income",
    "If the coach sees": "If the coach sees only",
    "If the plant": "If the plant can reduce its output",
    "When low-income households":
        "When low-income households can afford secure housing",
    "Although a reply": "Although a reply could produce",
    "Although young people": "Although young people should have room",
    "Although short gaming sessions":
        "Although short gaming sessions can offer recreation",
    "Despite advanced science":
        "Despite advanced science and technology",
    "despite never having needed": "despite never having needed it",
}
_CUE_PREP = {
    "of", "to", "for", "with", "without", "in", "on", "at", "by",
    "from", "into", "over", "under", "about", "against", "between",
    "through", "throughout", "during", "before", "after", "across",
    "beyond", "near", "towards", "toward", "around", "behind",
    "among", "within", "along", "upon", "per", "via", "off", "as",
    "than", "like", "until", "since", "despite", "besides", "except",
    "onto",
}
_CUE_FUNC = _CUE_PREP | {
    "and", "or", "but", "that", "which", "who", "whom", "whose",
    "when", "where", "while", "because", "although", "if", "so",
    "such", "the", "a", "an", "their", "its", "his", "her", "our",
    "your", "my", "this", "these", "those", "more", "most", "less",
    "very", "not", "no", "is", "are", "was", "were", "be", "been",
    "being", "can", "could", "may", "might", "should", "would",
    "will", "do", "does", "did", "have", "has", "had", "both",
    "either", "neither", "each", "every", "any", "some", "rather",
    "instead", "also", "still", "even", "just", "only",
}
_CUE_KEEP = {
    "paying for", "depend on", "needs to have", "matter more",
    "sleep less", "share less", "receive less", "flown in",
    "heavily depend on", "opportunities to move on", "expected to do",
    "actually suited to", "need that practice most",
    "who speaks first", "who remains silent",
    "which responses succeed", "which options receive attention",
    "which turn to take", "that damage is real",
    "learners repeatedly fall behind",
}
_CUE_ADV = {
    "often", "rarely", "still", "also", "then", "together", "alone",
    "immediately", "already", "always", "never", "sometimes",
    "usually", "frequently", "quickly", "slowly", "easily",
    "directly", "effectively", "efficiently", "clearly", "simply",
    "mainly", "largely", "partly", "fully", "well", "better",
    "more", "less", "most", "least", "very", "quite", "rather",
    "instead", "however", "therefore", "thus", "hence", "meanwhile",
    "finally", "first", "second", "next", "now", "today",
    "initially", "eventually", "regularly", "daily", "weekly",
    "annually", "hard", "fast", "early", "late", "long", "far",
    "much", "even", "regardless", "online", "altogether",
    "worldwide", "sooner", "easier", "enough", "elsewhere",
}
_CUE_MODAL = {"can", "could", "may", "might", "should", "would",
              "will", "shall", "must", "ought", "cannot"}
_CUE_AUX = {"is", "are", "was", "were", "be", "been", "being",
            "has", "have", "had", "does", "do", "did", "am"}
_CUE_CONJ = {"and", "or", "but", "because", "although", "while",
             "whereas", "if", "when", "unless", "until", "so", "yet",
             "nor", "as", "than", "that", "which", "who", "whom",
             "whose", "where", "whether", "before", "after", "since"}
_CUE_DET = {"the", "a", "an", "this", "that", "these", "those",
            "their", "its", "his", "her", "our", "your", "my",
            "each", "every", "any", "some", "no", "all", "both",
            "either", "neither", "another", "other", "same", "such",
            "several", "many", "few", "more", "most", "less"}
_CUE_VERBS = set(
    "argue argues believe believes think thinks claim claims say says "
    "show shows mean means make makes take takes give gives keep keeps "
    "help helps allow allows let lets need needs want wants require "
    "requires include includes involve involves provide provides offer "
    "offers create creates cause causes lead leads result results "
    "depend depends rely relies focus focuses aim aims tend tends "
    "seem seems remain remains become becomes grow grows rise rises "
    "fall falls increase increases decrease decreases reduce reduces "
    "improve improves develop develops support supports protect "
    "protects prevent prevents encourage encourages discourage "
    "discourages promote promotes produce produces generate generates "
    "build builds teach teaches learn learns study studies work works "
    "live lives play plays spend spends pay pays buy buys sell sells "
    "use uses choose chooses decide decides consider considers regard "
    "regards view views see sees look looks feel feels find finds get "
    "gets set sets put puts bring brings carry carries hold holds meet "
    "meets face faces join joins follow follows reach reaches receive "
    "receives gain gains lose loses win wins fail fails succeed "
    "succeeds happen happens occur occurs exist exists matter matters "
    "count counts cost costs serve serves act acts behave behaves "
    "respond responds react reacts adapt adapts adjust adjusts change "
    "changes vary varies differ differs belong belongs contain "
    "contains consist consists represent represents reflect reflects "
    "indicate indicates suggest suggests prove proves demonstrate "
    "demonstrates explain explains describe describes discuss "
    "discusses examine examines compare compares evaluate evaluates "
    "assess assesses identify identifies recognise recognises "
    "understand understands know knows remember remembers forget "
    "forgets notice notices realise realises expect expects hope "
    "hopes wish wishes prefer prefers enjoy enjoys avoid avoids "
    "practise practises prepare prepares train trains educate "
    "educates employ employs hire hires recruit recruits manage "
    "manages run runs operate operates control controls regulate "
    "regulates limit limits restrict restricts ban bans permit "
    "permits enable enables force forces oblige obliges compel "
    "compels persuade persuades convince convinces influence "
    "influences affect affects shape shapes determine determines "
    "govern governs rule rules guide guides direct directs supervise "
    "supervises monitor monitors check checks measure measures record "
    "records report reports publish publishes announce announces "
    "introduce introduces launch launches establish establishes "
    "design designs construct constructs manufacture manufactures "
    "supply supplies deliver delivers distribute distributes market "
    "markets advertise advertises attract attracts appeal appeals "
    "compete competes cooperate cooperates collaborate collaborates "
    "share shares divide divides allocate allocates invest invests "
    "fund funds finance finances charge charges earn earns save saves "
    "borrow borrows lend lends owe owes afford affords price prices "
    "value values weigh weighs amount amounts total totals exceed "
    "exceeds match matches equal equals range ranges cover covers "
    "comprise comprises distract distracts retire retires persist "
    "persists continue continues achieve achieves move moves obtain "
    "obtains grasp grasps contest contests reward rewards dominate "
    "dominates harm harms hurt hurts damage damages threaten "
    "threatens risk risks involve involves entail entails imply "
    "implies signify signifies denote denotes constitute constitutes "
    "form forms comprise comprises represent represents embody "
    "embodies reflect reflects mirror mirrors parallel parallels "
    "resemble resembles differ differs vary varies fluctuate "
    "fluctuates oscillate oscillates alternate alternates rotate "
    "rotates circulate circulates spread spreads extend extends "
    "expand expands shrink shrinks contract contracts widen widens "
    "narrow narrows deepen deepens heighten heightens strengthen "
    "strengthens weaken weakens intensify intensifies diminish "
    "diminishes decline declines deteriorate deteriorates worsen "
    "worsens ameliorate ameliorates enhance enhances augment augments "
    "amplify amplifies magnify magnifies escalate escalates surge "
    "surges soar soars plummet plummets plunge plunges dive dives "
    "sink sinks float floats drift drifts wander wanders roam roams "
    "travel travels journey journeys migrate migrates immigrate "
    "immigrates emigrate emigrates relocate relocates settle settles "
    "reside resides dwell dwells inhabit inhabits occupy occupies "
    "populate populates".split())
_CUE_ADJ = {
    "long", "short", "large", "small", "big", "great", "good", "bad",
    "new", "old", "young", "high", "low", "full", "free", "open",
    "public", "private", "local", "global", "national",
    "international", "social", "political", "economic", "financial",
    "medical", "physical", "mental", "general", "special", "certain",
    "particular", "specific", "different", "similar", "same",
    "other", "another", "first", "second", "third", "last", "next",
    "early", "late", "recent", "current", "future", "past",
    "present", "modern", "traditional", "common", "popular",
    "important", "essential", "necessary", "available", "possible",
    "likely", "able", "ready", "willing", "aware", "responsible",
    "difficult", "easy", "hard", "simple", "complex", "serious",
    "severe", "major", "minor", "main", "key", "central", "direct",
    "indirect", "effective", "efficient", "successful", "useful",
    "valuable", "beneficial", "harmful", "dangerous", "safe",
    "healthy", "strong", "weak", "rich", "poor", "happy", "wider",
    "broader", "greater", "higher", "lower", "better", "best",
    "worst", "inexpensive", "balanced", "repeated", "lengthy",
    "guided", "structured", "personalised", "personalized",
    "supervised", "recognised", "recognized", "organised",
    "organized", "specialised", "specialized", "qualified",
    "experienced", "skilled", "trained", "educated", "employed",
    "unemployed", "married", "single", "female", "male", "adult",
    "human", "natural", "cultural", "environmental", "educational",
    "professional", "commercial", "industrial", "agricultural",
    "urban", "rural", "domestic", "foreign", "native", "official",
    "formal", "informal", "legal", "illegal", "criminal", "violent",
    "urgent", "immediate", "regular", "daily", "weekly", "annual",
    "constant", "continuous", "frequent", "occasional", "rare",
    "usual", "normal", "typical", "standard", "basic", "advanced",
    "practical", "theoretical", "academic", "technical",
    "scientific", "digital", "electronic", "online", "virtual",
    "real", "actual", "true", "false", "clear", "obvious", "evident",
    "sure", "unlikely", "impossible", "significant", "substantial",
    "considerable", "extensive", "wide", "narrow", "broad", "deep",
    "heavy", "light", "soft", "rough", "smooth", "sharp", "flat",
    "round", "straight", "empty", "clean", "dirty", "fresh", "wet",
    "dry", "hot", "cold", "warm", "cool", "bright", "dark", "loud",
    "quiet", "silent", "busy", "calm", "active", "passive",
    "positive", "negative", "neutral", "fair", "unfair", "equal",
    "unequal", "opposite", "separate", "joint", "shared",
    "individual", "collective", "personal", "secret", "hidden",
    "visible", "known", "unknown", "famous", "unique", "ordinary",
    "irregular", "unofficial", "valid", "invalid", "correct",
    "wrong", "right", "accurate", "exact", "precise", "approximate",
    "uncertain", "confident", "aware", "unaware", "conscious",
    "alive", "dead", "sick", "ill", "well", "fit", "tired", "awake",
    "hungry", "prepared", "unwilling", "unable", "capable",
    "careful", "careless", "patient", "polite", "rude", "kind",
    "cruel", "friendly", "hostile", "generous", "selfish", "honest",
    "brave", "proud", "happy", "sad", "angry", "nervous", "excited",
    "bored", "interested", "surprised", "worried", "afraid",
    "pleased", "satisfied", "disappointed", "grateful", "sorry",
    "glad", "delighted", "lonely", "alone", "together", "divorced",
    "pregnant", "final", "whole", "entire", "complete", "total",
    "overall", "general", "specific", "particular", "certain",
    "sure", "likely", "unlikely", "possible", "impossible",
    "necessary", "essential", "important", "significant",
}


def _cue_adjlike(w):
    return w in _CUE_ADJ or w.endswith(
        ("al", "ic", "ical", "ive", "ous", "ful", "less", "able",
         "ible", "ant", "ent", "ary", "ory", "est", "ised", "ized"))


def _cue_adv(w):
    return w in _CUE_ADV or (w.endswith("ly") and len(w) > 4)


def _cue_verbish(w):
    return w in _CUE_VERBS or w in _CUE_MODAL or w in _CUE_AUX or \
        (w.endswith("ed") and len(w) > 4) or \
        (w.endswith("ing") and len(w) > 5)


def _repair_cue(en, cue):
    # Possessive severed: cue ends at the possessor, ’s + head follow.
    _idx = en.lower().find(cue.lower())
    if _idx >= 0 and en[_idx + len(cue):_idx + len(cue) + 1] in ("’", "'"):
        _m = re.match(r"[’'](?:s\s+|\s+)([A-Za-z][A-Za-z'-]*)",
                      en[_idx + len(cue):])
        if _m:
            return cue + en[_idx + len(cue):_idx + len(cue) + _m.end()]
    if cue in _CUE_EXACT and _CUE_EXACT[cue].lower() in en.lower():
        return _CUE_EXACT[cue]
    if cue.lower() in _CUE_KEEP:
        return cue
    toks = [(m.group(0), m.start(), m.end())
            for m in re.finditer(r"[A-Za-z][A-Za-z'-]*", en)]
    low = [t[0].lower() for t in toks]
    ct = [t.lower() for t in re.findall(r"[A-Za-z][A-Za-z'-]*", cue)]
    if not ct:
        return cue
    span = None
    for i in range(len(low) - len(ct) + 1):
        if low[i:i + len(ct)] == ct:
            span = [i, i + len(ct)]
            break
    if not span:
        return cue
    a, b = span
    orig = (a, b)
    for _ in range(8):
        changed = False
        # Trailing function word with complement following: trim to
        # the complete head (extend left over modifiers if head is
        # a single word). Phrasal particles stay when complete.
        if b < len(toks) and low[b - 1] in (
                "behind", "up", "out", "off", "away", "back", "down") \
                and (low[b] in _CUE_PREP or low[b] in _CUE_CONJ):
            pass
        elif b < len(toks) and low[b - 1] == "like" and b - a >= 2 \
                and low[b - 2] in ("they", "you", "we", "he", "she",
                                   "it", "i"):
            pass  # "as they like": complete clause, not a preposition
        elif b < len(toks) and low[b - 1] in _CUE_FUNC \
                and low[b - 1] not in ("more", "less", "most") \
                and not (low[b - 1] in _CUE_AUX | _CUE_MODAL
                         and b - a >= 2 and low[b - 2] in (
                             "they", "he", "she", "we", "you", "i",
                             "it")):
            j = b
            while j > a and low[j - 1] in _CUE_FUNC:
                j -= 1
            if j - a >= 2:
                b = j
                changed = True
            elif j - a == 1:
                k = a
                while k > 0 and a - k < 2 and low[k - 1] not in _CUE_FUNC \
                        and not _cue_verbish(low[k - 1]) \
                        and en[toks[k - 1][2]:toks[k][1]].strip() in ("", "-"):
                    k -= 1
                a, b = k, j
                changed = True
            if changed:
                continue
        # Start severed: that/and/or/but + fragment. Coordinated NP
        # extends left over the first conjunct instead of trimming.
        if low[a] in ("that", "and", "or", "but") and b - a >= 2:
            if low[a] == "that" and not low[a + 1].endswith("ing"):
                pass
            elif low[a] in ("and", "or") and a > 0 \
                    and low[a - 1] not in _CUE_FUNC \
                    and not _cue_verbish(low[a - 1]) \
                    and en[toks[a - 1][2]:toks[a][1]].strip() == "":
                a -= 1
                changed = True
                continue
            else:
                a += 1
                changed = True
                continue
        # who/which/whose without antecedent: extend left over the
        # antecedent NP (never across punctuation).
        if low[a] in ("who", "which", "whose") and a > 0:
            if low[a - 1] not in _CUE_FUNC \
                    and not _cue_verbish(low[a - 1]) \
                    and en[toks[a - 1][2]:toks[a][1]].strip() == "" \
                    and low[a - 1] not in ("example", "instance"):
                k = a - 1
                while k > 0 and a - k < 3 \
                        and en[toks[k - 1][2]:toks[k][1]].strip() == "" \
                        and (low[k - 1] in _CUE_DET or
                             (low[k - 1] not in _CUE_FUNC
                              and not _cue_verbish(low[k - 1]))):
                    k -= 1
                    if low[k] in _CUE_DET:
                        break
                a = k
                changed = True
                continue
        # Subject pronoun severed from its verb/modal/aux.
        if b < len(toks) and low[b - 1] in (
                "they", "he", "she", "we", "you", "i") \
                and (low[b] in _CUE_VERBS or low[b] in _CUE_MODAL
                     or low[b] in _CUE_AUX) \
                and en[toks[b - 1][2]:toks[b][1]].strip() == "":
            b += 1
            continue
        # Right severed: head/object follows in the sentence.
        if b < len(toks):
            nxt = low[b]
            between = en[toks[b - 1][2]:toks[b][1]]
            if between.strip() == "" and nxt not in _CUE_CONJ \
                    and nxt not in _CUE_PREP and nxt not in _CUE_MODAL \
                    and nxt not in _CUE_AUX and not _cue_adv(nxt) \
                    and nxt not in (
                        "they", "he", "she", "it", "we", "you", "i",
                        "them", "him", "her", "us", "me", "this",
                        "that", "these", "those", "there", "here",
                        "itself", "themselves", "left", "combined",
                        "cannot", "behind", "year", "years"):
                last = low[b - 1]
                last_is_verb = _cue_verbish(last) and not (
                    b - a >= 2 and (low[b - 2] in _CUE_DET
                                    or _cue_adjlike(low[b - 2])))
                if last in ("they", "he", "she", "it", "we", "you",
                            "i") and (nxt in _CUE_VERBS
                                      or nxt in _CUE_AUX):
                    b += 1  # "how they teach": pronoun severed from verb
                    changed = True
                    continue
                if nxt in _CUE_VERBS and not _cue_adjlike(last) \
                        and (not last_is_verb
                             or last in ("view", "point", "case",
                                         "fact", "idea", "claim")):
                    pass  # subject NP + finite verb: complete
                elif nxt in _CUE_DET:
                    if last_is_verb or last in (
                            "up", "out", "off", "away", "back", "down"):
                        j = b + 1
                        while j < len(toks) and j - b < 5 \
                                and low[j] not in _CUE_CONJ \
                                and low[j] not in _CUE_PREP \
                                and low[j] not in _CUE_MODAL \
                                and low[j] not in _CUE_AUX \
                                and not _cue_adv(low[j]):
                            j += 1
                            if _cue_adjlike(low[j - 1]):
                                continue
                            break
                        if j > b + 1 or (j == b + 1 and j < len(toks)):
                            b = j
                            changed = True
                            continue
                elif nxt in ("up", "out", "off", "away", "back",
                             "down", "over"):
                    b += 1
                    changed = True
                    continue
                elif not _cue_verbish(nxt) or nxt.endswith("ing") \
                        or _cue_adjlike(last) or last_is_verb:
                    head_next = (
                        b + 1 >= len(toks) or low[b + 1] in _CUE_CONJ
                        or low[b + 1] in _CUE_PREP
                        or low[b + 1] in _CUE_MODAL
                        or low[b + 1] in _CUE_AUX
                        or low[b + 1] in _CUE_VERBS
                        or (b + 1 < len(toks)
                            and en[toks[b][2]:toks[b + 1][1]].strip()))
                    if not _cue_adv(last) and (
                            _cue_adjlike(last) or last_is_verb
                            or last in _CUE_DET or head_next):
                        j = b
                        while j < len(toks) and j - b < 5:
                            w = low[j]
                            if w in _CUE_CONJ or w in _CUE_PREP \
                                    or w in _CUE_MODAL or w in _CUE_AUX \
                                    or _cue_adv(w) \
                                    or (w in _CUE_VERBS and j > b
                                        and not _cue_adjlike(low[j - 1])):
                                break
                            j += 1
                            if _cue_adjlike(low[j - 1]):
                                continue
                            if j < len(toks):
                                fol = low[j]
                                bet = en[toks[j - 1][2]:toks[j][1]]
                                if bet.strip() or fol in _CUE_CONJ \
                                        or fol in _CUE_PREP \
                                        or fol in _CUE_MODAL \
                                        or fol in _CUE_AUX \
                                        or fol in _CUE_VERBS \
                                        or _cue_adv(fol):
                                    break
                                if low[j - 1].endswith("s") and not \
                                        low[j - 1].endswith(
                                            ("ss", "us", "is")):
                                    break
                            else:
                                break
                        if j > b:
                            b = j
                            changed = True
                            continue
        if not changed:
            break
    if (a, b) == orig:
        return cue
    return en[toks[a][1]:toks[b - 1][2]]


def _repair_idea(idea, vi):
    # Idea must be a gist, never the full vi or an adverbial-only
    # prefix of it. Complete it with the main clause / a shortened
    # clause so it is neither vi verbatim nor a truncated prefix.
    core = idea.split(": ", 1)[1] if ": " in idea and \
        len(idea.split(": ", 1)[0]) < 40 else idea
    prefix = idea[:len(idea) - len(core)]
    vi_core = vi.strip().rstrip(".")
    def gist(text):
        parts = [x.strip() for x in re.split(r"[,;]", text) if x.strip()]
        if len(parts) > 1:
            pool = parts[1:] if re.match(
                r"(Với|Trong|Khi|Nếu|Dù|Mặc dù|Bằng|Nhờ|Do|Vì|Sau|Trước|"
                r"Đối với|Theo|Ở|Tại|Từ|Đến|Cho|Về|Bởi|Nhằm|Để|Ngoài|"
                r"Thay vì|Giữa|Dưới|Bằng cách)\b", parts[0]) else parts
            main = max(pool, key=len)
            if len(main) >= 20:
                return main[0].upper() + main[1:]
        return text
    if core.strip().rstrip(".") == vi_core:
        g = gist(vi_core)
        if g == vi_core:
            return prefix + vi_core + " (ý chính)"
        if not prefix and vi_core.lower().startswith(g.lower()):
            return "Ý chính: " + g
        return prefix + g
    if vi.startswith(core) and len(core) < len(vi_core):
        rest = vi[len(core):]
        if rest.startswith(",") and re.match(
                r"(Với|Trong|Khi|Nếu|Dù|Mặc dù|Bằng|Nhờ|Do|Vì|Sau|Trước|"
                r"Đối với|Theo|Ở|Tại|Từ|Đến|Cho|Về|Bởi|Nhằm|Để|Ngoài|"
                r"Thay vì|Giữa|Dưới|Bằng cách)\b", core):
            return prefix + gist(vi_core)
    if re.search(r"\b(và|hay|của|cho|với|không|là|một|các|những|"
                 r"được|bị|để|trong|trên|dưới|giữa|sau|trước)$",
                 core.strip()):
        return prefix + gist(vi_core)
    if not prefix and vi_core.lower().startswith(core.strip().lower()) \
            and core.strip().rstrip(".") != vi_core:
        return "Ý chính: " + idea
    return idea


# Idea de86/de11 exact minors (degree dropped, meta idea, garbled).
idea_replace(
    2025, "de86",
    "Khép lập luận: Tôi phản đối miễn học phí đồng loạt khi nguồn lực hạn chế vì trợ giúp theo nhu cầu có thể dành nhiều ngân sách hơn cho sinh viên vốn sẽ bị chi phí loại khỏi đại học",
    "Khép lập luận: Tôi phần lớn phản đối miễn học phí đồng loạt khi nguồn lực hạn chế vì trợ giúp theo nhu cầu dành ngân sách cho sinh viên vốn sẽ bị chi phí loại khỏi đại học")
idea_replace(
    2025, "de86",
    "Khép lập luận: Tôi ủng hộ việc chi trả toàn bộ học phí đại học vì chính sách này có thể mở rộng cơ hội học tập và tăng cường nguồn nhân lực, đồng thời chính sách cần có đủ kinh phí và năng lực giảng dạy",
    "Khép lập luận: Tôi hoàn toàn đồng ý chính phủ nên trả toàn bộ học phí đại học vì mở rộng cơ hội học tập và tăng cường nguồn nhân lực")
idea_replace(
    2025, "de11",
    "Lập luận đúng zero tax: quyền sở hữu",
    "Thuế bắt buộc lấy một phần thu nhập: vấn đề là quyền sở hữu thu nhập")
idea_replace(
    2026, "de86",
    "Thiết bị hợp cửa hàng ít chỗ sửa lâu dài",
    "Thiết bị cho cửa hàng cần di chuyển hàng nhanh, ít chỗ sửa công trình")
idea_replace(
    2026, "de11",
    "Luận điểm chính: Với thời khóa biểu rõ ràng, giảng dạy có phản hồi và hoạt động nhóm được tổ chức",
    "Luận điểm chính: Học tại nhà có tổ chức có thể đảm nhiệm nhiều chức năng của trường học")
idea_replace(
    2026, "de11",
    "Lý do bổ sung: Người học lớn hơn có thể dừng bài giảng",
    "Lý do bổ sung: Người học lớn hơn dừng bài giảng, thử giải bài rồi quay lại giải thích")

for _year in (2025, 2026):
    for _de in SRC[_year]:
        for _stance, _section, _route, _slot in all_records(_year, _de):
            _r = rec(_year, _de, _stance, _section, _route, _slot)
            _words = [_repair_cue(_r["en"], w) for w in _r["words"]]
            # Dedupe preserving order (repair can merge two cues).
            _words = list(dict.fromkeys(_words))
            _idea = _repair_idea(_r["idea"], _r["vi"])
            if _words != _r["words"] or _idea != _r["idea"]:
                for _old, _new in zip(_r["words"], _words):
                    if _old != _new and _old in _r.get("structure", ""):
                        _r["structure"] = _r["structure"].replace(
                            _old, _new)
                _r["words"] = _words
                _r["idea"] = _idea
                touched.append((_year, _de, _stance, _section,
                                _route, _slot))
                bump("cue_idea_repair_source")
for _side in HAND.values():
    for _r in _side.values():
        if isinstance(_r, dict) and "words" in _r:
            _words = list(dict.fromkeys(
                _repair_cue(_r["en"], w) for w in _r["words"]))
            _idea = _repair_idea(_r["idea"], _r["vi"])
            if _words != _r["words"] or _idea != _r["idea"]:
                for _old, _new in zip(_r["words"], _words):
                    if _old != _new and _old in _r.get("structure", ""):
                        _r["structure"] = _r["structure"].replace(
                            _old, _new)
                _r["words"] = _words
                _r["idea"] = _idea
                bump("cue_idea_repair_handwriting")
for _p in ACAD["prompts"]:
    for _st in _p["stances"].values():
        for _s in _st["slots"]:
            _words = list(dict.fromkeys(
                _repair_cue(_s["en"], w) for w in _s["words"]))
            _idea = _repair_idea(_s["idea"], _s["vi"])
            if _words != _s["words"] or _idea != _s["idea"]:
                for _old, _new in zip(_s["words"], _words):
                    if _old != _new and _old in _s.get("structure", ""):
                        _s["structure"] = _s["structure"].replace(
                            _old, _new)
                _s["words"] = _words
                _s["idea"] = _idea
                bump("cue_idea_repair_academic")

# Structure minors: a structure whose English outside placeholders
# no longer appears in the (rewritten) sentence is rebuilt as a
# frame around the sentence's key cue, in source and academic.
def _structure_stale(structure, en):
    outside = re.sub(r"\[[^\]]*\]", " ", str(structure or ""))
    outside = outside.split("cụm then chốt:")[0]
    words = [w.lower() for w in re.findall(r"[A-Za-z']+", outside)]
    enwords = set(re.findall(r"[a-z']+", en.lower()))
    missing = [w for w in words if w not in enwords]
    return len(missing) >= 4 and len(missing) > len(words) // 2


for _year in (2025, 2026):
    for _de in SRC[_year]:
        for _stance, _section, _route, _slot in all_records(_year, _de):
            _r = rec(_year, _de, _stance, _section, _route, _slot)
            if _structure_stale(_r.get("structure"), _r["en"]):
                _cue = _r["words"][0] if _r["words"] else _r["en"]
                _r["structure"] = (
                    f"[chủ ngữ] + [động từ] + [nội dung] "
                    f"— cụm then chốt: {_cue}.")
                touched.append((_year, _de, _stance, _section,
                                _route, _slot))
                bump("structure_rebuild_source")
for _p in ACAD["prompts"]:
    for _st in _p["stances"].values():
        _tab3 = {x["slot"]: x for x in _st["tab3_sentence_structure"]}
        for _s in _st["slots"]:
            if _structure_stale(_s.get("structure"), _s["en"]):
                _cue = _s["words"][0] if _s["words"] else _s["en"]
                _s["structure"] = (
                    f"[chủ ngữ] + [động từ] + [nội dung] "
                    f"— cụm then chốt: {_cue}.")
                _t = _tab3.get(_s["slot"])
                if _t is not None:
                    _t["formula"] = _s["structure"]
                bump("structure_rebuild_academic")

# Structure minors (cont.): cue replacement inside a sentence-derived
# frame can duplicate adjacent words/phrases; meta placeholder labels
# are replaced with learner-facing labels. Dedupe adjacent repeated
# n-grams (idioms face to face etc. exempt) in source/academic/tab3.
_META_LABELS21 = {
    "[lập trường + mức độ]": "[lập trường]",
    "[luận điểm chính của đoạn]": "[luận điểm chính]",
    "[lý do trực tiếp của luận điểm]": "[lý do]",
    "[hệ quả trực tiếp của cơ chế đã nêu]": "[hệ quả]",
    "[cơ chế vận hành của luận điểm]": "[cơ chế]",
    "[chi tiết cụ thể hóa ý chung]": "[chi tiết]",
    "[trường hợp cụ thể minh họa luận điểm]": "[ví dụ]",
    "[phạm vi và lượng từ của đề giữ nguyên]": "[phạm vi của đề]",
    "[tổng hợp hai thân bài + lập trường giữ nguyên mức độ]":
        "[tổng hợp + lập trường]",
    "[lý do bổ sung độc lập]": "[lý do bổ sung]",
}
_IDIOM_DUP21 = {"face to face", "step by step", "week to week",
                "side by side"}


def _dedupe_structure(text):
    if not text:
        return text
    for a, b in _META_LABELS21.items():
        text = text.replace(a, b)
    # Adjacent duplicated word/phrase outside placeholders.
    for _ in range(4):
        changed = False
        for n in (6, 5, 4, 3, 2, 1):
            pat = re.compile(
                r"\b((?:[A-Za-z][A-Za-z'-]*\s+){" + str(n - 1)
                + r"}[A-Za-z][A-Za-z'-]*)\s+\1\b", re.I)
            def _sub(m):
                seg = m.group(0).lower()
                return m.group(0) if seg in _IDIOM_DUP21 else m.group(1)
            text2 = pat.sub(_sub, text)
            if text2 != text:
                text, changed = text2, True
        if not changed:
            break
    return text


for _year in (2025, 2026):
    for _de in SRC[_year]:
        for _stance, _section, _route, _slot in all_records(_year, _de):
            _r = rec(_year, _de, _stance, _section, _route, _slot)
            _new = _dedupe_structure(_r.get("structure"))
            if _new != _r.get("structure"):
                _r["structure"] = _new
                touched.append((_year, _de, _stance, _section,
                                _route, _slot))
                bump("structure_dedupe_source")
for _side in HAND.values():
    for _r in _side.values():
        if isinstance(_r, dict) and "structure" in _r:
            _new = _dedupe_structure(_r.get("structure"))
            if _new != _r.get("structure"):
                _r["structure"] = _new
                bump("structure_dedupe_handwriting")
for _p in ACAD["prompts"]:
    for _st in _p["stances"].values():
        _tab3 = {x["slot"]: x for x in _st["tab3_sentence_structure"]}
        for _s in _st["slots"]:
            _new = _dedupe_structure(_s.get("structure"))
            if _new != _s.get("structure"):
                _s["structure"] = _new
                bump("structure_dedupe_academic")
            _t = _tab3.get(_s["slot"])
            if _t is not None and _t.get("formula") != _s["structure"]:
                # Only sync when formula is the same frame modulo
                # duplication/meta labels, not a distinct formula.
                if _dedupe_structure(_t.get("formula")) == _s["structure"] \
                        or _t.get("example_en") == _s["en"]:
                    _t["formula"] = _s["structure"]
                    bump("tab3_formula_sync")

# Tab2 minors (cont.): condition wording, example term, pos.
for _y, _de in ((2025, "de12"), (2026, "de148")):
    _v = PROMPTS[(_y, _de)]["tab2_vocabulary"][1]
    _c = _v.get("near_synonym_conditions", "")
    if "Raise sales thay được" in _c:
        _v["near_synonym_conditions"] = _c.replace(
            "Raise sales thay được vì",
            "Raise sales dùng được ở vị trí này vì")
        bump("vocab_condition_wording")
vocab(2025, "de103", 8,
      en="Work can help young people reach maturity.",
      vi="Đi làm có thể giúp người trẻ đạt độ chín chắn.")
vocab(2026, "de5", 1, pos="noun phrase [U]")


# Structure minors (cont.): because-clause frame and indirect-question
# chip label must match derived frame typing.
structure_replace(
    2025, "de95",
    "People with similar [thói quen] can experience different [kết quả] because [rủi ro/hoàn cảnh] differ.",
    "People with similar [thói quen] can experience different [kết quả] because [mệnh đề lý do].")
structure_replace(
    2025, "de83",
    "[Nhóm] who decide in advance [nhu cầu/ngân sách] have a clear standard against which to [mệnh đề quan hệ rút gọn].",
    "[Nhóm] who decide in advance what [câu hỏi gián tiếp: nhu cầu] and how much [câu hỏi gián tiếp: ngân sách] have a clear standard against which to [mệnh đề quan hệ rút gọn].")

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
