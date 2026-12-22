#!/usr/bin/env python3
"""Round-14 (audit round 8) BLOCKING data fixes.

Scope: 2025/2026 source + academic-v2 (tab1/tab2/slots/tab3/tab4/
position/label) only. No language-lab.js/index/docs, no commit.
Idempotent: exact-match edits are no-ops once applied; corpus rules
find nothing on re-run.

Run: python3 fix/round14_blocking.py && python3 fix/cloze_assembly.py \
  && python3 fix/round3_exercises.py && python3 fix/round3b_frames.py \
  && python3 fix/round7_vocab_hints.py && node fix/round8_js_academic.mjs \
  && python3 fix/round14_blocking.py && node fix/round13_check_fail.mjs \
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
# --- de60: tab1 rescope (non-aptitude only / added all); agree stance
#     must not shrink to "not compulsory" + forbidden support reason;
#     disagree tab4 phần lớn extent ---
tab1(2025, "de60", 0,
     en="Schools should not force children to learn a foreign "
        "language, it is argued, because some students do not have "
        "a natural ability for languages.",
     vi="Có ý kiến cho rằng trường học không nên ép trẻ học ngoại "
        "ngữ vì một số học sinh không có năng khiếu tự nhiên về "
        "ngôn ngữ.",
     note="Giữ force với children nói chung và lý do some students "
          "thiếu năng khiếu; không thu hẹp thành chỉ trẻ thiếu "
          "năng khiếu mới được miễn.")
tab1(2025, "de60", 1,
     en="Whether schools should compel children to learn a foreign "
        "language, given that some students lack a natural ability "
        "for languages, is a matter of debate.",
     vi="Việc trường học có nên bắt buộc trẻ học ngoại ngữ hay "
        "không, khi một số học sinh thiếu năng khiếu tự nhiên về "
        "ngôn ngữ, vẫn còn gây tranh luận.",
     note="Compel children giữ force; không thêm all và không đổi "
          "natural ability thành khó khăn chung.")
AG60 = {"agree"}
rebuild(2025, "de60", "disagree")
set_position(
    2025, "de60", "agree",
    pos="Tôi đồng ý rằng trường học không nên ép trẻ học ngoại ngữ "
        "vì một số học sinh không có năng khiếu tự nhiên về ngôn "
        "ngữ: ép buộc làm suy giảm tự tin của các em và biến môn "
        "học thành trải nghiệm thất bại lặp lại.",
    label="Đồng ý: không ép học ngoại ngữ vì thiếu năng khiếu",
    rebuild=True)
replace_matching(
    2025, "de60",
    "I agree that foreign-language study should not remain "
    "compulsory for every pupil: an inflexible requirement can "
    "damage some learners’ confidence, while schools may lack the "
    "differentiated support they need.",
    en="I agree that schools should not force children to learn a "
       "foreign language, because some students do not have a "
       "natural ability for languages and compulsion can damage "
       "their confidence.",
    vi="Tôi đồng ý rằng trường học không nên ép trẻ học ngoại ngữ, "
       "vì một số học sinh không có năng khiếu tự nhiên về ngôn "
       "ngữ và sự ép buộc có thể làm suy giảm tự tin của các em.",
    idea="Đồng ý không ép học ngoại ngữ vì một số học sinh thiếu "
         "năng khiếu tự nhiên",
    words=["should not force children", "natural ability for "
           "languages"],
    structure="I agree that schools should not force children to "
              "learn a foreign language, because [một số học sinh "
              "thiếu năng khiếu tự nhiên].",
    stances=AG60)
# agree body2: support-capacity reason is forbidden (new reason);
# replace with aptitude-based reason in every agree route copy
for old, en, vi, words in [
    ("Schools may also struggle to provide adequate support for "
     "students with learning difficulties in language subjects.",
     "For pupils without a natural ability for languages, being "
     "forced to keep up with faster classmates turns every lesson "
     "into evidence of failure.",
     "Với học sinh không có năng khiếu tự nhiên về ngôn ngữ, bị "
     "ép theo kịp bạn học nhanh hơn biến mỗi giờ học thành bằng "
     "chứng của sự thất bại.",
     ["without a natural ability", "evidence of failure"]),
    ("Language learning often requires repeated individual "
     "feedback on pronunciation, vocabulary and grammar, which is "
     "difficult in large mixed-ability classes.",
     "Aptitude differences show up in how quickly pupils pick up "
     "sounds, words and patterns, so the same compulsory pace "
     "rewards some children and punishes others.",
     "Khác biệt năng khiếu thể hiện ở tốc độ học sinh nắm âm, từ "
     "và mẫu câu, nên cùng một nhịp bắt buộc tưởng thưởng một số "
     "em và trừng phạt những em khác.",
     ["Aptitude differences", "same compulsory pace"]),
    ("Students with dyslexia or other learning difficulties may "
     "need adapted materials and more teacher time than schools "
     "can provide.",
     "A child who lacks that aptitude may practise as hard as a "
     "classmate yet still score far lower, through no lack of "
     "effort.",
     "Một em thiếu năng khiếu đó có thể luyện tập chăm chỉ như "
     "bạn cùng lớp mà vẫn đạt điểm thấp hơn nhiều, không phải vì "
     "thiếu cố gắng.",
     ["lacks that aptitude", "no lack of effort"]),
    ("When this support is unavailable, compulsory language study "
     "can become a persistent source of frustration rather than "
     "useful learning.",
     "Forcing such pupils to continue therefore teaches them to "
     "dread the subject rather than giving them a usable skill.",
     "Vì vậy, ép những học sinh như vậy tiếp tục học chỉ dạy các "
     "em sợ môn học thay vì cho các em một kỹ năng dùng được.",
     ["Forcing such pupils", "usable skill"]),
    ("For example, a school with a large mixed-ability class may "
     "be unable to provide a pupil with dyslexia with adapted "
     "materials and regular individual feedback.",
     "For example, a pupil with no ear for foreign sounds may "
     "fail every listening test despite daily practice, while a "
     "naturally gifted classmate passes with little revision.",
     "Ví dụ, một học sinh không có tai nghe âm ngoại ngữ có thể "
     "trượt mọi bài nghe dù luyện tập hằng ngày, trong khi bạn "
     "cùng lớp có năng khiếu tự nhiên đỗ mà ít phải ôn.",
     ["no ear for foreign sounds", "naturally gifted classmate"]),
]:
    replace_matching(2025, "de60", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(',')[0]} — cụm then chốt: "
                               f"{words[0]}.",
                     stances=AG60)
replace_matching(
    2025, "de60",
    "I favour allowing pupils some choice after a common "
    "foundation, because compulsion can undermine motivation and "
    "exceed schools’ capacity to support diverse learning needs.",
    en="Schools should therefore not force children to learn a "
       "foreign language: where some students lack a natural "
       "ability for languages, compulsion damages confidence "
       "without producing usable skill.",
    vi="Vì vậy, trường học không nên ép trẻ học ngoại ngữ: khi "
       "một số học sinh thiếu năng khiếu tự nhiên về ngôn ngữ, ép "
       "buộc làm hại tự tin mà không tạo ra kỹ năng dùng được.",
    words=["should therefore not force", "natural ability for "
           "languages"],
    structure="Schools should therefore not force children to "
              "learn a foreign language: [thiếu năng khiếu tự "
              "nhiên] damages confidence.",
    stances=AG60)
# agree alt assessment route also leans on support; keep aptitude
phrase_replace(
    2025, "de60",
    en_pairs=[("smaller optional language group",
               "subject that suits their abilities")],
    vi_pairs=[("nhóm ngoại ngữ tự chọn quy mô nhỏ",
               "môn học phù hợp với khả năng của mình")],
    stances=AG60)
# disagree: remove phần lớn extent (question asks agree/disagree)
phrase_replace(
    2025, "de60",
    en_pairs=[("However, I largely disagree that",
               "However, I disagree that")],
    vi_pairs=[("Tuy nhiên, tôi phần lớn không đồng ý rằng",
               "Tuy nhiên, tôi không đồng ý rằng")],
    stances={"disagree"})
rebuild(2025, "de60", "disagree")

# --- de44: tab4 meta giữ important/vital all stances; position
#     chủ yếu leisure soften (nothing more than) ---
phrase_replace(
    2025, "de44",
    en_pairs=[("Those who see sport as mainly entertainment argue "
               "that sport is essentially a pastime, no different "
               "from other forms of entertainment like music or "
               "cinema.",
               "Those who see sport as nothing more than a leisure "
               "activity argue that it is a pastime for some "
               "people, no different from other forms of "
               "entertainment like music or cinema."),
              ("While some argue that sport is essentially a "
               "pastime, I believe it has an important role in "
               "society",
               "While some argue that sport is nothing more than a "
               "leisure activity for some people, I believe it has "
               "an important role in society")],
    vi_pairs=[("Người coi thể thao chủ yếu là giải trí cho rằng thể "
               "thao thực chất là trò tiêu khiển, không khác gì các "
               "hình thức giải trí khác như âm nhạc hay điện ảnh.",
               "Người coi thể thao chỉ là hoạt động giải trí đối với "
               "một số người cho rằng nó là trò tiêu khiển, không "
               "khác gì các hình thức giải trí khác như âm nhạc hay "
               "điện ảnh."),
              ("Dù một số người cho rằng thể thao chủ yếu là trò "
               "tiêu khiển, tôi tin nó có vai trò quan trọng trong "
               "xã hội",
               "Dù một số người cho rằng thể thao chỉ là hoạt động "
               "giải trí đối với một số người, tôi tin nó có vai "
               "trò quan trọng trong xã hội")])
set_position(
    2025, "de44", "view_a_stronger",
    pos="Dù một số người cho rằng thể thao chỉ là hoạt động giải "
        "trí đối với một số người, tôi tin nó có vai trò quan "
        "trọng trong xã hội vì thúc đẩy sức khỏe thể chất, gắn kết "
        "xã hội và phát triển thanh thiếu niên.")
rebuild(2025, "de44")

# --- de34: tab4 ví dụ khớp S4 placeholder (+ meta idea) ---
idea_replace(
    2025, "de34", "Ví dụ bảo vệ cộng đồng khớp hệ quả S4",
    "Minh họa: Ví dụ, giam giữ người bị kết án vì nhiều vụ hành "
    "hung nghiêm trọng có thể ngăn các vụ tấn công tiếp theo vào "
    "cộng đồng trong thời gian thụ án")
rebuild(2025, "de34")

# --- de100: causes plural under-answered + broken chain step ---
set_position(
    2025, "de100", "default",
    pos="Chất lượng sống ở các thành phố lớn đang xấu đi vì dân số "
        "tăng nhanh hơn nhà ở và dịch vụ, đồng thời quy hoạch để "
        "việc làm tập trung và phụ thuộc ô tô; cải cách quy hoạch, "
        "đầu tư dịch vụ công và phát triển việc làm ngoài các "
        "thành phố lớn nhất có thể xử lý cả hai nguyên nhân.",
    rebuild=True)
for old, en, vi, words in [
    ("A major cause is population growth outpacing housing, "
     "infrastructure and service capacity in large cities.",
     "Two causes stand out: population growth outpacing housing "
     "and services, and planning that concentrates jobs in "
     "centres poorly served by public transport.",
     "Hai nguyên nhân nổi bật là dân số tăng nhanh hơn nhà ở và "
     "dịch vụ, cùng quy hoạch tập trung việc làm vào trung tâm "
     "mà giao thông công cộng phục vụ kém.",
     ["Two causes stand out", "concentrates jobs"]),
    ("People may move to major cities for work faster than "
     "housing, transport and local services can expand to meet "
     "the additional demand.",
     "People move to large cities for work faster than housing, "
     "transport and local services can expand, so rents rise and "
     "clinics, schools and buses become overcrowded.",
     "Người dân chuyển đến các thành phố lớn để tìm việc nhanh "
     "hơn tốc độ mở rộng nhà ở, giao thông và dịch vụ địa "
     "phương, nên tiền thuê tăng và phòng khám, trường học, xe "
     "buýt trở nên quá tải.",
     ["faster than housing", "rents rise"]),
    ("By exceeding the capacity of urban infrastructure, "
     "overpopulation leads to severe traffic congestion, housing "
     "shortages, and rising living costs.",
     "A second cause is car-dependent planning: homes are built "
     "far from workplaces while bus and rail networks lag behind, "
     "so daily journeys lengthen and congestion and air "
     "pollution worsen.",
     "Nguyên nhân thứ hai là quy hoạch phụ thuộc ô tô: nhà ở xây "
     "xa nơi làm việc trong khi mạng xe buýt và đường sắt tụt "
     "hậu, nên hành trình hằng ngày kéo dài và ùn tắc cùng ô "
     "nhiễm không khí xấu đi.",
     ["car-dependent planning", "daily journeys lengthen"]),
    ("Many urban residents face chronic stress, poor health, and "
     "a declining overall standard of living.",
     "Together, overcrowded housing, long commutes and stretched "
     "services leave many residents with chronic stress, poor "
     "health and a declining standard of living.",
     "Cùng nhau, nhà ở quá tải, đi lại dài và dịch vụ căng thẳng "
     "khiến nhiều cư dân bị căng thẳng mãn tính, sức khỏe kém và "
     "tiêu chuẩn sống suy giảm.",
     ["overcrowded housing", "long commutes"]),
    ("This essay argues that several pressures, including "
     "population growth outpacing housing and services, are "
     "reducing urban quality of life, and that planning reform, "
     "public-service investment and development beyond the "
     "largest cities can address them.",
     "This essay argues that quality of life in large cities is "
     "worsening because population growth outpaces housing and "
     "services while car-dependent planning lengthens journeys, "
     "and that planning reform, public-service investment and "
     "jobs beyond the largest cities can address both causes.",
     "Bài viết cho rằng chất lượng sống ở các thành phố lớn đang "
     "xấu đi vì dân số tăng nhanh hơn nhà ở và dịch vụ, đồng "
     "thời quy hoạch phụ thuộc ô tô kéo dài hành trình; cải cách "
     "quy hoạch, đầu tư dịch vụ công và việc làm ngoài các thành "
     "phố lớn nhất có thể xử lý cả hai nguyên nhân.",
     ["both causes", "car-dependent planning"]),
    ("Overall, developing opportunities beyond overloaded areas "
     "and investing in infrastructure and public services can "
     "address pressures from rapid population growth.",
     "Overall, large cities will become better places to live "
     "only if housing and services keep pace with population "
     "growth and planning cuts car-dependent journeys, supported "
     "by jobs and services beyond the largest cities.",
     "Nhìn chung, các thành phố lớn chỉ trở thành nơi sống tốt "
     "hơn khi nhà ở và dịch vụ theo kịp tăng dân số và quy hoạch "
     "cắt giảm hành trình phụ thuộc ô tô, cùng với việc làm và "
     "dịch vụ ngoài các thành phố lớn nhất.",
     ["keep pace with population growth", "car-dependent "
      "journeys"]),
]:
    replace_matching(2025, "de100", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(':')[0].split(',')[0]} — "
                               f"cụm then chốt: {words[0]}.")
phrase_replace(
    2025, "de100",
    en_pairs=[("overloaded megacities", "the largest cities"),
              ("relocation to a megacity less necessary",
               "relocation to a large city less necessary")],
    vi_pairs=[("siêu đô thị", "thành phố lớn")])

# --- de89: view_b selective bottleneck = integrated drift ---
VB89 = {"view_b_stronger"}
set_position(
    2025, "de89", "view_b_stronger",
    pos="Dù giao thông công cộng hợp với một số trung tâm đông "
        "đúc, tôi tin xây thêm đường là cách tốt nhất giảm ùn tắc "
        "nói chung, vì phần lớn chuyến đi và hàng hóa cần tới "
        "nhiều điểm đến dàn trải mà tuyến cố định không phục vụ "
        "được.",
    rebuild=True)
for old, en, vi, words in [
    ("While public transport suits dense city centres, I believe "
     "building more roads is generally the best way to reduce "
     "congestion, because road capacity serves commuters, freight "
     "and suburbs that buses and trains cannot readily reach.",
     "While public transport suits some dense centres, I believe "
     "building more roads is the best way to reduce congestion "
     "overall, because most journeys and freight go to dispersed "
     "destinations that fixed routes cannot serve.",
     "Dù giao thông công cộng hợp với một số trung tâm đông đúc, "
     "tôi tin xây thêm đường là cách tốt nhất giảm ùn tắc nói "
     "chung, vì phần lớn chuyến đi và hàng hóa tới những điểm đến "
     "dàn trải mà tuyến cố định không phục vụ được.",
     ["best way to reduce congestion overall", "dispersed "
      "destinations"]),
    ("I believe building more roads is generally the best way to "
     "reduce traffic congestion, particularly outside dense city "
     "centres.",
     "I believe building more roads is the best way to reduce "
     "traffic congestion, because road capacity serves the "
     "dispersed pattern of modern travel as a whole.",
     "Tôi tin xây thêm đường là cách tốt nhất giảm ùn tắc, vì "
     "năng lực đường bộ phục vụ mô hình đi lại dàn trải của đời "
     "sống hiện đại nói chung.",
     ["best way to reduce traffic congestion", "dispersed "
      "pattern"]),
    ("New roads, bridges, and bypasses can remove traffic "
     "bottlenecks and provide more direct routes for commuters "
     "and freight.",
     "New roads, bridges and bypasses add capacity across the "
     "whole network, giving commuters, deliveries and freight "
     "direct routes between the many places they actually travel.",
     "Đường mới, cầu và đường tránh bổ sung năng lực cho toàn "
     "mạng lưới, cho người đi lại, giao hàng và vận tải hàng hóa "
     "tuyến trực tiếp giữa nhiều nơi họ thực sự di chuyển.",
     ["capacity across the whole network", "direct routes"]),
    ("In rapidly growing suburbs, road construction may also be "
     "necessary because public transport cannot immediately serve "
     "every new residential area.",
     "Public transport, by contrast, runs on fixed routes and "
     "timetables, so it cannot match door-to-door trips to "
     "scattered homes, workplaces, schools and depots.",
     "Ngược lại, giao thông công cộng chạy theo tuyến và lịch cố "
     "định, nên không thể đáp ứng chuyến đi tận nơi tới nhà ở, "
     "nơi làm việc, trường học và kho bãi dàn trải.",
     ["fixed routes and timetables", "door-to-door trips"]),
    ("Targeted road investment can improve access and reduce "
     "journey times in specific locations.",
     "Extra road capacity therefore cuts journey times for the "
     "majority of trips, including the freight and service "
     "vehicles that keep cities supplied.",
     "Vì vậy, năng lực đường bộ bổ sung cắt giảm thời gian di "
     "chuyển cho phần lớn chuyến đi, gồm cả xe hàng và xe dịch "
     "vụ giữ cho thành phố được cung ứng.",
     ["majority of trips", "keep cities supplied"]),
    ("For example, a bypass around a crowded town centre can "
     "divert through-traffic away from local streets, reducing "
     "congestion where shoppers and buses compete for space.",
     "For example, a new ring road can carry commuters, lorries "
     "and delivery vans around a city in one movement, whereas "
     "no single bus or train line could serve all their "
     "different destinations.",
     "Ví dụ, một đường vành đai mới có thể đưa người đi lại, xe "
     "tải và xe giao hàng vòng quanh thành phố trong một luồng, "
     "trong khi không tuyến xe buýt hay tàu nào phục vụ được mọi "
     "điểm đến khác nhau của họ.",
     ["new ring road", "different destinations"]),
    ("On balance, building more roads is the best way to reduce "
     "traffic congestion where demand comes from commuters, "
     "freight and dispersed suburbs, even though public transport "
     "remains useful in dense centres.",
     "On balance, building more roads is the best way to reduce "
     "traffic congestion overall, because it serves dispersed "
     "journeys and freight that fixed public-transport routes "
     "cannot reach.",
     "Xét tổng thể, xây thêm đường là cách tốt nhất giảm ùn tắc "
     "nói chung, vì nó phục vụ những chuyến đi dàn trải và hàng "
     "hóa mà tuyến giao thông công cộng cố định không tới được.",
     ["best way to reduce traffic congestion overall",
      "dispersed journeys"]),
]:
    replace_matching(2025, "de89", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(',')[0]} — cụm then chốt: "
                               f"{words[0]}.",
                     stances=VB89)
for old, en, vi, words in [
    ("A targeted bypass can divert freight and through-traffic "
     "away from streets that also serve shops and homes.",
     "A wider road network can divert freight and through-traffic "
     "away from streets that also serve shops and homes, while "
     "still serving the many trips fixed routes miss.",
     "Mạng lưới đường rộng hơn có thể chuyển xe tải và xe đi xuyên "
     "qua khỏi đường phố phục vụ cả cửa hàng lẫn nhà dân, đồng "
     "thời vẫn phục vụ nhiều chuyến đi mà tuyến cố định bỏ sót.",
     ["wider road network", "fixed routes miss"]),
    ("Removing that specific bottleneck may improve safety and "
     "journey reliability where public transport cannot absorb "
     "commercial traffic.",
     "That network-wide capacity may improve safety and journey "
     "reliability for the commercial traffic public transport "
     "cannot absorb.",
     "Năng lực trên toàn mạng lưới ấy có thể cải thiện an toàn và "
     "độ ổn định hành trình cho vận tải hàng hóa mà vận tải công "
     "cộng không thể thay thế.",
     ["network-wide capacity", "journey reliability"]),
]:
    replace_matching(2025, "de89", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(',')[0]} — cụm then chốt: "
                               f"{words[0]}.",
                     stances={"view_b_stronger"})
rebuild(2025, "de89", "view_a_stronger", "integrated")

# --- de4: tab4 meta luận điểm; view_a conclusion safeguards
#     condition collapse ---
replace_matching(
    2025, "de4",
    "On balance, corporate sponsorship is valuable overall "
    "because the funding it provides for sports development "
    "outweighs its risks, provided that rules prevent commercial "
    "interests from undermining sporting integrity.",
    en="On balance, corporate sponsorship is good for the world "
       "of sport because the funding it provides for facilities, "
       "athlete development and competitions outweighs the risks "
       "to integrity.",
    vi="Xét tổng thể, tài trợ doanh nghiệp tốt cho thế giới thể "
       "thao vì nguồn tiền nó cung cấp cho cơ sở vật chất, phát "
       "triển vận động viên và giải đấu vượt trội hơn rủi ro đối "
       "với tính liêm chính.",
    words=["good for the world of sport", "outweighs the risks"],
    structure="On balance, corporate sponsorship is good for the "
              "world of sport because [nguồn tiền] outweighs the "
              "risks to integrity.",
    stances={"view_a_stronger"})
rebuild(2025, "de4")

# --- de32: tab4 fragment; mega-event example mismatch local ---
for old, en, vi, words, stances in [
    ("The Olympic Games and the FIFA World Cup rely heavily on "
     "sponsorship from major global brands.",
     "For example, a regional athletics league may rely on a "
     "large company's sponsorship to pay for venue hire, coaching "
     "and travel to away fixtures.",
     "Ví dụ, một giải điền kinh cấp vùng có thể dựa vào tài trợ "
     "của một công ty lớn để trả phí thuê địa điểm, huấn luyện "
     "và đi lại thi đấu sân khách.",
     ["regional athletics league", "venue hire"],
     {"largely_agree"}),
    ("Large companies promote their products at events such as "
     "the Olympic Games and the FIFA World Cup, and the fees they "
     "pay help fund those competitions.",
     "For example, a local football competition can use the fee "
     "a large company pays to promote its products on shirts and "
     "hoardings to cover referees, pitches and youth coaching.",
     "Ví dụ, một giải bóng đá địa phương có thể dùng khoản tiền "
     "một công ty lớn trả để quảng bá sản phẩm trên áo đấu và "
     "biển quảng cáo nhằm trang trải trọng tài, sân bãi và huấn "
     "luyện trẻ.",
     ["local football competition", "youth coaching"],
     {"largely_disagree"}),
]:
    replace_matching(2025, "de32", old, en=en, vi=vi, words=words,
                     structure=f"For example, [giải địa phương] — "
                               f"cụm then chốt: {words[0]}.",
                     stances=stances)
rebuild(2025, "de32")

# --- de71: tab4 truncated thay vì chỉ nhắm + non sequitur ---
idea_replace(
    2025, "de71",
    "Hệ quả: Chiến lược môi trường toàn diện nên giải quyết cả "
    "hai lĩnh vực giao thông thay vì chỉ nhắm",
    "Hệ quả: Chiến lược môi trường toàn diện nên giải quyết cả "
    "hai lĩnh vực giao thông thay vì chỉ nhắm vào một")
for old, en, vi, words in [
    ("When everyday journeys move to cleaner buses and trains, "
     "households may also spend less on fuel and car maintenance, "
     "leaving more money for other needs.",
     "Because everyday car journeys happen far more often than "
     "flights, cutting their emissions reduces the total that "
     "flight restrictions alone would leave untouched.",
     "Vì chuyến đi ô tô hằng ngày diễn ra thường xuyên hơn nhiều "
     "so với chuyến bay, cắt giảm phát thải của chúng giảm tổng "
     "lượng mà chỉ hạn chế bay sẽ bỏ sót.",
     ["far more often than flights", "leave untouched"]),
    ("Cleaner everyday travel may also encourage more people to "
     "walk or cycle for short trips, since quieter streets with "
     "less exhaust feel safer and more pleasant.",
     "Regulating cars therefore tackles emissions where most "
     "journeys actually occur, which a flight-only policy cannot "
     "do.",
     "Vì vậy, điều tiết ô tô xử lý phát thải ở nơi phần lớn hành "
     "trình thực sự diễn ra, điều chính sách chỉ nhắm vào bay "
     "không làm được.",
     ["where most journeys actually occur", "flight-only "
      "policy"]),
]:
    replace_matching(2025, "de71", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(',')[0]} — cụm then chốt: "
                               f"{words[0]}.")
rebuild(2025, "de71")

# --- de40: integrated position garbled negation ---
phrase_replace(
    2025, "de40",
    vi_pairs=[("Thư viện miễn phí hợp lý ở nơi cư dân không thể "
               "tiếp cận đáng tin cậy, có không gian học hay dịch "
               "vụ cộng đồng trực tuyến, nhưng cơ sở giống nhau ở "
               "mọi thị trấn là lãng phí nơi nhu cầu địa phương "
               "thấp.",
               "Thư viện miễn phí hợp lý ở nơi cư dân không thể "
               "tiếp cận đáng tin cậy thông tin, không gian học "
               "hay dịch vụ cộng đồng qua mạng, nhưng cơ sở giống "
               "nhau ở mọi thị trấn là lãng phí nơi nhu cầu địa "
               "phương thấp.")],
    stances={"integrated"})
set_position(
    2025, "de40", "integrated",
    pos="Thư viện miễn phí hợp lý ở nơi cư dân không thể tiếp cận "
        "đáng tin cậy thông tin, không gian học hay dịch vụ cộng "
        "đồng qua mạng, nhưng cơ sở giống nhau ở mọi thị trấn là "
        "lãng phí nơi nhu cầu địa phương thấp.")
rebuild(2025, "de40")

# --- Notes 2025 ---
# de8 P2 VI Đôi khi / drops parents
tab1(2025, "de8", 0,
     vi="Một số người cho rằng cha mẹ nên khuyến khích trẻ dành "
        "nhiều thời gian cho việc học hơn cho hoạt động thể chất.")
tab1(2025, "de8", 1,
     en="It is argued that parents should encourage children to "
        "devote more time to study than to physical activity.",
     vi="Có ý kiến cho rằng cha mẹ nên khuyến khích trẻ dành "
        "nhiều thời gian cho việc học hơn cho hoạt động thể chất.",
     note="Devote more time to...than giữ so sánh thời gian; giữ "
          "chủ thể parents encourage của đề.")
# de92 tab4 intro drops shop closure
rebuild(2025, "de92")
# de22 fragment (tab4 + idea cues)
rebuild(2025, "de22", "view_b_stronger", "integrated")
# de25/de26 paraphrase omits questions
tab1(2025, "de25", 0,
     en="Competition for university places is intensifying in "
        "many countries; this essay examines why this is "
        "happening and whether it is a positive or negative "
        "development.",
     vi="Ở nhiều quốc gia, cạnh tranh giành suất vào đại học đang "
        "gay gắt hơn; bài viết xét vì sao điều này xảy ra và liệu "
        "đây là xu hướng tích cực hay tiêu cực.",
     note="Giữ people và places at university, đồng thời giữ cả "
          "hai câu hỏi why và positive or negative.")
tab1(2025, "de25", 1,
     en="In many countries, more and more people are competing "
        "for university places, raising questions about the "
        "reasons for this trend and whether its effects are "
        "positive or negative.",
     vi="Ở nhiều quốc gia, ngày càng nhiều người cạnh tranh giành "
        "suất đại học, đặt ra câu hỏi về nguyên nhân của xu hướng "
        "này và liệu tác động của nó tích cực hay tiêu cực.",
     note="Competing for places giữ nguyên; câu hỏi nguyên nhân "
          "và phán quyết tích cực/tiêu cực đều phải có mặt.")
tab1(2025, "de26", 0,
     en="Animal and plant populations are falling in many "
        "countries; this essay examines why this is happening and "
        "what measures can be taken to address the problem.",
     vi="Quần thể động vật và thực vật đang suy giảm ở nhiều quốc "
        "gia; bài viết xét vì sao điều này xảy ra và những biện "
        "pháp nào có thể thực hiện để giải quyết vấn đề.",
     note="Giữ many countries và cả animal/plant, đồng thời giữ "
          "cả hai câu hỏi nguyên nhân và biện pháp.")
tab1(2025, "de26", 1,
     en="Animal and plant numbers are falling in many countries, "
        "raising questions about the causes of this decline and "
        "the measures that could address it.",
     vi="Số lượng động vật và thực vật đang giảm ở nhiều quốc "
        "gia, đặt ra câu hỏi về nguyên nhân của sự suy giảm này "
        "và các biện pháp có thể giải quyết nó.",
     note="Numbers are falling = populations are declining; giữ "
          "phạm vi many countries và cả hai nhiệm vụ của đề.")
# de53 concession unmarked (largely_disagree body1)
replace_matching(
    2025, "de53",
    "Critics argue that production growth based on pollution and "
    "overexploitation seriously damages ecosystems on which "
    "people depend.",
    en="Admittedly, production growth based on pollution and "
       "overexploitation seriously damages ecosystems on which "
       "people depend.",
    vi="Phải thừa nhận rằng mở rộng sản xuất dựa vào ô nhiễm và "
       "khai thác quá mức gây tổn hại nghiêm trọng tới hệ sinh "
       "thái mà con người phụ thuộc.",
    idea="Nhượng bộ: Mở rộng sản xuất dựa vào ô nhiễm và khai "
         "thác quá mức gây tổn hại nghiêm trọng tới hệ sinh thái",
    words=["Admittedly", "seriously damages ecosystems"],
    structure="Admittedly, [mở rộng sản xuất gây ô nhiễm] "
              "seriously damages ecosystems.",
    stances={"largely_disagree"})
replace_matching(
    2025, "de53",
    "Critics argue that economic growth, as currently practised, "
    "does more harm than good in the long term.",
    en="That damage is real, and growth as currently practised "
       "can do more harm than good in the long term.",
    vi="Tổn hại đó là có thật, và tăng trưởng như đang được thực "
       "hiện hiện nay có thể gây hại nhiều hơn lợi về lâu dài.",
    words=["That damage is real", "more harm than good"],
    structure="That damage is real, and [tăng trưởng hiện nay] "
              "can do more harm than good.",
    stances={"largely_disagree"})
rebuild(2025, "de53")

# =====================================================================
# 2026 BLOCKING
# =====================================================================
# --- de141: conditional outweigh evasion intro vs conclusion ---
set_position(
    2026, "de141", "advantages_outweigh",
    pos="Đúng là ngày không xe có thể gây bất tiện cho người dân "
        "và doanh nghiệp thực sự phụ thuộc phương tiện. Tuy nhiên, "
        "lợi ích lớn hơn bất lợi vì ngày không xe giảm ô nhiễm cục "
        "bộ, tiếng ồn và ùn tắc, đồng thời cho cư dân thấy đường "
        "phố vận hành thế nào khi ít giao thông hơn.",
    rebuild=True)
for old, en, vi, words in [
    ("It is true that vehicle-free days can inconvenience people "
     "and businesses that genuinely depend on vehicle access. "
     "However, I believe the advantages outweigh the "
     "disadvantages where essential access is protected and "
     "traffic outside the zone is monitored, because vehicle-free "
     "days then reduce local pollution, noise and congestion "
     "without simply shifting the burden elsewhere.",
     "It is true that vehicle-free days can inconvenience people "
     "and businesses that genuinely depend on vehicle access. "
     "However, I believe the advantages outweigh the "
     "disadvantages, because vehicle-free days reduce local "
     "pollution, noise and congestion and show residents how "
     "streets can function with less traffic.",
     "Đúng là ngày không xe có thể gây bất tiện cho người dân và "
     "doanh nghiệp thực sự phụ thuộc phương tiện. Tuy nhiên, tôi "
     "cho rằng lợi ích lớn hơn bất lợi, vì ngày không xe giảm ô "
     "nhiễm cục bộ, tiếng ồn và ùn tắc, đồng thời cho cư dân "
     "thấy đường phố có thể vận hành thế nào khi ít giao thông "
     "hơn.",
     ["advantages outweigh the disadvantages", "less traffic"]),
    ("Temporary restrictions give pedestrians, cyclists and "
     "public transport more space, while exemptions for disabled "
     "travellers and essential deliveries, plus monitoring of "
     "surrounding streets, protect the access that genuinely "
     "depends on vehicles.",
     "Temporary restrictions give pedestrians, cyclists and "
     "public transport more space, and the evidence gathered on "
     "the day shows which streets work better with less traffic.",
     "Hạn chế tạm thời dành thêm không gian cho người đi bộ, "
     "người đi xe đạp và giao thông công cộng, và bằng chứng thu "
     "được trong ngày cho thấy những phố nào vận hành tốt hơn khi "
     "ít giao thông hơn.",
     ["more space", "evidence gathered on the day"]),
    ("On balance, the advantages outweigh the disadvantages. A "
     "quieter centre that is easier to cross offers a direct "
     "gain, and evidence from the day can improve future "
     "transport decisions, provided essential access is protected "
     "and traffic outside the zone is monitored.",
     "On balance, the advantages outweigh the disadvantages. A "
     "quieter centre that is easier to cross offers a direct "
     "gain, and evidence from the day can improve future "
     "transport decisions.",
     "Xét chung, lợi ích lớn hơn bất lợi. Trung tâm yên tĩnh và "
     "dễ băng qua hơn mang lại lợi ích trực tiếp, và bằng chứng "
     "trong ngày có thể cải thiện quyết định giao thông sau này.",
     ["advantages outweigh the disadvantages", "direct gain"]),
]:
    replace_matching(2026, "de141", old, en=en, vi=vi, words=words,
                     structure=f"{en.split('.')[0]} — cụm then "
                               f"chốt: {words[0]}.",
                     stances={"advantages_outweigh"})

# --- de45/de58 integrated position meta bookkeeping ---
set_position(
    2026, "de45", "integrated",
    pos="Thư viện công vẫn đáng được đầu tư ở nơi chúng bảo đảm "
        "khả năng tiếp cận, không gian học tập và dịch vụ cộng "
        "đồng, nhưng quy mô cung cấp nên phản ánh nhu cầu địa "
        "phương thay vì áp dụng một mô hình giống nhau ở mọi nơi.")
set_position(
    2026, "de58", "integrated",
    pos="Bản điện tử hợp với tra cứu nhanh và mang theo nhiều tài "
        "liệu, còn sách in hợp với đọc sâu và bảo tồn lâu dài; hai "
        "định dạng bổ sung cho nhau thay vì một bên thay thế hoàn "
        "toàn bên kia.")
rebuild(2026, "de58", "integrated")
# de45 tab4 segment truncated trả sưởi (+ fragments)
rebuild(2026, "de45", "view_b_stronger", "integrated")
# de59 integrated tab4 intro truncated, view A missing
rebuild(2026, "de59", "integrated")
# de26 tab4 segment truncated subject/condition
rebuild(2026, "de26", "largely_disagree")
# de28 paraphrase VI bằng cấp narrowing
tab1(2026, "de28", 0,
     vi="Một số người cho rằng trường học nên ưu tiên chứng "
        "chỉ/trình độ nghề và kỹ năng việc làm cho thành công nghề "
        "nghiệp hơn các môn học thuật truyền thống.",
     note="Giữ focus more...rather than: ưu tiên tương đối, "
          "không bỏ hẳn môn học thuật; qualifications là chứng "
          "chỉ/trình độ nghề, không chỉ bằng cấp.")

# --- 2026 minors ---
# de133 tab4 quan điểm này ambiguous
rebuild(2026, "de133")
# de148 conclusion drops largely/scope
replace_matching(
    2026, "de148",
    "Advertising is primarily designed to stimulate demand, "
    "often for non-essential purchases, even though it also "
    "informs consumers and supports competition.",
    en="I largely agree that, in many consumer markets, the main "
       "purpose of advertising is to increase sales of products "
       "people do not really need, even though advertising also "
       "informs consumers and supports competition.",
    vi="Tôi phần lớn đồng ý rằng, ở nhiều thị trường tiêu dùng, "
       "mục đích chính của quảng cáo là tăng doanh số sản phẩm "
       "người ta không thực sự cần, dù quảng cáo cũng cung cấp "
       "thông tin và hỗ trợ cạnh tranh.",
    words=["largely agree", "main purpose of advertising"],
    structure="I largely agree that [mục đích chính của quảng "
              "cáo] is to increase sales of [sản phẩm không thực "
              "sự cần].",
    stances={"largely_agree"})
rebuild(2026, "de148", "largely_agree", "largely_disagree")
# de54 P2 some parkland narrowing
tab1(2026, "de54", 1,
     en="Public parks and open spaces are being converted into "
        "shared gardens for local residents to grow produce, "
        "raising the question of whether the benefits outweigh "
        "the drawbacks.",
     vi="Công viên công cộng và không gian mở đang được chuyển "
        "thành vườn chung để cư dân địa phương trồng nông sản, "
        "đặt ra câu hỏi lợi ích có vượt bất lợi hay không.",
     note="Giữ phạm vi public parks/open spaces của đề; không thu "
          "hẹp thành some parkland.")
# de34 renewables (alternative != renewable throughout)
phrase_replace(
    2026, "de34",
    en_pairs=[("because renewables can displace fossil generation",
               "because alternative energy such as solar and wind "
               "can displace fossil generation"),
              ("Renewable electricity reduces emissions",
               "Solar and wind electricity reduces emissions"),
              ("Domestic renewable output can meet",
               "Domestic solar and wind output can meet")],
    vi_pairs=[("vì năng lượng tái tạo có thể thay thế điện từ "
               "nhiên liệu hóa thạch",
               "vì năng lượng thay thế như điện mặt trời và điện "
               "gió có thể thay thế điện từ nhiên liệu hóa thạch"),
              ("Điện tái tạo giảm phát thải",
               "Điện mặt trời và điện gió giảm phát thải"),
              ("Điện tái tạo trong nước có thể đáp ứng",
               "Điện mặt trời và điện gió trong nước có thể đáp "
               "ứng")])
rebuild(2026, "de34", "positive")
# de68 pitfall nonexistent attach costs
pitfall(2026, "de68", 0,
        "Hoàn tiền đặt cọc là tiền được hoàn khi trả lại vật dụng, "
        "không phải chi phí gắn thêm; đừng mô tả deposit-return "
        "như một khoản phí phạt.")
# de37 pitfall garbled
pitfall(2026, "de37", 0,
        "Thêm main/primary vào responsibility hoặc mở rộng healthy "
        "diet thành health and lifestyle: cả hai đều đổi phạm vi "
        "của đề.")
# de23 near-identical paraphrases / pitfall fragment
tab1(2026, "de23", 1,
     en="Whether libraries still matter as places for information "
        "and books, or whether advanced computers have made them "
        "a waste of money and resources, is a matter of debate.",
     vi="Việc thư viện còn quan trọng với vai trò nơi chứa thông "
        "tin và sách hay máy tính tiên tiến đã khiến chúng thành "
        "lãng phí tiền và nguồn lực vẫn còn gây tranh luận.",
     note="Whether...or giữ hai phía; advanced computers là lý do "
          "phía B, money and resources giữ nguyên.")
pitfall(2026, "de23", 0,
        "Dùng this view mà không gọi tên quan điểm nhập nội dung "
        "hay quan điểm còn lại: người đọc không biết đang nói phía "
        "nào.")
# de102 can weaken cause
tab1(2026, "de102", 1,
     en="Because sports competitions cause emotional stress for "
        "young people, some argue that youth participation in "
        "competitions should be prohibited.",
     vi="Vì các cuộc thi thể thao gây căng thẳng tinh thần cho "
        "người trẻ, một số người lập luận rằng việc người trẻ tham "
        "gia thi đấu nên bị cấm.",
     note="Prohibited = banned; giữ quan hệ nhân quả cause của đề, "
          "không hạ thành can place pressure.")
# de113 intro2 cut
replace_matching(
    2026, "de113",
    "Although relocating some large employers can reduce pressure "
    "on major cities, I largely disagree because mass relocation "
    "to the countryside would not solve the underlying problems "
    "and could transfer congestion.",
    en="Although relocating some large employers can reduce "
       "pressure on major cities, I largely disagree because mass "
       "relocation to the countryside would not solve the "
       "underlying problems and could transfer congestion, "
       "housing demand and environmental damage to places with "
       "weaker infrastructure.",
    vi="Mặc dù di chuyển một số doanh nghiệp lớn có thể giảm áp "
       "lực lên thành phố lớn, tôi phần lớn không đồng ý vì di "
       "dời hàng loạt về nông thôn sẽ không giải quyết nguyên "
       "nhân gốc và có thể chuyển ùn tắc, nhu cầu nhà ở và thiệt "
       "hại môi trường sang nơi hạ tầng yếu hơn.",
    words=["mass relocation", "weaker infrastructure"],
    structure="Although [di chuyển một số doanh nghiệp], I "
              "largely disagree because mass relocation [chuyển "
              "ùn tắc, nhu cầu nhà, thiệt hại môi trường].",
    stances={"largely_disagree"})
rebuild(2026, "de113", "largely_disagree")
# de96 integrated ≈ view_b differentiate: no overall priority,
# sequence by irreversibility
set_position(
    2026, "de96", "integrated",
    pos="Không phía nào thắng tuyệt đối: áp lực rộng như khí hậu, "
        "ô nhiễm và mất sinh cảnh cần xử lý vì chạm nhiều loài "
        "cùng lúc, còn loài sắp tuyệt chủng cần bảo vệ trực tiếp "
        "ngay vì mất mát đó không đảo ngược được; thứ tự ưu tiên "
        "theo tính không thể đảo ngược và thời gian còn lại.",
    rebuild=True)
for old, en, vi, words in [
    ("Broader problems such as habitat loss, pollution and "
     "climate change are therefore more important overall, since "
     "addressing them protects many populations at once, although "
     "a species at immediate risk of extinction may also need "
     "direct protection before those wider measures take effect.",
     "Neither side wins outright: broader pressures must be "
     "tackled because they threaten many species at once, while "
     "a species facing imminent extinction needs direct "
     "protection now, since that loss cannot be reversed; "
     "priority follows irreversibility and the time left to act.",
     "Không phía nào thắng tuyệt đối: áp lực rộng phải được xử "
     "lý vì đe dọa nhiều loài cùng lúc, còn loài sắp tuyệt chủng "
     "cần bảo vệ trực tiếp ngay vì mất mát đó không đảo ngược "
     "được; ưu tiên theo tính không thể đảo ngược và thời gian "
     "còn lại để hành động.",
     ["Neither side wins outright", "cannot be reversed"]),
]:
    replace_matching(2026, "de96", old, en=en, vi=vi, words=words,
                     structure="Neither side wins outright: [áp lực "
                               "rộng] + [loài sắp tuyệt chủng]; "
                               "priority follows irreversibility.",
                     stances={"integrated"})
# integrated intro2 sync if it states overall priority
for stance, section, route, slot in all_records(2026, "de96",
                                                {"integrated"}):
    r = rec(2026, "de96", stance, section, route, slot)
    if slot == "intro2" and "more important overall" in r["en"]:
        set_rec(2026, "de96", stance, section, route, slot,
                en="Broader environmental pressures and the loss of "
                   "particular species both demand action: the "
                   "first threatens many species at once, while "
                   "the second can be irreversible, so priority "
                   "should follow how soon a loss becomes "
                   "permanent.",
                vi="Cả áp lực môi trường rộng lẫn mất đi một số "
                   "loài nhất định đều cần hành động: phía đầu đe "
                   "dọa nhiều loài cùng lúc, phía sau có thể không "
                   "đảo ngược được, nên ưu tiên theo mức độ sắp "
                   "thành mất mát vĩnh viễn.",
                words=["both demand action", "irreversible"],
                structure="[Áp lực rộng] and [mất loài] both demand "
                          "action; priority follows irreversibility.")

# =====================================================================
# ALT routes
# =====================================================================
# de58 (2025) completely b2s1 false which+toV formula: which
# responses ... have worked is a finite indirect question.
for stance, section, route, slot in all_records(
        2025, "de58", {"completely_agree"}):
    r = rec(2025, "de58", stance, section, route, slot)
    if slot == "b2s1" and "which + danh từ + to V" in r["structure"]:
        set_rec(2025, "de58", stance, section, route, slot,
                en=r["en"], vi=r["vi"],
                structure="Positive reporting can also help people "
                          "understand which [cách ứng phó] have "
                          "worked in practice — cụm then chốt: "
                          "Positive reporting.")
        bump("alt_de58_which_formula")
# 2026 de121 largely alt b1 detail broken structure
for stance, section, route, slot in all_records(
        2026, "de121", {"largely_disagree"}):
    r = rec(2026, "de121", stance, section, route, slot)
    if slot == "b1_six_a_detail" and "If, [Cụ thể hóa]" in \
            r["structure"]:
        set_rec(2026, "de121", stance, section, route, slot,
                en=r["en"], vi=r["vi"],
                structure="If [kết quả khác kỳ vọng], they can "
                          "repeat the trial while changing only one "
                          "setting — cụm then chốt: repeat the "
                          "trial.")
        bump("alt_de121_detail_structure")
    if slot == "b2_six_a_detail" and "chi tiết của nhánh" in \
            r["structure"]:
        set_rec(2026, "de121", stance, section, route, slot,
                en=r["en"], vi=r["vi"],
                structure="Pupils can mark [hai đoạn gợi động cơ "
                          "khác nhau] and use them to defend an "
                          "answer in a class discussion — cụm then "
                          "chốt: defend an answer in a class "
                          "discussion.")
        bump("alt_de121_detail_structure")
# de46 (2026) largely alt b1s2 idea truncated nhà
idea_replace(
    2026, "de46",
    "Cá nhân gặp khó khăn để đáp ứng nhu cầu cơ bản như nhà",
    "Lý do trực tiếp: Không có thu nhập, cá nhân khó đáp ứng nhu "
    "cầu cơ bản như nhà ở, thực phẩm và y tế")
idea_replace(
    2026, "de46",
    "Lý do trực tiếp: Cá nhân gặp khó khăn để đáp ứng nhu cầu cơ "
    "bản như nhà",
    "Lý do trực tiếp: Không có thu nhập, cá nhân khó đáp ứng nhu "
    "cầu cơ bản như nhà ở, thực phẩm và y tế")
# de113 (2025) completely alt tautology + rationed premise
for old, en, vi, words in [
    ("Promoting a healthy lifestyle while treatment is rationed "
     "cannot be more important than the state's duty to relieve "
     "present illness.",
     "People who are already ill need diagnosis and treatment "
     "now, so public money must first meet that present need "
     "before funding general lifestyle campaigns.",
     "Người đã bệnh cần chẩn đoán và điều trị ngay, nên tiền "
     "công phải đáp ứng nhu cầu hiện tại đó trước khi tài trợ "
     "chiến dịch lối sống chung.",
     ["already ill", "present need"]),
    ("Promoting a healthy lifestyle may be useful, but usefulness "
     "never makes it more important than relieving present "
     "illness.",
     "A campaign may help healthy people stay well, yet it does "
     "nothing for a patient whose operation is already overdue.",
     "Chiến dịch có thể giúp người khỏe duy trì sức khỏe, nhưng "
     "không giúp gì cho bệnh nhân mà ca phẫu thuật đã quá hạn.",
     ["already overdue", "stay well"]),
]:
    replace_matching(2025, "de113", old, en=en, vi=vi, words=words,
                     structure=f"{en.split(',')[0]} — cụm then "
                               f"chốt: {words[0]}.",
                     stances={"completely_disagree"})
# de91 (2026) default alt b2s1/b2s2 duplicate measure + title
# reason: alt b2s2 becomes the reason, not a repeated measure list
_r91 = rec(2026, "de91", "default", "body2",
           "editorial_2026_alternative", "b2s2")
if "relocate public institutions" in _r91["en"]:
    set_rec(2026, "de91", "default", "body2",
            "editorial_2026_alternative", "b2s2",
            en="Spreading jobs and services to regional towns "
               "reduces the need to move to the largest cities, "
               "while extra housing and transport where pressure "
               "already exists relieve the shortages current "
               "residents face.",
            vi="Phân tán việc làm và dịch vụ tới các đô thị vùng "
               "làm giảm nhu cầu chuyển đến các thành phố lớn "
               "nhất, trong khi thêm nhà ở và giao thông ở nơi đã "
               "quá tải giảm thiếu hụt cư dân hiện tại đang gặp.",
            idea="Lý do trực tiếp: Phân tán việc làm giảm nhu cầu "
                 "chuyển đến thành phố lớn nhất, thêm nhà ở và "
                 "giao thông giảm thiếu hụt hiện tại",
            words=["Spreading jobs and services", "shortages "
                   "current residents face"],
            structure="Spreading jobs and services to regional "
                      "towns reduces [nhu cầu chuyển đến thành phố "
                      "lớn], while [thêm nhà ở và giao thông] "
                      "relieve shortages.")
    bump("alt_de91_b2s2_reason")

# =====================================================================
# TAB2 exact 12 + minors
# =====================================================================
V(2025, "de17", 1,
  near_synonym_conditions="Amenities rộng hơn sports facilities, "
  "gồm cả tiện ích sinh hoạt xã hội; sports facilities là cơ sở "
  "dành cho thể thao.")
V(2025, "de17", 10, gloss="sự giám sát của công chúng",
  near_synonym_conditions="Government supervision là chính phủ "
  "quản lý trực tiếp; public oversight là công chúng giám sát "
  "cơ quan và quyết định công.",
)
_v = PROMPTS[(2025, "de17")]["tab2_vocabulary"][9]
if _v["example_vi"] != "Quyết định nơi cần cơ sở vật chất cần sự " \
        "giám sát của công chúng.":
    _v["example_vi"] = ("Quyết định nơi cần cơ sở vật chất cần sự "
                        "giám sát của công chúng.")
    bump("vocab_vi")
V(2025, "de27", 1,
  near_synonym_conditions="Unfavourable news coverage nhấn cách "
  "đưa tin bất lợi; negative news gồm cả nội dung tiêu cực lẫn "
  "sắc thái và cách lựa chọn tin.")
V(2025, "de65", 6, ipa_br="/ˌwelˈbiːɪŋ/")
V(2025, "de104", 12,
  en="A polished presentation can mask a lack of competence.",
  vi="Phần trình bày trau chuốt có thể che giấu sự thiếu năng "
     "lực thực hiện công việc.")
V(2026, "de50", 1, pos="adjective phrase")
V(2026, "de50", 3, ipa_br="/sɪˈvɪə ˈæksɪdənt/")
V(2026, "de69", 4, pos="adjective phrase",
  near_synonym_conditions="Much higher thông thường hơn; "
  "substantially higher trang trọng hơn và nhấn mức chênh lệch "
  "đáng kể.")
V(2026, "de105", 9, gloss="hình mẫu lý tưởng do thương mại tạo ra",
  en="Commercial ideals shape expectations about appearance.",
)
_v = PROMPTS[(2026, "de105")]["tab2_vocabulary"][8]
if _v["example_vi"] != "Hình mẫu lý tưởng do thương mại tạo ra " \
        "định hình kỳ vọng về ngoại hình.":
    _v["example_vi"] = ("Hình mẫu lý tưởng do thương mại tạo ra "
                        "định hình kỳ vọng về ngoại hình.")
    bump("vocab_vi")
V(2026, "de105", 10, gloss="giả định nơi làm việc")
_v = PROMPTS[(2026, "de105")]["tab2_vocabulary"][9]
if _v["example_vi"] != "Giả định nơi làm việc ảnh hưởng chi tiêu.":
    _v["example_vi"] = "Giả định nơi làm việc ảnh hưởng chi tiêu."
    bump("vocab_vi")
V(2026, "de134", 2,
  near_synonym_conditions="Advertising influence nhấn ảnh hưởng "
  "lên lựa chọn của người mua; the impact of advertising là tác "
  "động nói chung, không thay vào khung influence declines.")
V(2026, "de134", 8, ipa_br="/ˈɪnfluənsə ˈædvətaɪzɪŋ/")
# minors
V(2025, "de52", 3, gloss="bất lợi")
_v = PROMPTS[(2025, "de52")]["tab2_vocabulary"][2]
if _v["example_vi"] != "Bất lợi của nó có thể vượt lợi ích.":
    _v["example_vi"] = "Bất lợi của nó có thể vượt lợi ích."
    bump("vocab_vi")
V(2025, "de63", 11,
  en="When viewing time is of comparable duration, differences "
     "in content matter more.",
  vi="Khi thời lượng xem tương đương, khác biệt về nội dung "
     "quan trọng hơn.")
V(2026, "de98", 4,
  en="The everyday practice of local cooking can fade.",
  vi="Việc nấu món địa phương hằng ngày có thể mai một.")
V(2026, "de104", 2,
  en="Facilities for top athletes are highly specialised.",
  vi="Cơ sở cho vận động viên đỉnh cao có tính chuyên biệt cao.")
V(2026, "de147", 1,
  en="Negative news about threats and failures dominates many "
     "bulletins.",
  vi="Tin tiêu cực về mối đe dọa và thất bại chiếm ưu thế trong "
     "nhiều bản tin.")

# =====================================================================
# Corpus-wide rules
# =====================================================================
# Tab2 condition third-phrase: condition must compare term vs
# near_synonym only, not introduce a third phrase.
for year, de, idx1, cond in [
    (2025, "de10", 9,
     "Required electives gần nghĩa; compulsory electives nhấn "
     "sinh viên bắt buộc chọn một số môn trong danh sách."),
    (2025, "de23", 1,
     "Postpone having a first child cụ thể lần đầu; delay "
     "parenthood gồm cả việc lùi vai trò làm cha mẹ."),
    (2025, "de28", 1,
     "Time spent away from family nhấn thời lượng xa gia đình; "
     "time away from family là khoảng thời gian xa nhà nói "
     "chung."),
    (2025, "de45", 1,
     "Transport to school là việc di chuyển tới trường; school "
     "transport là dịch vụ đưa đón học sinh."),
    (2025, "de63", 1,
     "Time spent watching television nhấn thời lượng xem; "
     "television viewing time là thuật ngữ đo thời gian xem "
     "truyền hình."),
    (2025, "de106", 1,
     "Delayed parenthood là thuật ngữ danh từ; later parenthood "
     "nhấn làm cha mẹ ở tuổi muộn hơn."),
    (2025, "de109", 1,
     "Care for older people là cụm danh từ thay được; elderly "
     "care là dịch vụ chăm sóc người cao tuổi."),
    (2026, "de18", 5,
     "Influence of peers trung tính, có thể tích cực; peer "
     "influence là ảnh hưởng của bạn cùng trang lứa nói chung."),
    (2026, "de78", 1,
     "Learning a foreign language nhấn hành động học; foreign "
     "language learning là quá trình học ngoại ngữ nói chung."),
    (2026, "de138", 11,
     "Proper guidance nhấn hướng dẫn đúng đắn; careful guidance "
     "nhấn hướng dẫn cẩn thận, sát sao."),
    (2026, "de146", 1,
     "Looking for life beyond Earth rộng hơn other planets; "
     "searching for life on other planets cụ thể hành tinh "
     "khác."),
]:
    V(year, de, idx1, near_synonym_conditions=cond)

# Tab2 IPA/POS corpus: rhotic ər before space/slash (BrE citation
# form is non-rhotic), double primary stress in a single-token
# term, POS phrase head mismatch.
for prompt in ACAD["prompts"]:
    for v in prompt["tab2_vocabulary"]:
        ipa = re.sub(r"ər(?=[\s/])", "ə", v["ipa_br"])
        if " " not in v["term"].strip() and ipa.count("ˈ") > 1:
            ipa = ipa.replace("ˈ", "ˌ", 1)
        if ipa != v["ipa_br"]:
            v["ipa_br"] = ipa
            bump("vocab_ipa_corpus")
        term = v["term"].lower()
        if v["pos"] == "adverb phrase" and re.search(
                r"(better|higher|lower|available|compulsory|"
                r"necessary|important|effective)$", term):
            v["pos"] = "adjective phrase"
            bump("vocab_pos_corpus")
        if v["pos"] == "noun phrase" and re.match(
                r"^(free|able|willing|likely|ready|eager) to "
                r"[a-z]+$", term):
            v["pos"] = "adjective phrase"
            bump("vocab_pos_corpus")
    pair = prompt.get("topic_pair_correction") or {}
    for key in ("ipa_br", "near_synonym_ipa_br"):
        if pair.get(key):
            ipa = re.sub(r"ər(?=[\s/])", "ə", pair[key])
            if ipa != pair[key]:
                pair[key] = ipa
                bump("pair_ipa_corpus")

# Cue fragments: idea cue that is only an adjunct/subordinate
# prefix of the VI sentence (no main clause) becomes the full
# gist.
ADJUNCT = re.compile(
    r"^(Trong|Ở|Trên|Với|Đối với|Thay vì|Khi|Nếu|Sau|Trước|Do|"
    r"Nhờ|Giữa|Ngoài|Dưới|Theo|Bằng cách)\b")
for year in (2025, 2026):
    for de in SRC[year]:
        for stance, section, route, slot in all_records(year, de):
            r = rec(year, de, stance, section, route, slot)
            core = r["idea"].split(": ", 1)[-1].strip()
            vi = r["vi"].rstrip(".")
            if not vi.lower().startswith(core.lower()):
                continue
            if not vi[len(core):].startswith(","):
                continue
            bare = re.sub(r"^(Ví dụ|Chẳng hạn),\s*", "", core)
            if not ADJUNCT.match(bare) or "," in bare:
                continue
            if len(bare.split()) > 16:
                continue
            title = r["idea"].split(": ", 1)[0] \
                if ": " in r["idea"] else r.get("title", "Ý")
            new_idea = f"{title}: {vi}"
            if new_idea != r["idea"]:
                r["idea"] = new_idea
                touched.append((year, de, stance, section, route,
                                slot))
                bump("cue_fragment")

# Tab4 meta/truncated segments corpus-wide: rebuild the chain
# from full slot sentences for any stance carrying one.
TAB4_META = re.compile(
    r"khớp hệ quả|\bS[1-6]\b|giữ (important|vital)|không vital|"
    r"luận điểm Thân|quan điểm này:|Hai body|body trình bày|"
    r"kết luận (điều chỉnh|phân vai)|thay vì chỉ nhắm$|"
    r"phải trả sưởi$|ví dụ [^→]*khớp")
for prompt in ACAD["prompts"]:
    for sid, stance in prompt["stances"].items():
        if any(TAB4_META.search(seg)
               for chain in stance["tab4_argument_chain"]
               for seg in chain.split(" → ")):
            rebuild(prompt["year"], prompt["id"], sid)
            bump("tab4_meta_rebuild")


# Wh-frame labels: stored structure must not label adverbial
# where/when, prep+which relative, or noun-complement wh-clauses
# as indirect questions.
WH_STRUCTURE = [
    ("learning where [câu hỏi gián tiếp]",
     "learning where [mệnh đề bối cảnh]"),
    ("for which + danh từ [câu hỏi gián tiếp]",
     "for which [mệnh đề quan hệ bổ nghĩa]"),
    ("+ which [câu hỏi gián tiếp]",
     "+ which [mệnh đề phụ thuộc]"),
    ("about where + to V [câu hỏi gián tiếp rút gọn]",
     "about where + to V [cụm nơi chốn rút gọn]"),
    ("knowing when [câu hỏi gián tiếp]",
     "knowing when [mệnh đề phụ thuộc]"),
    ("about where [câu hỏi gián tiếp]",
     "about where [mệnh đề phụ thuộc]"),
    ("showing who [câu hỏi gián tiếp]",
     "showing who [mệnh đề phụ thuộc]"),
    ("under what + danh từ [câu hỏi gián tiếp]",
     "under what [mệnh đề phụ thuộc]"),
    ("about who [câu hỏi gián tiếp]",
     "about who [mệnh đề phụ thuộc]"),
    ("and whether [câu hỏi gián tiếp]",
     "and whether [mệnh đề phụ thuộc]"),
    ("on which + to V [câu hỏi gián tiếp rút gọn]",
     "on which + to V [mệnh đề quan hệ rút gọn]"),
    ("learning when [câu hỏi gián tiếp]",
     "learning when [mệnh đề thời gian/điều kiện]"),
    ("of who [câu hỏi gián tiếp]",
     "of who [mệnh đề phụ thuộc]"),
]
for year in (2025, 2026):
    for de in SRC[year]:
        for stance, section, route, slot in all_records(year, de):
            r = rec(year, de, stance, section, route, slot)
            new = r["structure"]
            for a, b in WH_STRUCTURE:
                new = new.replace(a, b)
            if new != r["structure"]:
                set_rec(year, de, stance, section, route, slot,
                        en=r["en"], vi=r["vi"], structure=new)
                bump("wh_structure")
# academic slots/tab3 carrying the same stored structure
for prompt in ACAD["prompts"]:
    for stance in prompt["stances"].values():
        for s in stance["slots"]:
            new = s["structure"]
            for a, b in WH_STRUCTURE:
                new = new.replace(a, b)
            if new != s["structure"]:
                s["structure"] = new
                bump("wh_structure_academic")
        for t in stance["tab3_sentence_structure"]:
            new = t["formula"]
            for a, b in WH_STRUCTURE:
                new = new.replace(a, b)
            if new != t["formula"]:
                t["formula"] = new
                bump("wh_structure_academic")


# Exact structures for sentences whose wh-anchor the frame
# derivation would mislabel as an indirect question.
WH_EXACT_STRUCTURE = {
    "The practical cost of compulsory art thus depends on how "
    "many hours schools reserve for it and which other lessons "
    "lose that time.":
        "[hệ quả trực tiếp của cơ chế đã nêu] + depends on [số "
        "giờ dành cho nghệ thuật và môn học mất thời gian] — cụm "
        "then chốt: practical cost of compulsory art.",
    "The technology gives that person more choice about where "
    "to work while making it easier for colleagues to contact "
    "them after hours.":
        "[chi tiết cụ thể hóa ý chung] + choice about [nơi làm "
        "việc] + while [cụm V-ing rút gọn đối chiếu/đồng thời] — "
        "cụm then chốt: after hours.",
    "A pupil may copy the steps of a worked example online "
    "without knowing when the method applies.":
        "[lý do bổ sung độc lập] + without [điều kiện thiếu vắng: "
        "chưa biết lúc phương pháp áp dụng được] — cụm then chốt: "
        "copy the steps.",
    "A name on an old document can make someone curious about "
    "where a relative went, and digitised records allow them to "
    "follow that lead from home.":
        "[trường hợp cụ thể minh họa luận điểm] + curious about "
        "[nơi người thân đã đến] — cụm then chốt: digitised "
        "records.",
    "The comparison would give visitors a clearer idea of which "
    "features reflect local conditions and which respond to "
    "needs that many communities share.":
        "[hệ quả trực tiếp của cơ chế đã nêu] + clearer idea of "
        "[đặc điểm địa phương và nhu cầu chung] — cụm then chốt: "
        "clearer idea.",
    "A museum might hold an object accompanied by "
    "correspondence showing who offered it for sale and under "
    "what terms.":
        "[trường hợp cụ thể minh họa luận điểm] + correspondence "
        "showing [người chào bán và điều khoản] — cụm then chốt: "
        "offered it for sale.",
    "Those records can be compared with evidence about who had "
    "the authority to transfer it and whether the seller had a "
    "meaningful choice.":
        "[chi tiết cụ thể hóa ý chung] + evidence about [thẩm "
        "quyền chuyển nhượng và lựa chọn của người bán] — cụm "
        "then chốt: authority to transfer.",
    "After a theft, investigators may be able to compare a "
    "dated recording with independent accounts of who was "
    "present.":
        "[trường hợp cụ thể minh họa luận điểm] + accounts of "
        "[người có mặt] — cụm then chốt: compare a dated "
        "recording.",
}
for year in (2025, 2026):
    for de in SRC[year]:
        for stance, section, route, slot in all_records(year, de):
            r = rec(year, de, stance, section, route, slot)
            new = WH_EXACT_STRUCTURE.get(r["en"])
            if new and new != r["structure"]:
                set_rec(year, de, stance, section, route, slot,
                        en=r["en"], vi=r["vi"], structure=new)
                bump("wh_exact_structure")
for prompt in ACAD["prompts"]:
    for stance in prompt["stances"].values():
        for s in stance["slots"]:
            new = WH_EXACT_STRUCTURE.get(s["en"])
            if new and new != s["structure"]:
                s["structure"] = new
                bump("wh_exact_academic")
        for t in stance["tab3_sentence_structure"]:
            new = WH_EXACT_STRUCTURE.get(t["example_en"])
            if new and new != t["formula"]:
                t["formula"] = new
                bump("wh_exact_academic")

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
