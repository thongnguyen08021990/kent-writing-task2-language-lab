#!/usr/bin/env python3
"""Round-17 (audit round 11) BLOCKING + minor data fixes.

Scope: 2025/2026 source + academic-v2 (tab1/tab2/slots/tab3/tab4/
position/label/route_labels) + handwriting.json (sync only; no
handwriting content change this round). No language-lab.js/index/
docs, no commit. check.js guards are edited separately to match.

2025 stance: de105 agree no-longer-needed (not as viewing
venues); de60 intro natural ability (no perceived lack); de42
tab4 meta/opportunity (ability through practice); de77 only
government action can solve (not authority/indispensable); de22
tab4 circular prison slots; de80 view_a normal-conditions
integrated qualifier out; de61 planned-break narrowing out;
de64 integrated need criterion; de47 major/outweigh intro;
de82 should-be-taught vs influence + they=schools; de51
becoming trend. Minors de21/de28/de58/de59/de88/de92.
2026: de38 heavy-use narrow; de75 teacher complex/safety
narrow; de87 law added in tab1/stance out. Minors de124/de55/
de53/de155/de37/de92/de20 local/de78 sometimes/de151 vi+tab4/
de13 paraphrase.
Tab2: de11 initiative gloss, de21 demanding, de28 transferable
+near, de75/de95 example_vi grammar; minors anticipate/
recognised/transmission/seasonal/cyber/unmet local/general
waste/on-site/compulsory; POS phrase labels corpus.
Tab3: de154 conclusion greater-than word order; de82 they
pronoun schools + frame view B phu out; de103 main
interest/benefit wording.
Alt minors: de135/de118 labels truncated, de73 structure
comma, de42/de73 meta structure, de97 feedback dangling.
Idempotent: exact-match edits are no-ops once applied; corpus
rules (POS phrase labels, IPA canonical, attestation, tab4
rebuilds) find nothing on re-run.

Run: python3 fix/round17_blocking.py && python3 fix/cloze_assembly.py \
  && python3 fix/round3_exercises.py && python3 fix/round3b_frames.py \
  && python3 fix/round7_vocab_hints.py \
  && python3 fix/round10_tab3_data.py \
  && python3 fix/round15_blocking.py \
  && python3 fix/round16_blocking.py \
  && python3 fix/round17_blocking.py && node check.js
(round15/16 restore guided assembly, attestation, POS/IPA
canonicalisation after cloze regeneration; round17 last so its
propositions/POS labels see final slot sentences. Round8
omitted: it can write lab-topics.js.)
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
# 2025 STANCE
# =====================================================================
# de105 agree: no longer needed, not merely as viewing venues.
phrase_replace(2025, "de105",
    en_pairs=[("will no longer be needed as public viewing venues",
               "will no longer be needed"),
              ("replace the need for public museums and art "
               "galleries as viewing venues",
               "replace public museums and art galleries"),
              ("maintaining costly public viewing venues",
               "maintaining public museums and art galleries")],
    vi_pairs=[("sẽ không còn cần thiết như địa điểm trưng bày "
               "công cộng", "sẽ không còn cần thiết"),
              ("thay thế nhu cầu về bảo tàng và phòng trưng bày "
               "nghệ thuật công cộng như địa điểm trưng bày",
               "thay thế bảo tàng và phòng trưng bày nghệ thuật "
               "công cộng"),
              ("duy trì địa điểm trưng bày công cộng tốn kém",
               "duy trì bảo tàng và phòng trưng bày nghệ thuật "
               "công cộng tốn kém")],
    stances={"agree"})
set_position(2025, "de105", "agree",
    pos="Tôi đồng ý rằng bảo tàng và phòng trưng bày nghệ thuật "
        "công cộng sẽ không còn cần thiết, vì triển lãm số có thể "
        "cung cấp truy cập rộng tới hiện vật lịch sử và tác phẩm "
        "nghệ thuật trong khi bản gốc được giữ ở cơ sở bảo quản "
        "chuyên môn.", rebuild=True)

# de60 intro: keep natural ability; no perceived-lack softening.
for _sid in ("agree", "disagree"):
    set_rec(2025, "de60", _sid, "intro", None, "intro1",
        en="Some people argue that schools should not force "
           "children to learn a foreign language because some "
           "students do not have a natural ability for languages.",
        vi="Một số người cho rằng trường học không nên ép trẻ học "
           "ngoại ngữ vì một số học sinh không có năng khiếu tự "
           "nhiên về ngôn ngữ.",
        idea="Diễn đạt lại đề: Một số người cho rằng trường học "
             "không nên ép trẻ học ngoại ngữ vì một số học sinh "
             "không có năng khiếu tự nhiên về ngôn ngữ",
        words=["force children", "natural ability for languages"])
phrase_replace(2025, "de60",
    en_pairs=[("perceived lack of aptitude is a reason to exclude "
               "them from foreign-language learning",
               "a lack of natural ability for languages is a reason "
               "to exclude them from foreign-language learning"),
              ("perceived lack of aptitude is sufficient reason to "
               "exclude pupils from language learning",
               "a lack of natural ability for languages is "
               "sufficient reason to exclude pupils from language "
               "learning"),
              ("merely because they are thought to lack aptitude",
               "merely because they lack a natural ability for "
               "languages")],
    vi_pairs=[("việc bị cho là thiếu năng khiếu là lý do để loại "
               "các em khỏi việc học ngoại ngữ",
               "việc thiếu năng khiếu tự nhiên về ngôn ngữ là lý do "
               "để loại các em khỏi việc học ngoại ngữ"),
              ("việc bị cho là thiếu năng khiếu là đủ để học sinh "
               "không học ngoại ngữ",
               "việc thiếu năng khiếu tự nhiên về ngôn ngữ là đủ để "
               "học sinh không học ngoại ngữ"),
              ("chỉ vì bị cho là thiếu năng khiếu",
               "chỉ vì thiếu năng khiếu tự nhiên về ngôn ngữ"),
              ("Không đồng ý loại học sinh vì bị cho là thiếu "
               "năng khiếu",
               "Không đồng ý loại học sinh vì thiếu năng khiếu tự "
               "nhiên về ngôn ngữ")],
    stances={"disagree"})
set_position(2025, "de60", "disagree",
    pos="Thiếu năng khiếu tự nhiên về ngôn ngữ không phải lý do "
        "loại học sinh khỏi ngoại ngữ; nên giữ môn này trong "
        "chương trình chung với cách dạy dễ tiếp cận, mục tiêu "
        "thực tế và hỗ trợ phù hợp.", rebuild=True)
rebuild(2025, "de60", "agree")

# de42 tab4 meta / opportunity: ability through practice, not
# provision of opportunities; rebuild tab4 (meta fragments out).
replace_matching(2025, "de42",
    "By providing art education in schools and community "
    "programmes, societies can nurture creative potential in all "
    "individuals.",
    en="Through guided practice, beginners can learn to control "
       "line, colour, rhythm and composition, so artistic skill "
       "grows with experience rather than depending only on an "
       "inborn gift.",
    vi="Qua luyện tập có hướng dẫn, người mới có thể học kiểm "
       "soát đường nét, màu sắc, nhịp điệu và bố cục, nên kỹ "
       "năng nghệ thuật tăng theo kinh nghiệm chứ không chỉ phụ "
       "thuộc vào năng khiếu bẩm sinh.",
    idea="Cơ chế: Luyện tập có hướng dẫn giúp người mới kiểm "
         "soát kỹ thuật, nên kỹ năng tăng theo kinh nghiệm",
    words=["guided practice", "artistic skill grows"])
replace_matching(2025, "de42",
    "More people can experience the joy and personal growth that "
    "artistic expression brings, regardless of becoming famous.",
    en="As technique improves, learners can express ideas more "
       "deliberately and judge their own work against what they "
       "intended to create.",
    vi="Khi kỹ thuật cải thiện, người học có thể biểu đạt ý "
       "tưởng có chủ đích hơn và tự đánh giá tác phẩm so với "
       "điều mình định sáng tạo.",
    idea="Hệ quả: Kỹ thuật cải thiện giúp biểu đạt có chủ đích "
         "và tự đánh giá tác phẩm",
    words=["technique improves", "express ideas"])
replace_matching(2025, "de42",
    "For example, a retired shop worker who joins a free weekend "
    "painting class at a community centre may exhibit her work "
    "at a local fair for the first time.",
    en="For example, a retired shop worker who practises "
       "painting every weekend can gradually learn to mix "
       "colours and compose a scene that she could not have "
       "created at the start.",
    vi="Ví dụ, một nhân viên bán hàng đã nghỉ hưu luyện vẽ mỗi "
       "cuối tuần có thể dần học pha màu và bố cục một cảnh mà "
       "lúc đầu bà chưa thể sáng tạo.",
    idea="Minh họa: Luyện vẽ đều đặn giúp người mới dần pha màu "
         "và bố cục cảnh",
    words=["practises painting", "mix colours"])
phrase_replace(2025, "de42",
    en_pairs=[("through education, practice, and access to "
               "creative opportunities",
               "through education, practice and feedback"),
              ("access to artistic expression, which teaching can "
               "broaden",
               "the ability to create art, which teaching and "
               "practice can develop")],
    vi_pairs=[("nhờ giáo dục, luyện tập và cơ hội sáng tạo",
               "nhờ giáo dục, luyện tập và phản hồi"),
              ("quyền tiếp cận hoạt động biểu đạt nghệ thuật, vốn "
               "có thể mở rộng nhờ giảng dạy",
               "khả năng sáng tạo nghệ thuật, vốn có thể phát "
               "triển nhờ giảng dạy và luyện tập")])
for _sid in SRC[2025]["de42"]["stances"]:
    for _sec in ("body1", "body2"):
        for _route, _lab in list(SRC[2025]["de42"]["stances"]
                [_sid].get("route_labels", {}).get(_sec, {}).items()):
            if "luận điểm khả năng" in _lab or "nuôi dưỡng tiềm" in _lab:
                route_label(2025, "de42", _sid, _sec, _route,
                    "Chính — luyện tập có hướng dẫn giúp người mới "
                    "kiểm soát kỹ thuật và phát triển khả năng "
                    "sáng tạo")
    rebuild(2025, "de42", _sid)

# de77 only government: authority/indispensable is not solving.
replace_matching(2025, "de77",
    "While private firms can build many of the homes, I largely "
    "agree that only governments have the authority to set "
    "land-use rules, fund infrastructure and require affordable "
    "housing across a whole city.",
    en="While private firms can build many of the homes, I "
       "largely agree that only government action can solve the "
       "housing shortage, because only government can set "
       "land-use rules, fund infrastructure and require "
       "affordable housing across a whole city.",
    vi="Dù doanh nghiệp tư nhân có thể xây nhiều căn nhà, tôi "
       "phần lớn đồng ý rằng chỉ hành động của chính phủ mới "
       "giải quyết được thiếu nhà, vì chỉ chính phủ mới có thể "
       "đặt quy định sử dụng đất, tài trợ hạ tầng và yêu cầu nhà "
       "giá phải chăng trên toàn thành phố.",
    idea="Lập trường của bài: Chỉ hành động của chính phủ mới "
         "giải quyết được thiếu nhà",
    words=["only government action can solve",
           "affordable housing"],
    stances={"largely_agree"})
replace_matching(2025, "de77",
    "I largely agree that government intervention is "
    "indispensable for tackling city-wide housing shortages, "
    "while treating private construction as part of "
    "implementation rather than something the state must "
    "replace entirely.",
    en="I largely agree that only government action can solve "
       "city housing shortages: private firms may build homes, "
       "but without government land, infrastructure and "
       "affordability rules their building alone will not solve "
       "the shortage.",
    vi="Tôi phần lớn đồng ý rằng chỉ hành động của chính phủ "
       "mới giải quyết được thiếu nhà đô thị: doanh nghiệp tư "
       "nhân có thể xây nhà, nhưng thiếu đất, hạ tầng và quy "
       "định giá phải chăng của chính phủ thì việc xây dựng của "
       "họ tự nó sẽ không giải quyết được thiếu nhà.",
    idea="Khép lập luận: Chỉ hành động của chính phủ mới giải "
         "quyết được thiếu nhà đô thị",
    words=["only government action can solve",
           "affordability rules"],
    stances={"largely_agree"})
set_position(2025, "de77", "largely_agree",
    pos="Dù doanh nghiệp tư nhân có thể xây nhiều căn nhà, tôi "
        "phần lớn đồng ý rằng chỉ hành động của chính phủ mới "
        "giải quyết được thiếu nhà, vì chỉ chính phủ mới có thể "
        "đặt quy định sử dụng đất, tài trợ hạ tầng và yêu cầu nhà "
        "giá phải chăng trên toàn thành phố.", rebuild=True)

# de22 tab4 circular prison: duplicate incapacitation/consequence
# slots get a distinct mechanism; rebuild tab4 from slots.
replace_matching(2025, "de22",
    "While serious offenders are incarcerated, they are unable "
    "to harm the public outside prison, and substantial "
    "sentences can reassure victims that grave offences carry "
    "real consequences.",
    en="A custodial sentence also gives authorities time to "
       "assess an offender's risk and plan supervised release, "
       "rather than returning a dangerous person to the "
       "community with no controls in place.",
    vi="Án giam giữ còn cho cơ quan chức năng thời gian đánh "
       "giá nguy cơ của người phạm tội và lên kế hoạch thả có "
       "giám sát, thay vì đưa người nguy hiểm trở lại cộng đồng "
       "mà không có biện pháp kiểm soát nào.",
    idea="Hệ quả: Án giam giữ cho thời gian đánh giá nguy cơ "
         "và lên kế hoạch thả có giám sát",
    words=["assess an offender's risk", "supervised release"])
replace_matching(2025, "de22",
    "Victims of repeated theft or fraud gain the same "
    "reassurance as victims of violence: the offender is "
    "removed, and the sentence marks the cumulative harm of the "
    "repeat offences.",
    en="Treating repeated theft or fraud as a minor matter, by "
       "contrast, would leave victims to absorb the cumulative "
       "loss while the same offender remained free to target "
       "them again.",
    vi="Ngược lại, coi trộm cắp hoặc lừa đảo lặp lại là chuyện "
       "nhỏ sẽ khiến nạn nhân phải chịu tổn thất tích lũy trong "
       "khi cùng một người phạm tội vẫn tự do nhắm vào họ lần "
       "nữa.",
    idea="Hệ quả: Coi tội lặp lại là chuyện nhỏ khiến nạn nhân "
         "chịu tổn thất tích lũy",
    words=["cumulative loss", "target them again"],
    stances={"view_a_stronger"})
for _sid in SRC[2025]["de22"]["stances"]:
    rebuild(2025, "de22", _sid)

# de80 view_a: normal-conditions qualifier makes it integrated.
phrase_replace(2025, "de80",
    en_pairs=[("oppose rigid government quotas on normal "
               "household and farm use",
               "oppose strict government control of how people "
               "use fresh water"),
              ("retain the right to decide how they use fresh "
               "water in normal conditions, with voluntary "
               "conservation preferred to strict government "
               "control of everyday use",
               "retain the right to use fresh water as they "
               "like, with voluntary conservation preferred to "
               "strict government control"),
              ("I favour household choice under normal supply "
               "conditions because",
               "I favour people's right to use fresh water as "
               "they like because")],
    vi_pairs=[("phản đối hạn mức cứng của chính phủ với dùng hộ "
               "gia đình và nông trại thông thường",
               "phản đối chính phủ kiểm soát nghiêm cách người "
               "dân dùng nước ngọt"),
              ("giữ quyền quyết định cách dùng nước ngọt trong "
               "điều kiện bình thường, với tiết kiệm tự nguyện "
               "được ưu tiên hơn kiểm soát nghiêm của chính phủ "
               "đối với dùng hằng ngày",
               "giữ quyền dùng nước ngọt theo ý mình, với tiết "
               "kiệm tự nguyện được ưu tiên hơn kiểm soát nghiêm "
               "của chính phủ"),
              ("tôi ưu tiên quyền quyết định của hộ gia đình "
               "trong điều kiện nguồn cung bình thường",
               "tôi ưu tiên quyền dùng nước ngọt theo ý mình của "
               "người dân")],
    stances={"view_a_stronger"})
set_position(2025, "de80", "view_a_stronger",
    pos="Dù kiểm soát nghiêm có thể ngăn một phần lãng phí, tôi "
        "coi trọng hơn quyền của người dân dùng nước ngọt theo ý "
        "mình, và phản đối chính phủ kiểm soát nghiêm cách người "
        "dân dùng nước ngọt.", rebuild=True)

# de61 planned break: largely agree must defend unemployment,
# not a financed, time-limited, job-seeking break.
replace_matching(2025, "de61",
    "While I acknowledge that employment provides income and "
    "opportunities, I largely agree that a planned period "
    "without work can be preferable to persistent job "
    "dissatisfaction, provided the worker can cover essential "
    "costs and actively seek an alternative.",
    en="While I acknowledge that employment provides income and "
       "opportunities, I largely agree that being unemployed is "
       "better than having a job one does not enjoy, because "
       "persistent dissatisfaction damages health, motivation "
       "and life outside work.",
    vi="Dù thừa nhận việc làm mang lại thu nhập và cơ hội, tôi "
       "phần lớn đồng ý rằng thất nghiệp tốt hơn có một công "
       "việc mình không thích, vì bất mãn kéo dài gây hại sức "
       "khỏe, động lực và đời sống ngoài công việc.",
    idea="Lập trường của bài: Thất nghiệp tốt hơn công việc "
         "mình không thích",
    words=["being unemployed is better", "does not enjoy"],
    stances={"largely_agree"})
replace_matching(2025, "de61",
    "I largely favour a planned break over continuing "
    "persistently unsatisfying work, provided essential costs "
    "are covered and alternatives are actively pursued; "
    "indefinite unemployment is not the solution I propose.",
    en="On balance, being unemployed is better than staying in "
       "a job one does not enjoy: lost income is a real cost, "
       "but persistent dissatisfaction harms health, motivation "
       "and relationships every day the job continues.",
    vi="Xét tổng thể, thất nghiệp tốt hơn ở lại một công việc "
       "mình không thích: mất thu nhập là chi phí thật, nhưng "
       "bất mãn kéo dài gây hại sức khỏe, động lực và các mối "
       "quan hệ mỗi ngày công việc còn tiếp diễn.",
    idea="Khép lập luận: Thất nghiệp tốt hơn ở lại công việc "
         "mình không thích",
    words=["being unemployed is better", "does not enjoy"],
    stances={"largely_agree"})
set_position(2025, "de61", "largely_agree",
    pos="Tôi phần lớn đồng ý rằng thất nghiệp tốt hơn có một "
        "công việc mình không thích, vì bất mãn kéo dài gây hại "
        "sức khỏe, động lực và đời sống ngoài công việc.",
    label="Phần lớn đồng ý: thất nghiệp tốt hơn việc không "
          "thích", rebuild=True)

# de64 need criterion: integrated allocates by severity of
# need, not a reserved share plus effectiveness/nationality.
replace_matching(2025, "de64",
    "Charities may reserve some resources for urgent needs in "
    "their own communities, but how serious a need is and how "
    "far aid can actually help should matter more than "
    "nationality when allocating the rest of their aid.",
    en="Charitable aid should be allocated by one criterion: "
       "how great and urgent the need is, wherever the people "
       "in need live; nationality should not decide who is "
       "helped first.",
    vi="Viện trợ từ thiện nên được phân bổ theo một tiêu chí "
       "duy nhất: nhu cầu lớn và cấp bách đến đâu, dù người cần "
       "giúp sống ở đâu; quốc tịch không nên quyết định ai được "
       "giúp trước.",
    idea="Lập trường của bài: Phân bổ viện trợ theo mức độ lớn "
         "và cấp bách của nhu cầu, không theo quốc tịch",
    words=["one criterion", "how great and urgent the need is"],
    stances={"integrated"})
replace_matching(2025, "de64",
    "Charitable resources should be allocated mainly according "
    "to how severe and urgent the need is, while still "
    "allowing some provision for urgent problems in donors' "
    "own communities.",
    en="Charitable resources should therefore go first to "
       "people in the greatest need, regardless of where they "
       "live, because severity of need is the criterion that "
       "makes aid charitable.",
    vi="Vì vậy, nguồn lực từ thiện nên đến trước với người có "
       "nhu cầu lớn nhất, bất kể họ sống ở đâu, vì mức độ nghiêm "
       "trọng của nhu cầu là tiêu chí làm cho viện trợ mang "
       "tính từ thiện.",
    idea="Khép lập luận: Nguồn lực đến trước với người có nhu "
         "cầu lớn nhất, bất kể nơi sống",
    words=["greatest need", "regardless of where they live"],
    stances={"integrated"})
set_position(2025, "de64", "integrated",
    pos="Viện trợ từ thiện nên được phân bổ theo một tiêu chí "
        "duy nhất: nhu cầu lớn và cấp bách đến đâu, dù người cần "
        "giúp sống ở đâu; quốc tịch không nên quyết định ai được "
        "giúp trước.", rebuild=True)
# view_b intro2 VI dropped only-own-country.
phrase_replace(2025, "de64",
    vi_pairs=[("Dù một số người cho rằng từ thiện nên bắt đầu "
               "từ cộng đồng của mình trước, giải quyết nhu cầu "
               "cấp thiết của cộng đồng đó",
               "Dù một số người cho rằng tổ chức từ thiện chỉ nên "
               "giúp người trong nước mình, giải quyết nhu cầu "
               "cấp thiết của cộng đồng đó thay vì gửi viện trợ "
               "ra nước ngoài")],
    stances={"view_b_stronger"})

# de47 major/outweigh intro: intro restates benefits vs
# negative effects, no major, no outweigh verdict.
for _sid in SRC[2025]["de47"]["stances"]:
    set_rec(2025, "de47", _sid, "intro", None, "intro1",
        en="Hosting an international sporting event is seen by "
           "some as beneficial for a country, while others "
           "think it can have negative effects.",
        vi="Một số người cho rằng đăng cai một sự kiện thể thao "
           "quốc tế mang lại lợi ích cho một nước, trong khi "
           "người khác cho rằng nó có thể gây tác động tiêu cực.",
        idea="Diễn đạt lại đề: Đăng cai sự kiện thể thao quốc "
             "tế có lợi ích, nhưng cũng có thể gây tác động tiêu "
             "cực",
        words=["international sporting event", "negative effects"])
phrase_replace(2025, "de47",
    en_pairs=[("hosting costs often outweigh the benefits, "
               "especially for developing countries",
               "hosting can have serious negative effects"),
              ("the costs of hosting major sporting events often "
               "outweigh the benefits, particularly for "
               "developing countries",
               "the negative effects of hosting an international "
               "sporting event are more significant than its "
               "benefits")],
    vi_pairs=[("chi phí đăng cai thường vượt lợi ích, nhất là "
               "với các nước đang phát triển",
               "đăng cai có thể gây tác động tiêu cực nghiêm "
               "trọng"),
              ("chi phí đăng cai các sự kiện thể thao lớn thường "
               "vượt lợi ích, đặc biệt với các nước đang phát "
               "triển",
               "tác động tiêu cực của việc đăng cai một sự kiện "
               "thể thao quốc tế đáng kể hơn lợi ích của nó")])
for _sid in SRC[2025]["de47"]["stances"]:
    rebuild(2025, "de47", _sid)

# de82 should be taught vs influence (view_b) + they=schools.
replace_matching(2025, "de82",
    "Although families model everyday waste habits, I believe "
    "children should be taught recycling and waste avoidance "
    "at school because they can provide organised lessons to "
    "children from a wide range of backgrounds, reinforced by "
    "practice at home.",
    en="Although families model everyday waste habits, I "
       "believe children should be taught recycling and waste "
       "avoidance at school because schools can provide "
       "organised lessons to children from a wide range of "
       "backgrounds, reinforced by practice at home.",
    vi="Dù gia đình làm gương qua thói quen xử lý rác hằng "
       "ngày, tôi tin trẻ nên được dạy tái chế và tránh lãng "
       "phí ở trường vì trường học có thể tổ chức bài học có hệ "
       "thống cho trẻ từ nhiều hoàn cảnh, được củng cố bằng thực "
       "hành ở nhà.",
    idea="Lập trường của bài: Trẻ nên được dạy tái chế và tránh "
         "lãng phí ở trường vì trường học tổ chức bài học có hệ "
         "thống",
    words=["should be taught", "schools can provide"],
    structure="Although [gia đình làm gương], I believe "
              "children should be taught [tái chế và tránh lãng "
              "phí] at school because schools can provide "
              "[bài học có hệ thống], reinforced by [thực hành "
              "ở nhà].",
    stances={"view_a_stronger"})
replace_matching(2025, "de82",
    "While some argue that schools should lead through "
    "organised lessons for children from varied backgrounds, I "
    "believe families have greater influence over waste habits "
    "because children observe and practise them daily at home.",
    en="While some argue that children should be taught "
       "recycling at school through organised lessons, I "
       "believe children should be taught this at home because "
       "they observe and practise waste habits daily with their "
       "families.",
    vi="Dù một số người cho rằng trẻ nên được dạy tái chế ở "
       "trường qua bài học có hệ thống, tôi tin trẻ nên được dạy "
       "điều này ở nhà vì các em quan sát và thực hành thói quen "
       "xử lý rác hằng ngày cùng gia đình.",
    idea="Lập trường của bài: Trẻ nên được dạy tái chế và tránh "
         "lãng phí ở nhà",
    words=["should be taught this at home", "practise"],
    stances={"view_b_stronger"})
replace_matching(2025, "de82",
    "On balance, families have greater influence over waste "
    "habits because children observe and practise these choices "
    "daily at home.",
    en="On balance, children should be taught recycling and "
       "waste avoidance at home, where they observe and "
       "practise these choices daily.",
    vi="Xét tổng thể, trẻ nên được dạy tái chế và tránh lãng "
       "phí ở nhà, nơi các em quan sát và thực hành những lựa "
       "chọn này hằng ngày.",
    idea="Khép lập luận: Trẻ nên được dạy tái chế và tránh lãng "
         "phí ở nhà",
    words=["should be taught", "at home"],
    stances={"view_b_stronger"})
replace_matching(2025, "de82",
    "I regard parents as early and influential guides to "
    "children's everyday waste habits.",
    en="I believe children should be taught recycling and "
       "waste avoidance at home, where parents guide their "
       "everyday waste habits.",
    vi="Tôi tin trẻ nên được dạy tái chế và tránh lãng phí ở "
       "nhà, nơi cha mẹ hướng dẫn thói quen xử lý rác hằng ngày "
       "của các em.",
    idea="Luận điểm chính: Trẻ nên được dạy tái chế và tránh "
         "lãng phí ở nhà",
    words=["should be taught", "at home"],
    stances={"view_b_stronger"})
set_position(2025, "de82", "view_b_stronger",
    pos="Dù một số người cho rằng trẻ nên được dạy tái chế ở "
        "trường qua bài học có hệ thống, tôi tin trẻ nên được "
        "dạy điều này ở nhà vì các em quan sát và thực hành thói "
        "quen xử lý rác hằng ngày cùng gia đình.", rebuild=True)
rebuild(2025, "de82", "view_a_stronger")

# de51 becoming trend: intro1 keeps becoming more common.
set_rec(2025, "de51", "default", "intro", None, "intro1",
    en="Advertisements are becoming increasingly common in "
       "everyday life.",
    vi="Quảng cáo đang ngày càng phổ biến trong đời sống hằng "
       "ngày.",
    idea="Diễn đạt lại đề: Quảng cáo đang ngày càng phổ biến "
         "trong đời sống hằng ngày",
    words=["becoming increasingly common", "everyday life"])
phrase_replace(2025, "de51",
    en_pairs=[("Overall, advertising is largely a positive "
               "development",
               "Overall, advertisements becoming more common is "
               "largely a positive development")],
    vi_pairs=[("Nhìn chung, quảng cáo phần lớn là diễn biến "
               "tích cực",
               "Nhìn chung, quảng cáo ngày càng phổ biến phần "
               "lớn là diễn biến tích cực")],
    stances={"default"})
rebuild(2025, "de51", "default")

# --- 2025 minors de21/de28/de58/de59/de88/de92 ---
# de21 intro subject shops, increasingly long hours.
set_rec(2025, "de21", "default", "intro", None, "intro1",
    en="In some countries, shops are staying open for longer "
       "and longer hours each day.",
    vi="Ở một số quốc gia, các cửa hàng đang mở cửa với số giờ "
       "ngày càng dài mỗi ngày.",
    idea="Diễn đạt lại đề: Ở một số quốc gia, các cửa hàng đang "
         "mở cửa với số giờ ngày càng dài mỗi ngày",
    words=["shops are staying open", "longer and longer hours"])
tab1(2025, "de21", 0,
     en="In some countries, shops now stay open for longer and "
        "longer hours each day.",
     vi="Ở một số quốc gia, các cửa hàng nay mở cửa với số giờ "
        "ngày càng dài mỗi ngày.")
phrase_replace(2025, "de21",
    vi_pairs=[("lịch làm việc khắt khe",
               "lịch làm việc đòi hỏi nhiều thời gian và sức lực")])
rebuild(2025, "de21", "default")
# de28 intro subject + meta developed below.
set_rec(2025, "de28", "default", "intro", None, "intro1",
    en="Nowadays, more and more people spend long periods away "
       "from their families, whether for work or for other "
       "reasons.",
    vi="Ngày nay, ngày càng nhiều người dành thời gian dài xa "
       "gia đình vì công việc hoặc lý do khác.",
    idea="Diễn đạt lại đề: Ngày nay, ngày càng nhiều người dành "
         "thời gian dài xa gia đình vì công việc hoặc lý do khác",
    words=["more and more people", "long periods away"])
tab1(2025, "de28", 0,
     en="Nowadays, more and more people spend long periods away "
        "from their families for work or other reasons.",
     vi="Ngày nay, ngày càng nhiều người dành thời gian dài xa "
        "gia đình vì công việc hoặc lý do khác.")
phrase_replace(2025, "de28",
    en_pairs=[(", each of which is developed below", "")],
    vi_pairs=[(", mỗi nguyên nhân sẽ được phát triển dưới đây",
               "")])
rebuild(2025, "de28", "default")
# de58 simply-for-tone strawman + should in largely/completely.
phrase_replace(2025, "de58",
    en_pairs=[("I largely disagree with increasing them simply "
               "for their tone; news should be selected",
               "I largely disagree that the media should report "
               "more positive news stories; news should be "
               "selected"),
              ("I completely disagree with increasing stories "
               "simply because their tone is positive: journalism "
               "should select news",
               "I completely disagree that the media should "
               "report more positive news stories: journalism "
               "should select news"),
              ("I oppose increasing stories simply for their "
               "positive tone; editorial priorities should be",
               "I oppose reporting more positive stories as an "
               "editorial aim; editorial priorities should be"),
              ("I largely agree that reporting more credible "
               "positive stories can counter",
               "I largely agree that the media should report "
               "more positive news stories, because credible "
               "positive stories can counter"),
              ("Reporting more positive stories can help counter",
               "The media should therefore report more positive "
               "news stories to help counter")],
    vi_pairs=[("tôi phần lớn không đồng ý việc tăng chúng chỉ "
               "vì sắc thái tích cực; tin cần được lựa chọn",
               "tôi phần lớn không đồng ý rằng truyền thông nên "
               "đưa thêm nhiều tin tích cực hơn; tin cần được lựa "
               "chọn"),
              ("Tôi hoàn toàn phản đối yêu cầu tăng tin chỉ vì "
               "sắc thái tích cực: báo chí nên chọn tin",
               "Tôi hoàn toàn không đồng ý rằng truyền thông nên "
               "đưa thêm nhiều tin tích cực hơn: báo chí nên chọn "
               "tin"),
              ("Tôi phản đối việc tăng tin chỉ vì sắc thái tích "
               "cực; ưu tiên biên tập nên là",
               "Tôi phản đối việc đưa thêm tin tích cực như một "
               "mục tiêu biên tập; ưu tiên biên tập nên là"),
              ("tôi phần lớn đồng ý rằng đưa thêm tin tích cực "
               "đáng tin cậy có thể cân bằng",
               "tôi phần lớn đồng ý rằng truyền thông nên đưa "
               "thêm nhiều tin tích cực hơn, vì tin tích cực đáng "
               "tin cậy có thể cân bằng"),
              ("Đưa thêm tin tích cực có thể cân bằng",
               "Vì vậy, truyền thông nên đưa thêm nhiều tin tích "
               "cực hơn để cân bằng")])
for _sid in SRC[2025]["de58"]["stances"]:
    rebuild(2025, "de58", _sid)
# de59 some people believe, better (not superior/common).
phrase_replace(2025, "de59",
    en_pairs=[("Some people believe films and video recordings "
               "are better than written documents for learning "
               "about how people lived in the past.",
               "Some people believe films and video recordings "
               "are a better way than written documents to "
               "learn about how people lived in the past."),
              ("A common argument is that films and video "
               "records are superior to written documents for "
               "understanding how people lived in the past.",
               "Some people believe films and video recordings "
               "are a better way than written documents to "
               "learn about how people lived in the past.")],
    vi_pairs=[("Một lập luận phổ biến là phim và bản ghi hình "
               "tốt hơn tài liệu viết trong việc giúp hiểu cách "
               "con người sống trong quá khứ.",
               "Một số người tin rằng phim và bản ghi hình tốt "
               "hơn tài liệu viết để tìm hiểu cách con người sống "
               "trong quá khứ.")])
for _sid in SRC[2025]["de59"]["stances"]:
    rebuild(2025, "de59", _sid)
# de88 disappear (not largely disappear/limited role); intro
# keeps between students and teachers.
phrase_replace(2025, "de88",
    en_pairs=[("traditional face-to-face classroom teaching "
               "will disappear by 2050.",
               "traditional face-to-face classroom teaching "
               "between students and teachers will disappear by "
               "2050."),
              ("traditional face-to-face classroom teaching "
               "will largely disappear by 2050, as guided online "
               "learning and adaptive tools deliver most routine "
               "instruction.",
               "traditional face-to-face classroom teaching "
               "between students and teachers will disappear by "
               "2050, as guided online learning and adaptive "
               "tools deliver routine instruction."),
              ("traditional face-to-face classroom teaching "
               "will largely disappear by 2050, retaining only a "
               "limited role where supervision, hands-on practice "
               "and personal support are essential.",
               "traditional face-to-face classroom teaching "
               "between students and teachers will disappear by "
               "2050, as supervision, practice and personal "
               "support move into guided online settings.")],
    vi_pairs=[("dạy học trực tiếp truyền thống trên lớp sẽ biến "
               "mất vào năm 2050.",
               "dạy học trực tiếp truyền thống trên lớp giữa học "
               "sinh và giáo viên sẽ biến mất vào năm 2050."),
              ("dạy học trực tiếp truyền thống trên lớp sẽ phần "
               "lớn biến mất vào 2050, khi học trực tuyến có "
               "hướng dẫn và công cụ thích ứng cung cấp hầu hết "
               "giảng dạy thường quy.",
               "dạy học trực tiếp truyền thống trên lớp giữa học "
               "sinh và giáo viên sẽ biến mất vào 2050, khi học "
               "trực tuyến có hướng dẫn và công cụ thích ứng cung "
               "cấp giảng dạy thường quy."),
              ("dạy học trực tiếp truyền thống trên lớp sẽ phần "
               "lớn biến mất vào 2050, chỉ giữ vai trò hạn chế "
               "nơi giám sát, thực hành trực tiếp và hỗ trợ cá "
               "nhân thiết yếu.",
               "dạy học trực tiếp truyền thống trên lớp giữa học "
               "sinh và giáo viên sẽ biến mất vào 2050, khi giám "
               "sát, thực hành và hỗ trợ cá nhân chuyển sang môi "
               "trường trực tuyến có hướng dẫn.")],
    stances={"largely_agree"})
set_position(2025, "de88", "largely_agree",
    pos="Dù một số hoạt động giám sát và thực hành vẫn cần "
        "tiếp xúc, tôi phần lớn đồng ý dạy học trực tiếp truyền "
        "thống trên lớp giữa học sinh và giáo viên sẽ biến mất "
        "vào 2050, khi học trực tuyến có hướng dẫn và công cụ "
        "thích ứng cung cấp giảng dạy thường quy.", rebuild=True)
# de92 trend is online shopping rising while shops close.
phrase_replace(2025, "de92",
    en_pairs=[("I regard the widespread closure of local shops "
               "as a largely negative development",
               "I regard online shopping becoming increasingly "
               "popular while many local shops close as a "
               "largely negative development")],
    vi_pairs=[("tôi xem việc đóng cửa trên diện rộng của các "
               "cửa hàng địa phương là xu hướng phần lớn tiêu cực",
               "tôi xem việc mua sắm trực tuyến ngày càng phổ "
               "biến trong khi nhiều cửa hàng địa phương đóng cửa "
               "là xu hướng phần lớn tiêu cực")],
    stances={"default"})
set_position(2025, "de92", "default",
    pos="Mặc dù mua sắm trực tuyến mang lại cho người tiêu "
        "dùng sự tiện lợi và lựa chọn lớn hơn, tôi xem việc mua "
        "sắm trực tuyến ngày càng phổ biến trong khi nhiều cửa "
        "hàng địa phương đóng cửa là xu hướng phần lớn tiêu cực "
        "vì nó làm suy yếu kinh tế địa phương và đời sống cộng "
        "đồng.", rebuild=True)

# =====================================================================
# 2026 STANCE
# =====================================================================
# de38 heavy-use narrow: games harm, not only heavy use.
phrase_replace(2026, "de38",
    en_pairs=[("because constant access makes heavy use easy "
               "and heavy use disrupts routines and weakens "
               "participation in shared activities",
               "because constant access to play disrupts routines "
               "and weakens participation in shared activities"),
              ("Heavy use of portable games can be harmful "
               "because constant access makes excessive screen "
               "time easy to develop.",
               "Portable games harm individuals and society "
               "because constant access makes play easy to start "
               "and hard to stop.")],
    vi_pairs=[("vì khả năng tiếp cận liên tục khiến việc chơi "
               "nhiều trở nên dễ dàng và chơi nhiều làm rối nếp "
               "sinh hoạt, đồng thời làm yếu sự tham gia vào các "
               "hoạt động chung",
               "vì khả năng chơi liên tục làm rối nếp sinh hoạt "
               "và làm yếu sự tham gia vào các hoạt động chung"),
              ("Việc dùng trò chơi cầm tay quá nhiều có thể gây hại "
               "vì khả năng truy cập liên tục khiến thời gian màn "
               "hình quá mức dễ hình thành.",
               "Trò chơi cầm tay gây hại cho cá nhân và xã hội "
               "vì khả năng tiếp cận liên tục khiến việc chơi dễ "
               "bắt đầu và khó dừng.")],
    stances={"largely_agree"})
set_position(2026, "de38", "largely_agree",
    pos="Mặc dù các phiên chơi ngắn có thể mang lại giải trí, "
        "tôi phần lớn đồng ý rằng trò chơi điện tử trên thiết "
        "bị cầm tay gây hại cho cả cá nhân và xã hội, vì khả "
        "năng chơi liên tục làm rối nếp sinh hoạt và làm yếu sự "
        "tham gia vào các hoạt động chung.", rebuild=True)

# de75 teacher complex/safety narrow: classroom view is
# generally better, complex/safety is an example not the limit.
replace_matching(2026, "de75",
    "Supporters of classroom instruction argue that a teacher "
    "is better for complex or safety-critical skills because "
    "learners often cannot diagnose their own errors.",
    en="Supporters of classroom instruction argue that "
       "learning from a teacher in a classroom is better "
       "because learners often cannot diagnose their own "
       "errors, and a teacher can sequence practice and correct "
       "technique before mistakes become habits.",
    vi="Người ủng hộ hướng dẫn trong lớp cho rằng học từ giáo "
       "viên trong lớp tốt hơn vì người học thường không tự chẩn "
       "đoán được lỗi của mình, còn giáo viên có thể sắp xếp "
       "trình tự luyện tập và sửa kỹ thuật trước khi lỗi thành "
       "thói quen.",
    idea="Luận điểm chính: Học từ giáo viên trong lớp tốt hơn "
         "vì giáo viên chẩn đoán lỗi và sắp xếp luyện tập",
    words=["teacher in a classroom is better",
           "diagnose their own errors"])
phrase_replace(2026, "de75",
    en_pairs=[("structured feedback sequences practice safely",
               "structured feedback sequences practice in the "
               "right order")],
    vi_pairs=[("phản hồi có cấu trúc sắp xếp luyện tập an toàn",
               "phản hồi có cấu trúc sắp xếp luyện tập theo đúng "
               "trình tự")],
    stances={"view_b_stronger"})
for _sid in SRC[2026]["de75"]["stances"]:
    rebuild(2026, "de75", _sid)

# de87 law added: limited, not limited by law/new laws.
tab1(2026, "de87", 1,
     en="The question is whether newspapers and television "
        "should limit how much detail they report about crimes "
        "because detailed reporting can have harmful "
        "consequences.",
     vi="Vấn đề là liệu báo và truyền hình có nên giới hạn mức "
        "chi tiết khi đưa tin về tội phạm hay không, vì đưa tin "
        "chi tiết có thể gây hậu quả có hại.",
     note="Giữ should be limited và harmful consequences; đề "
          "không nói giới hạn bằng luật hay luật mới.")
_ac87 = PROMPTS[(2026, "de87")]["tab1_paraphrase"]
_ac87["analysis"] = [
    "Đồng ý = nên giới hạn chi tiết gây hại (danh tính nạn "
    "nhân, cáo buộc chưa kiểm chứng), vẫn giữ đưa tin lợi ích "
    "công.",
    "Không đồng ý = không nên giới hạn đưa tin chi tiết; chuẩn "
    "biên tập xử lý chi tiết gây hại cụ thể.",
    "Đề chỉ nói should be limited, không nói bằng luật hay luật "
    "mới."]
phrase_replace(2026, "de87",
    en_pairs=[("I largely agree that legal limits on crime "
               "reporting are justified when details identify "
               "victims or give unverified allegations undue "
               "prominence.",
               "I largely agree that detailed reporting of "
               "crimes should be limited when details identify "
               "victims or give unverified allegations undue "
               "prominence."),
              ("I largely agree that harmful details should be "
               "limited by law.",
               "I largely agree that detailed reporting of "
               "crimes in newspapers and on TV should be "
               "limited."),
              ("identifying details and unverified allegations "
               "are kept out by targeted legal rules",
               "identifying details and unverified allegations "
               "are kept out"),
              ("Legal limits on crime reporting are justified "
               "because",
               "Detailed crime reporting should be limited "
               "because"),
              ("I largely disagree that detailed crime "
               "reporting should be limited by new laws.",
               "I largely disagree that detailed reporting of "
               "crimes in newspapers and on TV should be "
               "limited."),
              ("with editorial standards and existing law "
               "governing details that identify victims",
               "with editorial standards governing details that "
               "identify victims"),
              ("governed by editorial standards and existing law "
               "rather than new restrictions",
               "governed by editorial standards rather than a "
               "general limit on detail"),
              ("that is a reason for editorial restraint under "
               "existing law, not for new legal limits on "
               "reporting",
               "that is a reason for editorial restraint in "
               "specific cases, not for limiting detailed "
               "reporting in general")],
    vi_pairs=[("Tôi phần lớn đồng ý rằng giới hạn pháp lý đối "
               "với đưa tin tội phạm là hợp lý khi chi tiết làm "
               "lộ danh tính nạn nhân hoặc khiến cáo buộc chưa "
               "kiểm chứng được chú ý quá mức.",
               "Tôi phần lớn đồng ý rằng nên giới hạn đưa tin "
               "chi tiết về tội phạm khi chi tiết làm lộ danh "
               "tính nạn nhân hoặc khiến cáo buộc chưa kiểm chứng "
               "được chú ý quá mức."),
              ("Tôi phần lớn đồng ý rằng chi tiết gây hại nên bị "
               "giới hạn bằng luật.",
               "Tôi phần lớn đồng ý rằng nên giới hạn đưa tin "
               "chi tiết về tội phạm trên báo và truyền hình."),
              ("chi tiết nhận diện và cáo buộc chưa xác minh bị "
               "loại bởi quy định pháp lý có mục tiêu",
               "chi tiết nhận diện và cáo buộc chưa xác minh bị "
               "loại bỏ"),
              ("Giới hạn pháp lý đối với đưa tin tội phạm là hợp "
               "lý vì",
               "Nên giới hạn đưa tin chi tiết về tội phạm vì"),
              ("Tôi phần lớn không đồng ý rằng đưa tin chi tiết "
               "về tội phạm nên bị giới hạn bằng luật mới.",
               "Tôi phần lớn không đồng ý rằng nên giới hạn đưa "
               "tin chi tiết về tội phạm trên báo và truyền hình."),
              ("với chuẩn biên tập và luật hiện hành điều chỉnh "
               "chi tiết làm lộ danh tính nạn nhân",
               "với chuẩn biên tập điều chỉnh chi tiết làm lộ "
               "danh tính nạn nhân"),
              ("được điều chỉnh bởi chuẩn biên tập và luật hiện "
               "hành thay vì hạn chế mới",
               "được điều chỉnh bởi chuẩn biên tập thay vì giới "
               "hạn chung đối với chi tiết"),
              ("đó là lý do để kiềm chế biên tập theo luật hiện "
               "hành, không phải để đặt giới hạn pháp lý mới đối "
               "với đưa tin",
               "đó là lý do để kiềm chế biên tập trong trường "
               "hợp cụ thể, không phải để giới hạn đưa tin chi "
               "tiết nói chung")])
set_position(2026, "de87", "largely_agree",
    pos="Tôi phần lớn đồng ý rằng nên giới hạn đưa tin chi tiết "
        "về tội phạm khi chi tiết làm lộ danh tính nạn nhân hoặc "
        "khiến cáo buộc chưa kiểm chứng được chú ý quá mức. Báo "
        "và truyền hình vẫn cần được đưa thông tin phục vụ lợi "
        "ích công chúng rõ ràng.",
    label="Phần lớn đồng ý: giới hạn chi tiết gây hại",
    rebuild=True)
set_position(2026, "de87", "largely_disagree",
    pos="Tôi phần lớn không đồng ý rằng nên giới hạn đưa tin "
        "chi tiết về tội phạm trên báo và truyền hình. Báo và "
        "truyền hình vẫn cần tự do đưa thông tin phục vụ lợi ích "
        "công chúng rõ ràng, với chuẩn biên tập điều chỉnh chi "
        "tiết làm lộ danh tính nạn nhân hoặc khiến cáo buộc chưa "
        "kiểm chứng được chú ý quá mức.",
    label="Phần lớn không đồng ý: không giới hạn đưa tin chi "
          "tiết", rebuild=True)

# --- 2026 minors exact list ---
# de124 people use bicycles less; conclusion answers why/how.
phrase_replace(2026, "de124",
    en_pairs=[("Cycling has become a less common form of "
               "transport.",
               "People now use bicycles less as a form of "
               "transport."),
              ("Cycling becomes less attractive when a journey "
               "includes unsafe crossings or lacks secure "
               "parking at its destination. Cities can encourage "
               "more routine trips by removing these barriers "
               "and connecting bicycle travel with useful public "
               "transport.",
               "People use bicycles less when journeys include "
               "unsafe crossings or lack secure parking at the "
               "destination; cities can encourage bicycle use "
               "with a connected network, safe crossings and "
               "secure parking at workplaces and stations.")],
    vi_pairs=[("Đi xe đạp đã trở thành một phương tiện đi lại "
               "ít phổ biến hơn.",
               "Mọi người nay ít dùng xe đạp hơn như một phương "
               "tiện đi lại."),
              ("Đi xe đạp trở nên kém hấp dẫn khi hành trình có "
               "chỗ qua đường không an toàn hoặc không có chỗ gửi "
               "xe an toàn tại điểm đến. Các thành phố có thể "
               "khuyến khích nhiều chuyến đi thường ngày hơn bằng "
               "cách loại bỏ các rào cản này và kết nối việc đi "
               "xe đạp với giao thông công cộng hữu ích.",
               "Mọi người ít dùng xe đạp hơn khi hành trình có "
               "chỗ qua đường không an toàn hoặc thiếu chỗ gửi xe "
               "an toàn tại điểm đến; thành phố có thể khuyến "
               "khích đi xe đạp bằng mạng lưới liền mạch, chỗ qua "
               "đường an toàn và nơi gửi xe an toàn tại chỗ làm "
               "và nhà ga.")],
    stances={"default"})
rebuild(2026, "de124", "default")
# de55 intro answers both questions without often-regarded.
set_rec(2026, "de55", "default", "intro", None, "intro1",
    en="Ambition is a quality whose importance for success and "
       "value as a characteristic are often debated.",
    vi="Tham vọng là phẩm chất mà tầm quan trọng đối với thành "
       "công và giá trị của nó thường được tranh luận.",
    idea="Diễn đạt lại đề: Tham vọng quan trọng đến đâu cho "
         "thành công, và là phẩm chất tích cực hay tiêu cực",
    words=["importance for success", "characteristic"])
rebuild(2026, "de55", "default")
# de53 waste of time and money, a lot of research.
phrase_replace(2026, "de53",
    en_pairs=[("I largely disagree that much of the current "
               "scientific research is pointless",
               "I largely disagree that a lot of scientific "
               "research conducted today is a waste of time and "
               "money"),
              ("I largely agree that weak funding and "
               "publication incentives do collectively waste a "
               "great deal of money on repeated projects that "
               "add little reliable knowledge",
               "I largely agree that a lot of scientific "
               "research conducted today is a waste of time and "
               "money, because weak funding and publication "
               "incentives reward repeated projects that add "
               "little reliable knowledge")],
    vi_pairs=[("tôi phần lớn không đồng ý rằng rất nhiều nghiên "
               "cứu khoa học hiện nay là vô ích",
               "tôi phần lớn không đồng ý rằng rất nhiều nghiên "
               "cứu khoa học đang được thực hiện ngày nay là lãng "
               "phí thời gian và tiền bạc"),
              ("tôi phần lớn đồng ý rằng cơ chế tài trợ và xuất "
               "bản yếu kém đang cộng dồn gây lãng phí nhiều tiền "
               "cho các dự án lặp lại nhưng đóng góp rất ít tri "
               "thức đáng tin cậy",
               "tôi phần lớn đồng ý rằng rất nhiều nghiên cứu "
               "khoa học đang được thực hiện ngày nay là lãng phí "
               "thời gian và tiền bạc, vì cơ chế tài trợ và xuất "
               "bản yếu kém tưởng thưởng các dự án lặp lại nhưng "
               "đóng góp rất ít tri thức đáng tin cậy")])
for _sid in SRC[2026]["de53"]["stances"]:
    rebuild(2026, "de53", _sid)
# de155 routinely/normally/exceptional narrowing out.
phrase_replace(2026, "de155",
    en_pairs=[("I largely disagree with routinely funding "
               "large artworks from government budgets; essential "
               "services deserve priority, while private "
               "sponsorship can support suitable projects in "
               "public spaces.",
               "I largely disagree that governments should spend "
               "money on large pieces of public art such as "
               "sculptures; essential services deserve priority, "
               "while private sponsorship can support suitable "
               "projects in public spaces."),
              ("Large public artworks should normally rely on "
               "private or community sponsorship, while "
               "government spending focuses on essential services "
               "and any exceptional art grants face transparent "
               "assessment.",
               "Large public artworks should rely on private or "
               "community sponsorship, while government spending "
               "focuses on essential services.")],
    vi_pairs=[("tôi phần lớn không đồng ý với việc thường xuyên "
               "dùng ngân sách chính phủ tài trợ tác phẩm cỡ lớn; "
               "dịch vụ thiết yếu đáng được ưu tiên, còn tài trợ "
               "tư nhân có thể hỗ trợ dự án phù hợp trong không "
               "gian chung.",
               "tôi phần lớn không đồng ý rằng chính phủ nên chi "
               "tiền cho các tác phẩm nghệ thuật công cộng quy mô "
               "lớn như tượng điêu khắc; dịch vụ thiết yếu đáng "
               "được ưu tiên, còn tài trợ tư nhân có thể hỗ trợ "
               "dự án phù hợp trong không gian chung."),
              ("Tác phẩm nghệ thuật công cộng cỡ lớn thông thường "
               "nên dựa vào tài trợ tư nhân hoặc cộng đồng, còn "
               "ngân sách chính phủ tập trung vào dịch vụ thiết "
               "yếu và mọi khoản hỗ trợ nghệ thuật ngoại lệ phải "
               "được đánh giá minh bạch.",
               "Tác phẩm nghệ thuật công cộng cỡ lớn nên dựa vào "
               "tài trợ tư nhân hoặc cộng đồng, còn ngân sách "
               "chính phủ tập trung vào dịch vụ thiết yếu.")],
    stances={"largely_disagree"})
rebuild(2026, "de155", "largely_disagree")
# de37 view_b concedes duty; view_a conclusion integrated.
phrase_replace(2026, "de37",
    en_pairs=[("Although the state has both the power and the "
               "duty to ensure citizens have a healthy diet, I "
               "believe individuals should ultimately remain "
               "responsible for their own diet",
               "Although governments can make healthy food "
               "easier to obtain, I believe each individual's "
               "diet is that individual's own responsibility"),
              ("the state has both the power and the duty to "
               "ensure a healthy diet by removing barriers to "
               "healthy eating, while individuals remain "
               "responsible for the choices they make within "
               "those conditions",
               "the government has a duty to ensure citizens "
               "have a healthy diet by removing barriers to "
               "healthy eating")],
    vi_pairs=[("Mặc dù nhà nước có cả quyền lực lẫn trách nhiệm "
               "bảo đảm công dân có chế độ ăn lành mạnh, tôi tin "
               "rằng mỗi cá nhân cuối cùng vẫn phải chịu trách "
               "nhiệm về chế độ ăn của mình",
               "Mặc dù chính phủ có thể giúp thực phẩm lành mạnh "
               "dễ mua hơn, tôi tin chế độ ăn của mỗi cá nhân là "
               "trách nhiệm của chính cá nhân đó"),
              ("nhà nước có cả thẩm quyền lẫn trách nhiệm bảo đảm "
               "chế độ ăn lành mạnh bằng cách gỡ bỏ các rào cản "
               "đối với việc ăn uống lành mạnh. Trong những điều "
               "kiện đó, mỗi người vẫn chịu trách nhiệm về lựa "
               "chọn của mình",
               "chính phủ có trách nhiệm bảo đảm công dân có chế "
               "độ ăn lành mạnh bằng cách gỡ bỏ các rào cản đối "
               "với việc ăn uống lành mạnh")])
for _sid in SRC[2026]["de37"]["stances"]:
    rebuild(2026, "de37", _sid)
# de92 heavy/can/some-habits narrow.
phrase_replace(2026, "de92",
    en_pairs=[("I largely agree that heavy digital "
               "communication can weaken young people's reading "
               "and writing when brief messages replace longer "
               "texts and leave little reason to revise before "
               "sending.",
               "I largely agree that increasing use of computers "
               "and mobile phones for communication has "
               "negatively affected young people's reading and "
               "writing skills, because brief messages replace "
               "longer texts and leave little reason to revise "
               "before sending."),
              ("I largely agree that heavy reliance on short "
               "messages can weaken some reading and writing "
               "habits.",
               "I largely agree that increasing use of computers "
               "and mobile phones for communication has "
               "negatively affected young people's reading and "
               "writing skills.")],
    vi_pairs=[("Tôi phần lớn đồng ý rằng giao tiếp số với tần "
               "suất cao có thể làm suy yếu kỹ năng đọc viết của "
               "người trẻ khi tin nhắn ngắn thay thế văn bản dài "
               "và các em ít có lý do rà lại trước khi gửi.",
               "Tôi phần lớn đồng ý rằng việc dùng máy tính và "
               "điện thoại di động ngày càng nhiều để giao tiếp "
               "đã ảnh hưởng tiêu cực đến kỹ năng đọc và viết của "
               "người trẻ, vì tin nhắn ngắn thay thế văn bản dài "
               "và các em ít có lý do rà lại trước khi gửi."),
              ("Tôi phần lớn đồng ý rằng phụ thuộc nhiều vào tin "
               "nhắn ngắn có thể làm yếu một số thói quen đọc "
               "viết.",
               "Tôi phần lớn đồng ý rằng việc dùng máy tính và "
               "điện thoại di động ngày càng nhiều để giao tiếp "
               "đã ảnh hưởng tiêu cực đến kỹ năng đọc và viết của "
               "người trẻ.")],
    stances={"largely_agree"})
set_position(2026, "de92", "largely_agree",
    pos="Tôi phần lớn đồng ý rằng việc dùng máy tính và điện "
        "thoại di động ngày càng nhiều để giao tiếp đã ảnh hưởng "
        "tiêu cực đến kỹ năng đọc và viết của người trẻ, vì tin "
        "nhắn ngắn thay thế văn bản dài và các em ít có lý do rà "
        "lại trước khi gửi.", rebuild=True)
# de20 local = locally produced, origin not country-of-origin.
phrase_replace(2026, "de20",
    en_pairs=[("while local food needs practical support to "
               "compete more effectively",
               "while locally produced food needs practical "
               "support to compete more effectively"),
              ("better local distribution and clear "
               "country-of-origin labelling can make local "
               "products easier to choose",
               "better distribution from local producers and "
               "clear labelling of where food was produced can "
               "make locally produced food easier to choose"),
              ("Local food becomes more attractive when policy "
               "reduces its cost disadvantage and makes its "
               "origin visible to consumers.",
               "Locally produced food becomes more attractive "
               "when policy reduces its cost disadvantage and "
               "makes where it was produced visible to "
               "consumers."),
              ("support efficient local distribution and clear "
               "country-of-origin labelling",
               "support efficient distribution from local "
               "producers and clear labelling of where food was "
               "produced")],
    vi_pairs=[("trong khi thực phẩm địa phương cần hỗ trợ thực "
               "tế để cạnh tranh hiệu quả hơn",
               "trong khi thực phẩm sản xuất tại địa phương cần "
               "hỗ trợ thực tế để cạnh tranh hiệu quả hơn"),
              ("cải thiện phân phối địa phương và ghi rõ nguồn "
               "gốc có thể giúp họ dễ chọn sản phẩm địa phương "
               "hơn",
               "cải thiện phân phối từ nhà sản xuất địa phương "
               "và ghi rõ thực phẩm được sản xuất ở đâu có thể "
               "giúp họ dễ chọn thực phẩm sản xuất tại địa "
               "phương hơn"),
              ("Thực phẩm địa phương trở nên hấp dẫn hơn khi "
               "chính sách thu hẹp bất lợi về giá và làm nguồn "
               "gốc sản phẩm rõ ràng hơn với người mua.",
               "Thực phẩm sản xuất tại địa phương trở nên hấp "
               "dẫn hơn khi chính sách thu hẹp bất lợi về giá và "
               "làm rõ nơi sản xuất với người mua."),
              ("hỗ trợ hệ thống phân phối địa phương hiệu quả và "
               "nhãn xuất xứ rõ ràng",
               "hỗ trợ phân phối hiệu quả từ nhà sản xuất địa "
               "phương và ghi nhãn rõ thực phẩm được sản xuất ở "
               "đâu")],
    stances={"default"})
rebuild(2026, "de20", "default")
# de78 sometimes out.
phrase_replace(2026, "de78",
    en_pairs=[("It is sometimes argued that schools should "
               "not force children who lack a natural aptitude "
               "for languages to study a foreign language.",
               "Some people argue that schools should not force "
               "children without a natural ability for languages "
               "to study a foreign language.")],
    vi_pairs=[("Đôi khi người ta cho rằng trường không nên ép "
               "trẻ thiếu năng khiếu ngôn ngữ tự nhiên học ngoại "
               "ngữ.",
               "Một số người cho rằng trường không nên ép trẻ "
               "không có năng khiếu tự nhiên về ngôn ngữ học "
               "ngoại ngữ.")])
for _sid in SRC[2026]["de78"]["stances"]:
    rebuild(2026, "de78", _sid)
# de151 VI conclusion + tab4 meta/fragments: rebuild tab4.
phrase_replace(2026, "de151",
    vi_pairs=[("nhưng các hình phạt thay thế như lao động công "
               "ích và chương trình phục hồi phù hợp hơn với các "
               "vi phạm ít nghiêm trọng",
               "còn lao động công ích và chương trình phục hồi "
               "hiệu quả hơn với nhiều vi phạm ít nghiêm trọng")],
    stances={"integrated"})
for _sid in SRC[2026]["de151"]["stances"]:
    rebuild(2026, "de151", _sid)
# de13 paraphrase keeps more people/private/everyday.
tab1(2026, "de13", 0,
     en="More people are putting personal and private "
        "information online for everyday activities such as "
        "banking, shopping and socialising.",
     vi="Ngày càng nhiều người đưa thông tin cá nhân và riêng "
        "tư lên mạng cho các hoạt động hằng ngày như ngân hàng, "
        "mua sắm và giao tiếp xã hội.",
     note="Giữ more people, personal and private information, "
          "everyday activities và đủ ba hoạt động.")
tab1(2026, "de13", 1,
     en="Increasing numbers of people now share personal and "
        "private information online in everyday life, for "
        "example when banking, shopping or socialising.",
     vi="Ngày càng nhiều người nay chia sẻ thông tin cá nhân và "
        "riêng tư trên mạng trong đời sống hằng ngày, chẳng hạn "
        "khi dùng ngân hàng, mua sắm hoặc giao tiếp xã hội.",
     note="Increasing numbers of people giữ xu hướng; không bỏ "
          "private hay everyday life.")

# =====================================================================
# TAB2
# =====================================================================
# de11 initiative gloss: chủ động, not sáng kiến (a proposal).
V(2025, "de11", 9, gloss="tính chủ động cá nhân",
  vi="Miễn thuế hoàn toàn có thể khuyến khích tính chủ động "
     "cá nhân.")
# de21 demanding gloss: đòi hỏi nhiều, not khắt khe (strict).
V(2025, "de21", 11,
  gloss="lịch làm việc đòi hỏi nhiều thời gian và sức lực",
  vi="Người có lịch làm việc đòi hỏi nhiều thời gian và sức "
     "lực coi trọng mua sắm buổi tối.")
# de28 transferable + near: áp dụng ở bối cảnh khác, near is
# knowledge not skills.
V(2026, "de28", 5,
  gloss="kiến thức áp dụng được ở bối cảnh khác",
  near_synonym="portable knowledge",
  near_synonym_conditions="Portable knowledge nhấn mang kiến "
  "thức sang bối cảnh khác; transferable knowledge là cách nói "
  "học thuật hơn, cùng chỉ kiến thức không gắn với một môn hay "
  "công việc duy nhất.",
  vi="Các môn học xây dựng kiến thức áp dụng được ở bối cảnh "
     "khác.")
# de75/de95 example_vi grammar: complete, natural sentences.
for _idx, _vi in [
        (3, "Tự học có định hướng phù hợp với nhiệm vụ đơn giản, "
            "rủi ro thấp."),
        (7, "Luyện tập theo nhiệm vụ cụ thể giúp người học trưởng "
            "thành tiết kiệm thời gian."),
        (8, "Người học thường không tự chẩn đoán được lỗi của "
            "mình."),
        (9, "Kỹ năng quan trọng về an toàn cần có hướng dẫn của "
            "chuyên gia."),
        (12, "Kỹ năng phức tạp cần hướng dẫn có cấu trúc.")]:
    V(2026, "de75", _idx, vi=_vi)
for _idx, _vi in [
        (3, "Giá gây hiểu lầm gây hại cho người tiêu dùng khi so "
            "sánh dịch vụ."),
        (8, "Khách hàng so sánh giá nổi bật ban đầu trước."),
        (10, "Quảng cáo giúp người tiêu dùng biết đến các doanh "
             "nghiệp mới gia nhập thị trường."),
        (12, "Hạn chế có chọn lọc có thể xử lý việc che giấu "
             "tổng giá.")]:
    V(2026, "de95", _idx, vi=_vi)

# Tab2 minors: anticipate/recognised/transmission/seasonal/
# cyber/unmet local/general waste/on-site/compulsory.
V(2026, "de61", 10, gloss="dự đoán trước và chuẩn bị ứng phó",
  vi="Các buổi đó giúp gia đình dự đoán trước khó khăn và chuẩn "
     "bị ứng phó.")
for _y, _de, _i, _gloss, _vi in [
        (2025, "de3", 7, "chứng chỉ được công nhận chính thức",
         "Các khóa ngắn hơn cấp chứng chỉ được công nhận chính "
         "thức."),
        (2026, "de28", 11, "bằng chứng năng lực được công nhận",
         "Bằng chứng năng lực được công nhận giúp người học gia "
         "nhập việc làm.")]:
    V(_y, _de, _i, gloss=_gloss, vi=_vi)
V(2026, "de29", 3,
  en="A deliberate transmission needs agreement on who sends "
     "it and what it contains.",
  vi="Một lần phát tín hiệu có chủ đích cần thỏa thuận về "
     "người gửi và nội dung.")
V(2026, "de34", 12,
  en="Transmission capacity must keep pace with demand for "
     "electricity.",
  vi="Năng lực truyền tải điện phải theo kịp nhu cầu điện.")
V(2026, "de41", 7,
  en="Seasonal produce is cheapest when local crops are in "
     "season.",
  vi="Nông sản theo mùa rẻ nhất khi cây trồng địa phương vào "
     "mùa.")
for _y, _de, _i in [(2025, "de9", 11), (2025, "de14", 9),
                    (2026, "de20", 12)]:
    V(_y, _de, _i, gloss="nông sản đúng mùa")
V(2025, "de46", 3, gloss="hành vi phạm tội trên mạng",
  vi="Hành vi phạm tội trên mạng cho phép thủ phạm nhắm vào "
     "nạn nhân xuyên biên giới.")
V(2026, "de128", 8, gloss="lừa đảo trên mạng",
  vi="Lừa đảo trên mạng, trộm danh tính, mã độc tống tiền và "
     "việc theo dõi bằng công nghệ cho phép thủ phạm nhắm vào "
     "nạn nhân từ xa và xuyên biên giới.")
V(2026, "de142", 4, gloss="nhu cầu địa phương chưa được đáp ứng")
V(2026, "de68", 5, gloss="rác thải thông thường không tái chế",
  vi="Mọi người bỏ mọi thứ vào rác thải thông thường không "
     "tái chế.")
V(2025, "de105", 10, gloss="giáo dục tại địa điểm tham quan",
  en="On-site education lets visitors learn from objects and "
     "staff in the museum itself.",
  vi="Giáo dục tại địa điểm tham quan giúp khách học từ hiện "
     "vật và nhân viên ngay trong bảo tàng.")
V(2026, "de51", 2,
  vi="Giáo dục bắt buộc ở trường có thể gồm chương trình nghề.")
V(2026, "de78", 5,
  en="A compulsory course can take time from other urgent "
     "learning.",
  vi="Khóa học bắt buộc có thể chiếm thời gian của việc học "
     "cấp thiết khác.")
V(2025, "de84", 6,
  vi="Một khóa học bắt buộc tiếp cận được mọi học sinh.")

# POS phrase labels corpus: multiword noun terms are noun
# phrases ([pl.] kept), multiword adverb+participle adjectives
# are adjective phrases, single words are not phrases, and
# adverbial phrase is adverb phrase. Hyphenated compounds keep
# their single-word label.
for _p in ACAD["prompts"]:
    for _v in _p["tab2_vocabulary"]:
        _t, _pos = _v["term"], _v["pos"]
        _words = _t.split()
        _new = None
        if _pos == "adverbial phrase":
            _new = "adverb phrase"
        elif len(_words) > 1 and _pos.startswith("noun"):
            _head = _words[-1].lower()
            _plural = _pos == "noun [pl.]" or (
                _head.endswith("s") and _pos != "noun [U]"
                and not _head.endswith(
                    ("ss", "us", "is", "ness", "status", "crisis",
                     "analysis", "loss", "process")))
            _new = "noun phrase [pl.]" if _plural \
                else "noun phrase"
            if _pos == "noun phrase [pl.]" and not _plural:
                _new = "noun phrase"
        elif len(_words) > 1 and _pos == "adjective":
            _new = "adjective phrase"
        elif len(_words) == 1 and _pos == "noun phrase":
            _new = "noun [C]"
        elif len(_words) == 1 and _pos == "verb phrase":
            _new = "verb"
        if _new and _new != _pos:
            _v["pos"] = _new
            bump("tab2_pos_phrase_corpus")
# Same-term noun labels: one canonical label (specific
# countability wins; plural term keeps [pl.]).
_by_term = {}
for _p in ACAD["prompts"]:
    for _v in _p["tab2_vocabulary"]:
        _by_term.setdefault(_v["term"].lower(), []).append(_v)
for _term, _vs in _by_term.items():
    _labels = {_v["pos"] for _v in _vs}
    if len(_labels) < 2 or not all(
            _l.startswith("noun") for _l in _labels):
        continue
    _canon = None
    for _pref in ("noun [C/U]", "noun [pl.]", "noun [U]",
                  "noun [C]", "noun phrase [pl.]",
                  "noun phrase", "noun"):
        if _pref in _labels:
            _canon = _pref
            break
    if _term.endswith("s") and "noun [pl.]" in _labels:
        _canon = "noun [pl.]"
    for _v in _vs:
        if _canon and _v["pos"] != _canon:
            _v["pos"] = _canon
            bump("tab2_pos_same_term")

# =====================================================================
# TAB3 data model
# =====================================================================
# de154 conclusion word order: greater than what, if-clause last.
phrase_replace(2026, "de154",
    en_pairs=[("I consider the disadvantages if everyone owned "
               "a car, a TV and a fridge greater.",
               "I consider the disadvantages greater than the "
               "advantages if everyone owned a car, a TV and a "
               "fridge."),
              ("I consider the advantages if everyone owned a "
               "car, a TV and a fridge greater.",
               "I consider the advantages greater than the "
               "disadvantages if everyone owned a car, a TV and "
               "a fridge.")],
    vi_pairs=[("tôi coi bất lợi nếu mọi người đều sở hữu ô tô, tivi "
               "và tủ lạnh lớn hơn.",
               "tôi coi bất lợi lớn hơn lợi ích nếu mọi người đều "
               "sở hữu ô tô, tivi và tủ lạnh."),
              ("tôi coi lợi ích nếu mọi người đều sở hữu ô tô, tivi "
               "và tủ lạnh lớn hơn.",
               "tôi coi lợi ích lớn hơn bất lợi nếu mọi người đều "
               "sở hữu ô tô, tivi và tủ lạnh.")])
for _sid in SRC[2026]["de154"]["stances"]:
    _r = rec(2026, "de154", _sid, "conclusion", None,
             "conclusion")
    _st154 = ("On balance, I consider the [disadvantages/"
              "advantages] greater than the [advantages/"
              "disadvantages] if [mọi người đều sở hữu]. "
              "[Tổng hợp hai thân bài].")
    if "greater than the" in _r["en"] and \
            _r["structure"] != _st154:
        _r["structure"] = _st154
        touched.append((2026, "de154", _sid, "conclusion",
                        None, "conclusion"))
        bump("tab3_de154_structure")
    rebuild(2026, "de154", _sid)
# de82 they=schools + frame view B phụ handled above; make the
# tab3 formula match the new structure exactly via sync.
# de103 interest/benefit: main benefit / main interest wording.
phrase_replace(2026, "de103",
    en_pairs=[("I consider environmental protection its most "
               "important benefit",
               "I consider environmental protection the main "
               "benefit of international cooperation"),
              ("I consider environmental protection the more "
               "important benefit of international cooperation",
               "I consider environmental protection the main "
               "benefit of international cooperation"),
              ("I consider world business the main practical "
               "interest in international cooperation",
               "I consider world business the main interest of "
               "international cooperation"),
              ("environmental protection is a central benefit "
               "of international cooperation",
               "environmental protection is the main benefit of "
               "international cooperation"),
              ("Environmental protection is a central benefit "
               "of international cooperation",
               "Environmental protection is the main benefit of "
               "international cooperation"),
              ("international cooperation is also crucial for "
               "world business",
               "world business is the main interest of "
               "international cooperation"),
              ("International cooperation is also crucial for "
               "world business",
               "World business is the main interest of "
               "international cooperation")],
    vi_pairs=[("tôi xem bảo vệ môi trường là lợi ích quan trọng "
               "nhất",
               "tôi coi bảo vệ môi trường là lợi ích chính của "
               "hợp tác quốc tế"),
              ("Tôi coi bảo vệ môi trường là lợi ích quan trọng "
               "hơn",
               "Tôi coi bảo vệ môi trường là lợi ích chính của "
               "hợp tác quốc tế"),
              ("tôi xem kinh doanh toàn cầu là lợi ích thực tế "
               "chính của hợp tác quốc tế",
               "tôi coi kinh doanh thế giới là mối quan tâm "
               "chính của hợp tác quốc tế"),
              ("bảo vệ môi trường là lợi ích trung tâm của hợp "
               "tác quốc tế",
               "bảo vệ môi trường là lợi ích chính của hợp tác "
               "quốc tế"),
              ("Bảo vệ môi trường là lợi ích trung tâm của hợp "
               "tác quốc tế",
               "Bảo vệ môi trường là lợi ích chính của hợp tác "
               "quốc tế"),
              ("hợp tác quốc tế cũng rất quan trọng với kinh "
               "doanh toàn cầu",
               "kinh doanh thế giới là mối quan tâm chính của "
               "hợp tác quốc tế"),
              ("Hợp tác quốc tế cũng rất quan trọng với kinh "
               "doanh toàn cầu",
               "Kinh doanh thế giới là mối quan tâm chính của "
               "hợp tác quốc tế"),
              ("hợp tác quốc tế rất quan trọng với kinh doanh "
               "thế giới",
               "kinh doanh thế giới là mối quan tâm chính của "
               "hợp tác quốc tế")])
for _sid in SRC[2026]["de103"]["stances"]:
    rebuild(2026, "de103", _sid)

# =====================================================================
# ALT minors
# =====================================================================
# de135/de118 labels truncated: complete from route content.
_LABEL_FIX = {
    "Thay thế — sinh viên bỏ lỡ bước trong bài ghi có thể dừng":
        "Thay thế — sinh viên bỏ lỡ một bước trong bài giảng ghi "
        "hình có thể dừng, thử tính rồi xem lại đoạn gây khó",
    "Chính — căn hộ gần ga đưa hộ vào tầm đi bộ":
        "Chính — xây căn hộ gần ga đưa nhiều hộ vào tầm đi bộ "
        "tới dịch vụ đường sắt",
    "Chính — bước thẳng ra vỉa hè/vườn chung":
        "Chính — cư dân nhà thấp tầng bước thẳng từ cửa ra vỉa "
        "hè hoặc vườn chung",
    "Thay thế — dãy nhà hướng ra lối đi chung có thể đưa hàng "
    "xóm qua cùng ghế":
        "Thay thế — dãy nhà hướng ra lối đi chung đưa hàng xóm "
        "qua cùng ghế, lối vườn hoặc chỗ chơi mỗi ngày",
}
for _de in ("de135", "de118"):
    for _sid, _sv in SRC[2026][_de]["stances"].items():
        for _sec in ("body1", "body2"):
            for _route, _lab in list(_sv.get("route_labels", {})
                    .get(_sec, {}).items()):
                if _lab in _LABEL_FIX:
                    route_label(2026, _de, _sid, _sec, _route,
                                _LABEL_FIX[_lab])
# de73 structure comma + de42/de73 meta structure (2026 alt).
for _de in ("de42", "de73"):
    for _sid, _sv in SRC[2026][_de]["stances"].items():
        for _sec in ("body1", "body2"):
            for _route, _slots in _sv.get(_sec, {}).items():
                for _slot, _r in _slots.items():
                    _st = _r.get("structure", "")
                    _new = _st.replace(
                        "argue that, [Chủ thể]",
                        "argue that [chủ thể]")
                    if "[Cụ thể hóa] chi tiết của nhánh vừa mở" in _new:
                        _new = ("[Chi tiết cụ thể] + "
                                "[mệnh đề bổ sung] — cụm then "
                                "chốt: " + _new.rsplit(
                                    "cụm then chốt: ", 1)[-1])
                    if _new != _st:
                        _r["structure"] = _new
                        touched.append((2026, _de, _sid, _sec,
                                        _route, _slot))
                        bump("alt_structure_meta")
# de97 feedback dangling: feedback from whom, on what.
replace_matching(2026, "de97",
    "This gives someone with an unreliable connection a "
    "practical way to continue learning and receive feedback.",
    en="This gives someone with an unreliable connection a "
       "practical way to continue learning and receive a "
       "tutor's feedback on submitted work.",
    vi="Cách này giúp người có kết nối thiếu ổn định vẫn có "
       "thể tiếp tục học và nhận phản hồi của giáo viên về bài "
       "đã nộp.",
    idea="Hệ quả: Người có kết nối thiếu ổn định vẫn học tiếp "
         "và nhận phản hồi của giáo viên về bài đã nộp",
    words=["unreliable connection", "tutor's feedback"],
    stances={"completely_disagree"})
# Structure wording must match the corrected propositions.
_STRUCT_FIX = [
    (2025, "de60", "perceived lack of aptitude",
     "a lack of natural ability for languages"),
    (2025, "de88", "will largely disappear by [mốc]",
     "will disappear by [mốc]"),
    (2026, "de78", "It is sometimes argued that",
     "Some people argue that"),
    (2026, "de87", "harmful details should be limited by law",
     "detailed reporting of crimes should be limited"),
    (2026, "de87", "should be limited by new laws",
     "should be limited"),
    (2026, "de103", "is a central benefit of",
     "is the main benefit of"),
]
for _y, _de, _old, _new in _STRUCT_FIX:
    for _sid, _sv in SRC[_y][_de]["stances"].items():
        _recs = []
        for _sec in ("intro", "conclusion"):
            _recs += [(_sec, None, _k, _r)
                      for _k, _r in _sv.get(_sec, {}).items()]
        for _sec in ("body1", "body2"):
            for _route, _slots in _sv.get(_sec, {}).items():
                _recs += [(_sec, _route, _k, _r)
                          for _k, _r in _slots.items()]
        for _sec, _route, _slot, _r in _recs:
            if _old in _r.get("structure", ""):
                _r["structure"] = _r["structure"].replace(
                    _old, _new)
                touched.append((_y, _de, _sid, _sec, _route,
                                _slot))
                bump("structure_wording")
# de47 intro2 major out; de61 alt planned break out (agree).
phrase_replace(2025, "de47",
    en_pairs=[("hosting major events like the Olympics or "
               "World Cup brings",
               "hosting an international sporting event such "
               "as the Olympics or World Cup brings")],
    vi_pairs=[("đăng cai các sự kiện lớn như Olympics hay World "
               "Cup mang lại",
               "đăng cai một sự kiện thể thao quốc tế như "
               "Olympics hay World Cup mang lại")],
    stances={"view_b_stronger"})
phrase_replace(2025, "de61",
    en_pairs=[("a planned break may interrupt the daily "
               "pressures that prevent a worker from recovering",
               "being unemployed may interrupt the daily "
               "pressures that prevent a worker from recovering"),
              ("A financially planned period without work can "
               "give someone time to complete intensive training",
               "Being unemployed can give someone time to "
               "complete intensive training")],
    vi_pairs=[("khoảng nghỉ có kế hoạch có thể cắt đứt áp lực "
               "hằng ngày đang ngăn người lao động phục hồi",
               "thất nghiệp có thể cắt đứt áp lực hằng ngày đang "
               "ngăn người lao động phục hồi"),
              ("Một thời gian không đi làm đã chuẩn bị tài chính "
               "có thể cho người lao động cơ hội hoàn thành khóa "
               "đào tạo chuyên sâu",
               "Thất nghiệp có thể cho người lao động cơ hội "
               "hoàn thành khóa đào tạo chuyên sâu")],
    stances={"largely_agree"})
# de88 intro1 all stances keeps students/teachers, paraphrased.
for _sid in SRC[2025]["de88"]["stances"]:
    set_rec(2025, "de88", _sid, "intro", None, "intro1",
        en="Some people predict that by 2050 traditional "
           "face-to-face classroom teaching between students "
           "and teachers will have disappeared.",
        vi="Một số người dự đoán dạy học trực tiếp truyền thống "
           "trên lớp giữa học sinh và giáo viên sẽ biến mất vào "
           "năm 2050.",
        idea="Diễn đạt lại đề: Một số người dự đoán dạy học trực "
             "tiếp truyền thống trên lớp giữa học sinh và giáo "
             "viên sẽ biến mất vào năm 2050",
        words=["face-to-face classroom teaching", "by 2050"])
    rebuild(2025, "de88", _sid)


# Tab3 frame typing corpus: however+adj/adv concessive is not
# however [opposing clause]; than+NP is not a clause; while+V-ing
# gerund is not a clause; de124 conclusion has no by+V-ing.
for _y in (2025, 2026):
    for _de, _topic in SRC[_y].items():
        for _sid, _sv in _topic["stances"].items():
            _recs = []
            for _sec in ("intro", "conclusion"):
                _recs += [(_sec, None, _k, _r)
                          for _k, _r in _sv.get(_sec, {}).items()]
            for _sec in ("body1", "body2"):
                for _route, _slots in _sv.get(_sec, {}).items():
                    _recs += [(_sec, _route, _k, _r)
                              for _k, _r in _slots.items()]
            for _sec, _route, _k, _r in _recs:
                _st = _r.get("structure", "")
                _new = _st
                if re.search(r"\bhowever (well|carefully|hard|much)\b",
                             _r["en"]):
                    _new = _new.replace(
                        "however [vế đối lập]",
                        "however + [tính từ/trạng từ + mệnh đề "
                        "nhượng bộ]")
                if "than its benefits" in _r["en"]:
                    _new = _new.replace(
                        "than [đối tượng so sánh]",
                        "than [cụm danh từ: đối tượng so sánh]")
                _new = _new.replace(
                    "while [cụm V-ing rút gọn đối chiếu/đồng thời]",
                    "while + V-ing [hành động đồng thời]")
                if "while helping to" in _r["en"]:
                    _new = _new.replace(
                        "while [mệnh đề đối chiếu/đồng thời]",
                        "while + V-ing [hành động đồng thời]")
                if (_y, _de) == (2026, "de124"):
                    _new = _new.replace(
                        "+ by + V-ing [cách thức]",
                        "with [cụm giới từ: cách thức]")
                if _new != _st:
                    _r["structure"] = _new
                    touched.append((_y, _de, _sid, _sec, _route, _k))
                    bump("frame_typing_structure")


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
