#!/usr/bin/env python3
"""Round-16 (audit round 10) BLOCKING + minor data fixes.

Scope: 2025/2026 source + academic-v2 (tab1/tab2/slots/tab3/tab4/
position/label/route_labels) + handwriting.json (sync only; no
handwriting content change this round). No language-lab.js/index/
docs, no commit. check.js guards are edited separately to match:
attestation is slot-sentence-only (prompt-only terms are expansion),
POS/antonym-near-synonym/same-term-IPA corpus guards added.

2025: de98 tab1 fast-food contamination; de50 view_a tab4 body1
route mismatch (rebuild); de88 largely_disagree body1 example
opposite; de58 largely quota/tone-target strawman all routes
(+ same sentence in completely_disagree); de110 little-or-no
narrowed to no; de83 tab1 some-people self-report; de65 tab1
most-important + meaningless both.
2026: de125 view_b b2s1 VI healthcare/pension vs EN services/
communication (source primary+alt); de147 intro holds-institutions
undeveloped (removed, body develops informing citizens).
Alt/minors: 2025 de37 agree b2s4 EN/VI mismatch; de82 VI beyond
x3; de111 idea truncated; 2026 de148 much VI; de131 well-supported
VI; de2 short/extensive inconsistency.
Tab2: POS nothing-more-than/inherently-damaging/free-of-charge +
corpus adverbial/adjective phrase labelled noun phrase; examples
harm intransitive, preventable harms underfunded, conservation
needs limited; sustained-arguments gloss; expenditure VI budget;
on-credit gloss instalment; guided-schooling antonym in
near_synonym field + corpus heading class; opportunity-cost IPA
stress + corpus same-term IPA canonicalisation (tab2 + topic pair
term and near-synonym); attestation in_sentence must be attested
in an academic slot sentence, not prompt-only (de5/de24 named,
29 corpus flips).
Idempotent: exact-match edits are no-ops once applied; corpus
rules (POS, near-synonym class, IPA canonical, attestation,
tab4 rebuilds) find nothing on re-run.

Run: python3 fix/round16_blocking.py && python3 fix/cloze_assembly.py \
  && python3 fix/round3_exercises.py && python3 fix/round3b_frames.py \
  && python3 fix/round7_vocab_hints.py \
  && python3 fix/round10_tab3_data.py \
  && python3 fix/round15_blocking.py \
  && node fix/round13_check_fail.mjs && python3 fix/round16_blocking.py \
  && node check.js
(round15 restores guided assembly after cloze regeneration; its
old attestation definition is superseded by round16 running last,
so attestation/tab4/POS/IPA rules see final slot sentences.
Round8 omitted: it can write lab-topics.js.)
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


# =====================================================================
# TAB1 paraphrase contamination / scope
# =====================================================================
# de98: paraphrase 2 was a fast-food prompt from another topic.
tab1(2025, "de98", 1,
     en="Although science and technology are highly advanced, "
        "musicians, painters and writers are still greatly valued; "
        "what, then, can the arts reveal about life that science "
        "and technology cannot?",
     vi="Dù khoa học và công nghệ rất tiên tiến, nhạc sĩ, họa sĩ và "
        "nhà văn vẫn được trân trọng rất nhiều; vậy nghệ thuật có "
        "thể hé lộ điều gì về cuộc sống mà khoa học và công nghệ "
        "không thể?",
     note="Đổi cấu trúc although/what-then; giữ greatly valued, ba "
          "ví dụ nghệ sĩ và cả hai vế so sánh arts với science and "
          "technology.")
# de83: paraphrase 2 dropped the some-people-say self-report and
# turned amusing/annoying into enjoying/disliking.
tab1(2025, "de83", 1,
     en="Some people say they find advertisements amusing or "
        "annoying, yet claim the advertisements do not influence "
        "their purchasing decisions.",
     vi="Một số người nói họ thấy quảng cáo thú vị hoặc khó chịu, "
        "nhưng khẳng định quảng cáo không ảnh hưởng quyết định mua "
        "hàng của họ.",
     note="Giữ some people say they find: đây là tự nhận của họ, "
          "không phải sự thật đề khẳng định; giữ amusing/annoying "
          "và purchasing decisions.")
# de65: paraphrase 2 dropped most-important (work) and kept only
# meaningless (career). Both propositions must stay.
tab1(2025, "de65", 1,
     en="Some argue that work matters more than anything else in a "
        "person's life and that, without a satisfying career, life "
        "is meaningless.",
     vi="Một số người cho rằng công việc quan trọng hơn mọi thứ "
        "khác trong đời người và, nếu thiếu sự nghiệp thỏa mãn, "
        "cuộc sống vô nghĩa.",
     note="Giữ cả hai mệnh đề: work quan trọng nhất (more than "
          "anything else) và without a satisfying career thì life "
          "is meaningless.")
# de110: paraphrase 2 narrowed little-or-no to without.
tab1(2025, "de110", 1,
     en="With growing urban populations, more and more people live "
        "in homes with little or no outdoor space, such as a small "
        "balcony or no garden at all.",
     vi="Với dân số đô thị tăng, ngày càng nhiều người sống trong "
        "nhà có ít hoặc không có không gian ngoài trời, chẳng hạn "
        "ban công nhỏ hoặc không có vườn.",
     note="Giữ little or no outdoor space: ban công nhỏ là little, "
          "không vườn là no; không thu hẹp thành without.")

# =====================================================================
# 2025 de50 view_a: tab4 body1 chain came from a device-free route,
# not the primary slots learners see. Rebuild from slots.
# =====================================================================
rebuild(2025, "de50", "view_a_stronger")

# =====================================================================
# 2025 de88 largely_disagree: body1 (supporters of the prediction)
# primary example argued the opposite (face-to-face supervision).
# =====================================================================
replace_matching(
    2025, "de88",
    "For example, pupils carrying out a science experiment around "
    "the same equipment can learn safe handling while a teacher "
    "supervises them in person.",
    en="For example, a pupil who misses a lesson can replay a "
       "recorded explanation at home and complete adaptive "
       "exercises that adjust to the mistakes made.",
    vi="Ví dụ, học sinh vắng một buổi học có thể xem lại bài giảng "
       "ghi hình ở nhà và làm bài luyện thích ứng điều chỉnh theo "
       "lỗi đã mắc.",
    idea="Minh họa: Học sinh vắng buổi học có thể xem lại bài giảng "
         "ghi hình và làm bài luyện thích ứng ở nhà",
    words=["replay a recorded explanation", "adaptive exercises"],
    stances={"largely_disagree"})
rebuild(2025, "de88", "largely_disagree")

# =====================================================================
# 2025 de58 largely: quota / tone-target strawman. The proposition
# is reporting more positive stories, not a quota or tone target.
# =====================================================================
replace_matching(
    2025, "de58",
    "Where airtime and staffing are limited, a positive-news quota "
    "can divert resources from serious but uncomfortable problems "
    "requiring investigation.",
    en="Where airtime and staffing are limited, prioritising "
       "stories for their positive tone can divert resources from "
       "serious but uncomfortable problems requiring investigation.",
    vi="Khi thời lượng và nhân lực hạn chế, ưu tiên tin vì giọng "
       "tích cực có thể làm giảm nguồn lực dành cho những vấn đề "
       "nghiêm trọng nhưng khó chịu cần được điều tra.",
    idea="Lý do trực tiếp: Ưu tiên tin vì giọng tích cực có thể làm "
         "giảm nguồn lực dành cho những vấn đề nghiêm trọng nhưng "
         "khó chịu cần được điều tra",
    words=["prioritising stories for their positive tone",
           "problems requiring investigation"],
    stances={"largely_agree", "largely_disagree"})
replace_matching(
    2025, "de58",
    "If a newsroom redirects a fixed budget towards tone-based "
    "targets, these time-consuming investigations may receive "
    "less attention.",
    en="If a newsroom shifts reporters from investigations to "
       "producing more uplifting features, these time-consuming "
       "investigations may receive less attention.",
    vi="Nếu tòa soạn chuyển phóng viên từ điều tra sang sản xuất "
       "thêm bài tích cực, những cuộc điều tra tốn thời gian này "
       "có thể ít được quan tâm.",
    idea="Hệ quả: Những cuộc điều tra tốn thời gian này có thể ít "
         "được quan tâm",
    words=["receive less attention"],
    stances={"largely_agree", "largely_disagree",
             "completely_disagree"})
rebuild(2025, "de58", "largely_agree", "largely_disagree")

# =====================================================================
# 2025 de110: little-or-no narrowed to no throughout the essay.
# =====================================================================
replace_matching(
    2025, "de110",
    "With growing urban populations, homes without gardens, "
    "balconies or yards are becoming more common.",
    en="As cities grow, more and more people are living in homes "
       "with little or no outdoor space.",
    also_old=("As urban populations grow, more and more people "
              "live in homes with little or no outdoor space.",),
    vi="Khi dân số đô thị tăng, ngày càng nhiều người sống trong "
       "nhà có ít hoặc không có không gian ngoài trời.",
    idea="Diễn đạt lại đề: Khi dân số đô thị tăng, ngày càng nhiều "
         "người sống trong nhà có ít hoặc không có không gian "
         "ngoài trời",
    words=["little or no outdoor space"])
replace_matching(
    2025, "de110",
    "Although having no garden can save time and water, I believe "
    "this is mainly a negative development.",
    en="Although having little or no garden can save time and "
       "water, I believe this is mainly a negative development.",
    vi="Mặc dù có ít hoặc không có vườn có thể tiết kiệm thời gian "
       "và nước, tôi cho rằng đây phần lớn là một xu hướng tiêu "
       "cực.",
    idea="Nêu lập trường / báo trước: Tôi cho rằng đây phần lớn là "
         "một xu hướng tiêu cực",
    words=["mainly a negative development", "save time and water"])
replace_matching(
    2025, "de110",
    "Living without outdoor space does have some practical "
    "advantages for busy households.",
    en="Living with little or no outdoor space does have some "
       "practical advantages for busy households.",
    vi="Sống với ít hoặc không có không gian ngoài trời quả có một "
       "số lợi thế thực tế cho hộ gia đình bận rộn.",
    idea="Mặt tích cực thực tế của ít hoặc không có không gian "
         "ngoài trời",
    words=["little or no outdoor space", "practical advantages"])
replace_matching(
    2025, "de110",
    "Residents spend no time or money on garden maintenance, and "
    "water use for watering plants disappears.",
    en="Residents spend little or no time or money on garden "
       "maintenance, and water use for watering plants is minimal "
       "or disappears altogether.",
    vi="Cư dân tốn ít hoặc không tốn thời gian hay tiền cho bảo "
       "trì vườn, và nước tưới cây rất ít hoặc không còn.",
    idea="Ít hoặc không bảo trì vườn, ít hoặc không nước tưới",
    words=["garden maintenance", "water use"])
replace_matching(
    2025, "de110",
    "Without a garden, balcony or yard, children have less room "
    "for physical activity and adults get less fresh air at home.",
    en="With little or no garden, balcony or yard, children have "
       "less room for physical activity and adults get less fresh "
       "air at home.",
    vi="Với ít hoặc không có vườn, ban công hay sân, trẻ em ít chỗ "
       "cho hoạt động thể chất hơn và người lớn ít không khí trong "
       "lành tại nhà hơn.",
    idea="Ít hoặc không có vườn, ban công hay sân thì ít chỗ vận "
         "động và ít không khí trong lành",
    words=["little or no garden, balcony or yard",
           "physical activity"])
replace_matching(
    2025, "de110",
    "In conclusion, although homes without outdoor space save "
    "maintenance and water, the loss of fresh air, movement and "
    "green space makes this mainly a negative development.",
    en="In conclusion, although homes with little or no outdoor "
       "space save maintenance and water, the loss of fresh air, "
       "movement and green space makes this mainly a negative "
       "development.",
    vi="Kết lại, mặc dù nhà có ít hoặc không có không gian ngoài "
       "trời tiết kiệm bảo trì và nước, việc mất không khí trong "
       "lành, vận động và không gian xanh khiến đây phần lớn là "
       "một xu hướng tiêu cực.",
    idea="Khép lập luận: Nhà có ít hoặc không có không gian ngoài "
         "trời tiết kiệm bảo trì và nước, nhưng mất không khí "
         "trong lành, vận động và không gian xanh",
    words=["little or no outdoor space",
           "mainly a negative development"])
set_position(
    2025, "de110", "default",
    pos="Mặc dù có ít hoặc không có vườn có thể tiết kiệm thời "
        "gian và nước, tôi cho rằng đây phần lớn là một xu hướng "
        "tiêu cực.",
    rebuild=True)

# =====================================================================
# 2026 de125 view_b b2s1: VI healthcare/pension vs EN practical
# services / modern communication (primary + alternative copies).
# =====================================================================
replace_matching(
    2026, "de125",
    "Older people can have a better daily life than earlier "
    "generations when practical services support independence or "
    "modern communication helps them stay connected.",
    vi="Người cao tuổi có thể có cuộc sống hằng ngày tốt hơn các "
       "thế hệ trước khi dịch vụ thiết thực hỗ trợ sự độc lập hoặc "
       "phương tiện liên lạc hiện đại giúp họ giữ liên hệ.",
    idea="Luận điểm chính: Người cao tuổi có thể có cuộc sống "
         "hằng ngày tốt hơn các thế hệ trước khi dịch vụ thiết "
         "thực hỗ trợ sự độc lập hoặc phương tiện liên lạc hiện "
         "đại giúp họ giữ liên hệ",
    stances={"view_b_stronger"})
rebuild(2026, "de125", "view_b_stronger")

# =====================================================================
# 2026 de147: intro/position claimed holds-institutions-to-account
# but body1 develops informing citizens' decisions only. Remove
# the undeveloped claim (pitfall already warns against it).
# =====================================================================
replace_matching(
    2026, "de147",
    "News is important because it informs citizens and holds "
    "institutions to account. Negative stories dominate because "
    "threats attract human attention, but news organisations "
    "should balance necessary reporting of problems with credible "
    "positive developments.",
    en="News is important because it informs citizens about events "
       "that affect their decisions. Negative stories dominate "
       "because threats attract human attention, but news "
       "organisations should balance necessary reporting of "
       "problems with credible positive developments.",
    vi="Tin tức quan trọng vì cung cấp cho công dân thông tin về "
       "những sự kiện ảnh hưởng đến quyết định của họ. Tin tiêu "
       "cực chiếm ưu thế vì mối đe dọa thu hút sự chú ý, nhưng cơ "
       "quan báo chí nên cân bằng việc đưa tin cần thiết về vấn "
       "đề với những tiến triển tích cực đáng tin cậy.",
    idea="Ba đáp án: thông tin cho quyết định, đe dọa hút chú ý, "
         "cân bằng tích cực",
    words=["informs citizens", "credible positive developments"])
set_position(
    2026, "de147", "default",
    pos="Tin tức quan trọng vì cung cấp cho công dân thông tin về "
        "những sự kiện ảnh hưởng đến quyết định của họ. Tin tiêu "
        "cực chiếm ưu thế vì mối đe dọa thu hút sự chú ý, nhưng cơ "
        "quan báo chí nên cân bằng việc đưa tin cần thiết về vấn "
        "đề với những tiến triển tích cực đáng tin cậy.",
    rebuild=True)

# =====================================================================
# Alt / minors
# =====================================================================
# 2025 de37 agree b2s4: EN support must not reduce the penalty;
# VI said conditions/support must be age-appropriate.
replace_matching(
    2025, "de37",
    "From this perspective, the same penalties as adults are "
    "justified for serious crimes, and any education or "
    "rehabilitative support in custody should not reduce the "
    "penalty itself.",
    vi="Theo quan điểm này, mức phạt tương đương người trưởng "
       "thành là chính đáng đối với tội nghiêm trọng, đồng thời "
       "giáo dục hay hỗ trợ phục hồi trong giam giữ không nên làm "
       "giảm chính mức phạt.",
    idea="Giới hạn/điều kiện: Mức phạt tương đương người trưởng "
         "thành là chính đáng đối với tội nghiêm trọng, đồng thời "
         "giáo dục hay hỗ trợ phục hồi trong giam giữ không nên "
         "làm giảm chính mức phạt",
    stances={"agree"})
# 2025 de82 VI beyond x3: matters beyond a lesson != more
# important than a lesson.
phrase_replace(
    2025, "de82",
    vi_pairs=[("vì sao giảm rác quan trọng hơn một tiết học",
               "vì sao giảm rác quan trọng vượt ra ngoài phạm vi "
               "một tiết học")])
# 2025 de111 idea truncated at childcare; VI/EN continue.
idea_replace(
    2025, "de111",
    "Hệ quả: Những thay đổi đột xuất lặp lại khiến người lao động "
    "khó lên kế hoạch chắc chắn cho chăm con",
    "Hệ quả: Những thay đổi đột xuất lặp lại khiến người lao động "
    "khó lên kế hoạch chắc chắn cho chăm con, nghỉ ngơi hoặc hoạt "
    "động xã hội")
# 2026 de148 much advertising != phần lớn (majority).
replace_matching(
    2026, "de148",
    "However, much advertising is designed to increase demand for "
    "products people do not really need.",
    vi="Tuy nhiên, nhiều quảng cáo được thiết kế để tăng nhu cầu "
       "đối với những sản phẩm người ta không thực sự cần.",
    idea="Nhiều quảng cáo tăng nhu cầu đồ không thật cần",
    stances={"largely_agree"})
# 2026 de131 well-supported = được hỗ trợ đầy đủ, not có bằng
# chứng tốt (well-evidenced).
replace_matching(
    2026, "de131",
    "More importantly, well-supported nutrition and activity "
    "programmes can reduce part of the disease burden and some "
    "avoidable treatment episodes.",
    vi="Quan trọng hơn, chương trình dinh dưỡng và vận động được "
       "hỗ trợ đầy đủ có thể giảm một phần gánh nặng bệnh tật và "
       "những đợt điều trị có thể tránh được.",
    idea="Luận điểm chính: Quan trọng hơn, chương trình dinh "
         "dưỡng và vận động được hỗ trợ đầy đủ có thể giảm một "
         "phần gánh nặng bệnh tật và những đợt điều trị có thể "
         "tránh được",
    words=["well-supported", "disease burden"],
    stances={"largely_agree"})
# 2026 de2 short/extensive: largely_agree proposes a SHORT course
# but its concession detail/alt argued from a lengthy/extensive
# one; largely_disagree argued only against an EXTENSIVE course,
# not compulsory art itself.
replace_matching(
    2026, "de2",
    "If a lengthy art course takes that place, the pupil may have "
    "to drop a physics class required for entry to the course.",
    en="If even that short compulsory course takes that place, "
       "the pupil may have to drop a physics class required for "
       "entry to the course.",
    vi="Nếu ngay cả khóa ngắn bắt buộc đó chiếm chỗ ấy, học sinh "
       "có thể phải bỏ môn vật lý vốn là điều kiện đầu vào của "
       "ngành.",
    idea="Khóa ngắn bắt buộc chiếm chỗ có thể khiến học sinh bỏ "
         "môn vật lý cần cho đầu vào",
    words=["short compulsory course"],
    stances={"largely_agree"})
replace_matching(
    2026, "de2",
    "An extensive requirement can also strain schools with few "
    "trained art teachers or limited studio space, even when they "
    "have enough time on paper.",
    en="Even a short compulsory requirement can also strain "
       "schools with few trained art teachers or limited studio "
       "space, even when they have enough time on paper.",
    vi="Ngay cả yêu cầu bắt buộc trong thời lượng ngắn cũng có "
       "thể gây khó cho trường thiếu giáo viên được đào tạo hoặc "
       "thiếu phòng thực hành, dù trên giấy tờ vẫn đủ giờ.",
    idea="Giới hạn/điều kiện: Ngay cả yêu cầu bắt buộc trong thời "
         "lượng ngắn cũng có thể gây khó cho trường thiếu giáo "
         "viên được đào tạo hoặc thiếu phòng thực hành",
    words=["short compulsory requirement"],
    stances={"largely_agree"})
replace_matching(
    2026, "de2",
    "An extensive compulsory art course can restrict students’ "
    "subject choices or strain schools with limited teaching "
    "resources.",
    en="Making art compulsory in high school can restrict "
       "students’ subject choices or strain schools with limited "
       "teaching resources.",
    vi="Bắt buộc học mỹ thuật ở trường trung học có thể hạn chế "
       "lựa chọn môn học của học sinh hoặc gây áp lực lên những "
       "trường thiếu nguồn lực giảng dạy.",
    idea="Bắt buộc mỹ thuật hạn chế lựa chọn, gây áp lực nguồn lực",
    words=["Making art compulsory", "subject choices"],
    stances={"largely_disagree"})
replace_matching(
    2026, "de2",
    "If a lengthy art course takes that place, the pupil may have "
    "to drop a physics class required for entry to the course.",
    en="If a compulsory art course takes that place, the pupil "
       "may have to drop a physics class required for entry to "
       "the course.",
    vi="Nếu khóa mỹ thuật bắt buộc chiếm chỗ đó, học sinh có thể "
       "phải bỏ môn vật lý vốn là điều kiện đầu vào của ngành.",
    idea="Khóa mỹ thuật bắt buộc chiếm chỗ có thể khiến học sinh "
         "bỏ môn vật lý cần cho đầu vào",
    words=["compulsory art course"],
    stances={"largely_disagree"})
replace_matching(
    2026, "de2",
    "An extensive requirement can also strain schools with few "
    "trained art teachers or limited studio space, even when they "
    "have enough time on paper.",
    en="A compulsory requirement can also strain schools with few "
       "trained art teachers or limited studio space, even when "
       "they have enough time on paper.",
    vi="Yêu cầu bắt buộc cũng có thể gây khó cho trường thiếu "
       "giáo viên được đào tạo hoặc thiếu phòng thực hành, dù "
       "trên giấy tờ vẫn đủ giờ.",
    idea="Giới hạn/điều kiện: Yêu cầu bắt buộc cũng có thể gây khó "
         "cho trường thiếu giáo viên được đào tạo hoặc thiếu "
         "phòng thực hành",
    words=["compulsory requirement"],
    stances={"largely_disagree"})
for _sid in ("largely_agree", "largely_disagree"):
    for _sec in ("body1", "body2"):
        _labels = SRC[2026]["de2"]["stances"][_sid].get(
            "route_labels", {}).get(_sec, {})
        for _route, _label in list(_labels.items()):
            if "thời lượng dài" in _label:
                route_label(
                    2026, "de2", _sid, _sec, _route,
                    _label.replace(
                        "yêu cầu học mỹ thuật trong thời lượng dài",
                        "yêu cầu học mỹ thuật bắt buộc"))
# 2025 de5 on-credit slot VI: trả góp (instalments) -> trả sau.
phrase_replace(
    2025, "de5",
    vi_pairs=[("mua trả góp máy giặt hoặc tủ lạnh mới",
               "mua trả sau máy giặt hoặc tủ lạnh mới")])

# Corpus-sync frame fixes: because + coordinated/adverb-split NP
# subject taught as a bare NP slot (badFrame guard). The reason
# complement is one clause slot.
replace_matching(
    2025, "de52",
    "I completely agree that the disadvantages of communication "
    "technology outweigh its advantages, because weaker "
    "face-to-face relationships and recurring interruptions harm "
    "well-being and productive work more than constant "
    "connectivity helps.",
    en="I completely agree that the disadvantages of communication "
       "technology outweigh its advantages, because weaker "
       "face-to-face relationships and recurring interruptions "
       "harm well-being and productive work more than constant "
       "connectivity helps.",
    structure="I completely agree that the disadvantages of "
              "[công nghệ] outweigh its advantages, because "
              "[mệnh đề lý do: hai cơ chế gây hại nhiều hơn lợi "
              "ích].",
    stances={"completely_agree"})
replace_matching(
    2026, "de7",
    "Although age group can strongly influence shopping habits, I "
    "largely disagree because income and household circumstances "
    "often influence purchasing more directly than age group.",
    en="Although age group can strongly influence shopping "
       "habits, I largely disagree because income and household "
       "circumstances often influence purchasing more directly "
       "than age group.",
    structure="Although [yếu tố đề] can strongly influence "
              "[hành vi], I largely disagree because [mệnh đề lý "
              "do: yếu tố đối thủ ảnh hưởng trực tiếp hơn].",
    stances={"largely_disagree"})

# =====================================================================
# TAB2 exact semantic fixes
# =====================================================================
# POS named + corpus adverbial/adjective phrase labelled NP.
POS_FIX = {
    (2025, "de44", "nothing more than"): "adverb phrase",
    (2026, "de38", "inherently damaging"): "adjective phrase",
    (2026, "de45", "free of charge"): "adverb phrase",
    (2025, "de108", "more important than ever"): "adjective phrase",
    (2025, "de113", "more important than"): "adjective phrase",
    (2026, "de21", "in season"): "adjective phrase",
    (2026, "de41", "in season"): "adjective phrase",
    (2026, "de32", "perceived as difficult"): "adjective phrase",
    (2026, "de44", "heavily advertised"): "adjective phrase",
}
for (year, de, term), pos in POS_FIX.items():
    for v in PROMPTS[(year, de)]["tab2_vocabulary"]:
        if v["term"].lower() == term and v["pos"] != pos:
            v["pos"] = pos
            bump("tab2_pos")
# Corpus rule: adverb+adjective / comparative-than / in-season
# shaped terms must not be labelled noun phrase.
_ADJ_HEAD = re.compile(
    r"^(?:[a-z]+ly\s+)?(?:damaging|harmful|beneficial|advertised|"
    r"difficult|important|popular|necessary|available|compulsory|"
    r"effective|higher|lower|better|worse)$")
for p in ACAD["prompts"]:
    for v in p["tab2_vocabulary"]:
        t = v["term"].lower()
        if v["pos"] != "noun phrase":
            continue
        if t == "nothing more than" or t == "free of charge":
            v["pos"] = "adverb phrase"
            bump("tab2_pos_corpus")
        elif re.search(r"\bthan\b", t) and not re.search(
                r"\b(influence|importance|priority|weight|demand|"
                r"access|support|funding|attention|time|money|"
                r"resources?|opportunities)\b", t):
            v["pos"] = "adjective phrase"
            bump("tab2_pos_corpus")
        elif t == "in season" or _ADJ_HEAD.match(t) and " " in t:
            v["pos"] = "adjective phrase"
            bump("tab2_pos_corpus")

# Examples: harm is transitive here; harms cannot be underfunded;
# conservation does not need limited resources.
V(2026, "de38", 1,
  en="Games on handheld devices can harm sleep and concentration "
     "when play continues late into the night.",
  vi="Trò chơi trên thiết bị cầm tay có thể gây hại cho giấc ngủ "
     "và khả năng tập trung khi chơi kéo dài đến khuya.")
V(2026, "de146", 6,
  en="Measures against preventable harms, such as flood "
     "protection, remain underfunded.",
  vi="Các biện pháp phòng ngừa tổn hại có thể tránh được, chẳng "
     "hạn chống lũ, vẫn thiếu kinh phí.")
V(2025, "de67", 1,
  en="Wildlife conservation must work with limited resources, so "
     "priorities have to be set.",
  vi="Bảo tồn sinh vật hoang dã và sinh cảnh của chúng phải hoạt "
     "động với nguồn lực giới hạn, nên cần đặt ưu tiên.")
# Sustained arguments gloss: developed coherently over many
# paragraphs, not continuous/persistent arguing.
V(2026, "de92", 6,
  gloss="lập luận triển khai mạch lạc qua nhiều đoạn",
  vi="Viết những lập luận mạch lạc, kéo dài qua nhiều đoạn cần "
     "luyện tập.")
# Expenditure VI: chi tiêu, not ngân sách (budget).
V(2026, "de127", 6,
  vi="Phải thừa nhận rằng miễn học phí cho mọi sinh viên đòi hỏi "
     "chi tiêu công thường xuyên đáng kể.")
# On credit gloss: buy now pay later, not necessarily instalments.
V(2025, "de5", 7, gloss="mua chịu/trả sau",
  vi="Thay tủ lạnh bằng cách mua trả sau làm giảm tiền cho nhu "
     "cầu thiết yếu.")
V(2025, "de5", 6,
  vi="Mua chịu có thể gây áp lực tài chính.")

# Near-synonym field/heading class: antonym/contrast/related
# non-synonyms must not sit in the near_synonym field. Conditions
# name the contrast in Vietnamese so the third-phrase guard (which
# only allows term + near-synonym English) stays clean.
NEAR_FIX = [
    (2025, "de18", 12, "teacher-led online learning",
     "Cụm gần nghĩa nhấn giáo viên dẫn dắt việc học trực tuyến; "
     "tự truy cập Internet không người hướng dẫn là đối lập, "
     "không thay thế cho nhau."),
    (2026, "de44", 7, "considered purchase",
     "Cụm gần nghĩa nhấn món mua được cân nhắc trước; mua bốc "
     "đồng là trái nghĩa, không thay thế được."),
    (2026, "de46", 9, "prolonged frustration",
     "Cụm gần nghĩa nhấn sự bực bội kéo dài; chán tạm thời yếu "
     "hơn nhiều và không thay thế được."),
    (2026, "de47", 4, "passive listening",
     "Cụm gần nghĩa nhấn nghe thụ động; cách học chủ động, học "
     "sinh làm, trả lời và áp dụng, là đối lập."),
    (2026, "de110", 5, "recommendation algorithms",
     "Cụm gần nghĩa nhấn cơ chế đề xuất nội dung; nền tảng mạng "
     "xã hội là nơi chứa cơ chế đó, không thay thế cho nhau."),
    (2026, "de134", 9, "sponsored recommendations",
     "Cụm gần nghĩa nhấn giới thiệu được tài trợ; lời khuyên độc "
     "lập là đối lập vì không bị trả tiền."),
]
for year, de, idx1, near, cond in NEAR_FIX:
    V(year, de, idx1, near_synonym=near,
      near_synonym_conditions=cond)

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
for year, de, stance_id in sorted(rebuild_tab4):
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
