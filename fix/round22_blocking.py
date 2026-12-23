#!/usr/bin/env python3
"""Round-22 (audit round 16) DATA fixes. Own data only; no JS/docs.
Pipeline: python3 fix/round21_blocking.py && python3 fix/cloze_assembly.py && python3 fix/round3_exercises.py && python3 fix/round3b_frames.py && python3 fix/round7_vocab_hints.py && python3 fix/round10_tab3_data.py && python3 fix/round15_blocking.py && python3 fix/round16_blocking.py && python3 fix/round17_blocking.py && python3 fix/round18_blocking.py && python3 fix/round19_blocking.py && python3 fix/round20_blocking.py && python3 fix/round21_blocking.py && python3 fix/round22_blocking.py && node check.js
Idempotent: exact edits no-op once applied; corpus rules find nothing on rerun; sync/tab4/cloze/assembly repair deterministic.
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



tab4_chain_only = set()

def set_slot_all(year, de, stance, slot, **kw):
    n = 0
    for st, sec, route, sl in all_records(year, de, {stance} if stance else None):
        if sl == slot:
            before = json.dumps(rec(year, de, st, sec, route, sl), ensure_ascii=False, sort_keys=True)
            set_rec(year, de, st, sec, route, sl, **kw)
            if json.dumps(rec(year, de, st, sec, route, sl), ensure_ascii=False, sort_keys=True) != before:
                n += 1
    if n:
        bump(f"slot:{year}{de}:{slot}", n)
    return n

def set_en_match(year, de, old_en, **kw):
    return replace_matching(year, de, old_en, **kw)

def append_verdict(year, de, stance, slot, en_add, vi_add, idea, words, structure):
    for st, sec, route, sl in all_records(year, de, {stance}):
        if sl != slot:
            continue
        r = rec(year, de, st, sec, route, sl)
        if en_add.strip() in r["en"]:
            continue
        set_rec(year, de, st, sec, route, sl,
                en=r["en"].rstrip() + " " + en_add,
                vi=r["vi"].rstrip() + " " + vi_add,
                idea=idea, words=words, structure=structure)
        bump("append_verdict")

# ================= A exacts =================
set_slot_all(2025, 'de102', 'view_a_stronger', 'conclusion',
    en="On balance, although advertising can encourage dissatisfaction, its possible economic benefits carry greater weight than that social harm because it can stimulate economic growth and sustain modern market economies.",
    vi="Nhìn chung, mặc dù quảng cáo có thể khuyến khích sự bất mãn, lợi ích kinh tế có thể có của nó nặng hơn tác hại xã hội đó vì nó có thể kích thích tăng trưởng kinh tế và duy trì các nền kinh tế thị trường hiện đại.",
    idea="Khép lập luận: Lợi ích kinh tế có thể có của quảng cáo nặng hơn sự bất mãn mà nó khuyến khích",
    words=['economic benefits', 'carry greater weight', 'dissatisfaction', 'economic growth'],
    structure="On balance, although [chủ ngữ] can encourage [nội dung], [chủ ngữ] carry greater weight than [nội dung] because it can stimulate [nội dung] and sustain [nội dung].")
set_slot_all(2025, 'de94', 'completely_disagree', 'conclusion',
    en="I completely disagree that the money would be better spent on children's sport instead: elite athlete funding should be maintained because high-level success can create shared pride and support younger athletes.",
    vi="Tôi hoàn toàn không đồng ý rằng số tiền đó nên chuyển sang thể thao trẻ em: ngân sách cho vận động viên đỉnh cao cần được duy trì vì thành tích tốt có thể tạo niềm tự hào chung và hỗ trợ vận động viên trẻ.",
    idea="Khép lập luận: Hoàn toàn không đồng ý chuyển tiền sang thể thao trẻ em; duy trì ngân sách vận động viên đỉnh cao",
    words=['completely disagree', 'elite athlete funding', 'shared pride', 'younger athletes'],
    structure="I completely disagree that [chủ ngữ] would be better spent on [nội dung] instead: [chủ ngữ] should be maintained because [chủ ngữ] can create [nội dung] and support [nội dung].")
set_slot_all(2025, 'de52', 'largely_disagree', 'b2s1',
    en="However, I largely disagree that the disadvantages outweigh the benefits, because communication technology bridges distance and makes useful information more accessible.",
    vi="Tuy nhiên, tôi phần lớn không đồng ý rằng tác hại vượt lợi ích, vì công nghệ truyền thông rút ngắn khoảng cách và giúp thông tin hữu ích dễ tiếp cận hơn.",
    idea="Luận điểm chính: Phần lớn không đồng ý tác hại vượt lợi ích vì công nghệ rút ngắn khoảng cách và mở rộng tiếp cận thông tin",
    words=['largely disagree', 'bridges distance', 'more accessible'],
    structure="However, I largely disagree that [chủ ngữ] outweigh [nội dung], because [chủ ngữ] bridges [nội dung] and makes [nội dung] more accessible.")
set_slot_all(2025, 'de52', 'largely_disagree', 'conclusion',
    en="On balance, I consider the communication and information benefits more substantial than the disadvantages. Interruptions still need managing, but they do not outweigh those benefits.",
    vi="Xét tổng thể, tôi coi lợi ích liên lạc và thông tin lớn hơn tác hại. Sự gián đoạn vẫn cần được kiểm soát, nhưng không vượt qua những lợi ích đó.",
    idea="Khép lập luận: Lợi ích liên lạc và thông tin lớn hơn tác hại; gián đoạn cần kiểm soát nhưng không làm đảo ngược cân nhắc",
    words=['communication and information benefits', 'more substantial', 'Interruptions'],
    structure="On balance, I consider [nội dung] more substantial than [nội dung]. [chủ ngữ] still need managing, but they do not outweigh [nội dung].")
# de60 agree body1 no-force rewrite (primary cons1 + example; alt kept coherent by same slot names where present)
set_slot_all(2025, 'de60', 'agree', 'b1p2_de60_agree_body1_primary_cons1',
    en="If pupils are not compelled to learn a foreign language, those who choose it may do so with more motivation, while others can invest their effort in subjects where they feel capable.",
    vi="Nếu học sinh không bị ép học ngoại ngữ, những em lựa chọn môn này có thể học với động lực cao hơn, trong khi những em khác có thể đầu tư công sức vào các môn học mà các em cảm thấy mình có khả năng.",
    idea="Hệ quả: Không ép buộc giúp người chọn học ngoại ngữ có động lực hơn và người khác đầu tư vào môn phù hợp",
    words=['not compelled', 'choose it', 'invest their effort'],
    structure="If [chủ ngữ] are not compelled to learn [nội dung], those who choose it may do so with more [nội dung], while [chủ ngữ] can invest their effort in [nội dung] where they feel [nội dung].")
set_slot_all(2025, 'de60', 'agree', 'b1s5',
    en="For example, an older pupil who has struggled for years might choose a practical elective instead of continuing with a language that repeatedly undermines confidence.",
    vi="Ví dụ, một học sinh lớn đã gặp khó khăn nhiều năm có thể chọn môn thực hành tự chọn thay vì tiếp tục học một ngoại ngữ liên tục làm suy giảm sự tự tin.",
    idea="Ví dụ: Học sinh gặp khó khăn nhiều năm có thể chọn môn thực hành thay vì tiếp tục ngoại ngữ làm mất tự tin",
    words=['practical elective', 'instead of continuing', 'undermines confidence'],
    structure="For example, [chủ ngữ] who has struggled for years might choose [nội dung] instead of continuing with [nội dung] that repeatedly undermines [nội dung].")
# de87 distinct agree/disagree
set_slot_all(2026, 'de87', 'largely_agree', 'intro2',
    en="I largely agree that detailed reporting of crimes should be limited by a binding general rule: newspapers and television must withhold details that identify victims and must not give unverified allegations undue prominence, while still reporting facts that serve a clear public interest.",
    vi="Tôi phần lớn đồng ý rằng đưa tin chi tiết về tội phạm nên bị giới hạn bằng một quy tắc chung có tính ràng buộc: báo và truyền hình phải giữ lại chi tiết làm lộ danh tính nạn nhân và không được khiến cáo buộc chưa kiểm chứng được chú ý quá mức, đồng thời vẫn đưa thông tin phục vụ lợi ích công chúng rõ ràng.",
    idea="Lập trường của bài: Phần lớn đồng ý quy tắc chung ràng buộc giữ lại chi tiết lộ danh tính và cáo buộc chưa kiểm chứng",
    words=['binding general rule', 'withhold details', 'unverified allegations'],
    structure="I largely agree that [chủ ngữ] should be limited by [nội dung]: [chủ ngữ] must withhold [nội dung] and must not give [nội dung] undue prominence, while still reporting [nội dung].")
set_slot_all(2026, 'de87', 'largely_agree', 'b2s1',
    en="A binding general rule is needed because even apparently ordinary details can identify a victim, while prominent but unverified claims can damage a person's reputation.",
    vi="Cần một quy tắc chung có tính ràng buộc vì ngay cả chi tiết tưởng như bình thường cũng có thể làm lộ danh tính nạn nhân, trong khi cáo buộc nổi bật nhưng chưa kiểm chứng có thể làm hại danh tiếng của một người.",
    idea="Luận điểm chính: Quy tắc chung ràng buộc cần thiết vì chi tiết thường cũng lộ danh tính và cáo buộc chưa kiểm chứng hại danh tiếng",
    words=['binding general rule', 'identify a victim', 'unverified claims'],
    structure="[chủ ngữ] is needed because even [nội dung] can identify [nội dung], while [chủ ngữ] can damage [nội dung].")
set_slot_all(2026, 'de87', 'largely_agree', 'conclusion',
    en="I largely agree that detailed reporting of crimes in newspapers and on TV should be limited by a binding general rule withholding victim-identifying details and unverified allegations. Reporting that establishes a public-interest pattern or alerts people to a risk should remain possible.",
    vi="Tôi phần lớn đồng ý rằng đưa tin chi tiết về tội phạm trên báo và truyền hình nên bị giới hạn bằng một quy tắc chung có tính ràng buộc, giữ lại chi tiết làm lộ danh tính nạn nhân và cáo buộc chưa kiểm chứng. Việc đưa tin làm rõ một xu hướng vì lợi ích công chúng hoặc cảnh báo nguy cơ vẫn cần được thực hiện.",
    idea="Khép lập luận: Phần lớn đồng ý quy tắc chung ràng buộc giữ lại chi tiết lộ danh tính và cáo buộc chưa kiểm chứng",
    words=['binding general rule', 'victim-identifying details', 'unverified allegations'],
    structure="I largely agree that [chủ ngữ] should be limited by [nội dung] withholding [nội dung] and [nội dung]. [chủ ngữ] should remain possible.")
set_position(2026, 'de87', 'largely_agree',
    pos="Tôi phần lớn đồng ý rằng đưa tin chi tiết về tội phạm nên bị giới hạn bằng một quy tắc chung có tính ràng buộc: báo và truyền hình phải giữ lại chi tiết làm lộ danh tính nạn nhân và không khiến cáo buộc chưa kiểm chứng được chú ý quá mức, đồng thời vẫn đưa thông tin phục vụ lợi ích công chúng rõ ràng.",
    rebuild=True)
set_slot_all(2026, 'de87', 'largely_disagree', 'intro2',
    en="I largely disagree that detailed reporting of crimes in newspapers and on TV should be subject to a general limit. Editors should decide case by case, using editorial discretion to protect victims and avoid undue prominence for unverified allegations while reporting facts that serve a clear public interest.",
    vi="Tôi phần lớn không đồng ý rằng đưa tin chi tiết về tội phạm trên báo và truyền hình nên chịu một giới hạn chung. Biên tập viên nên quyết định theo từng trường hợp, dùng quyền tự quyết biên tập để bảo vệ nạn nhân và tránh khiến cáo buộc chưa kiểm chứng được chú ý quá mức, đồng thời đưa thông tin phục vụ lợi ích công chúng rõ ràng.",
    idea="Lập trường của bài: Phần lớn không đồng ý giới hạn chung; biên tập viên quyết định theo từng trường hợp",
    words=['general limit', 'case by case', 'editorial discretion'],
    structure="I largely disagree that [chủ ngữ] should be subject to [nội dung]. [chủ ngữ] should decide case by case, using [nội dung] to protect [nội dung] and avoid [nội dung].")
set_slot_all(2026, 'de87', 'largely_disagree', 'b1s1',
    en="Admittedly, graphic details about how a crime was committed can harm victims or prejudice trials, but that is a reason for editors to exercise discretion in specific cases, not for a general limit on detailed reporting.",
    vi="Phải thừa nhận rằng chi tiết gây sốc về cách thức thực hiện tội phạm có thể gây hại nạn nhân hoặc ảnh hưởng bất lợi tới xét xử, nhưng đó là lý do để biên tập viên tự quyết trong từng trường hợp cụ thể, không phải để đặt giới hạn chung đối với đưa tin chi tiết.",
    idea="Nhượng bộ phía không đồng ý: Chi tiết gây sốc cần tự quyết biên tập theo từng trường hợp, không cần giới hạn chung",
    words=['graphic details', 'exercise discretion', 'general limit'],
    structure="Admittedly, [chủ ngữ] can harm [nội dung] or prejudice [nội dung], but that is a reason for [chủ ngữ] to exercise discretion in [nội dung], not for [nội dung].")
set_slot_all(2026, 'de87', 'largely_disagree', 'conclusion',
    en="I largely disagree that detailed reporting of crimes in newspapers and on TV should face a general limit. Case-by-case editorial discretion can protect victims and restrain unverified allegations while preserving reporting that holds institutions to account and alerts people to a risk.",
    vi="Tôi phần lớn không đồng ý rằng đưa tin chi tiết về tội phạm trên báo và truyền hình nên chịu một giới hạn chung. Quyền tự quyết biên tập theo từng trường hợp có thể bảo vệ nạn nhân và kiềm chế cáo buộc chưa kiểm chứng, đồng thời giữ lại việc đưa tin buộc các tổ chức chịu trách nhiệm và cảnh báo nguy cơ cho mọi người.",
    idea="Khép lập luận: Phần lớn không đồng ý giới hạn chung; tự quyết biên tập theo từng trường hợp là đủ",
    words=['general limit', 'Case-by-case editorial discretion', 'unverified allegations'],
    structure="I largely disagree that [chủ ngữ] should face [nội dung]. [chủ ngữ] can protect [nội dung] and restrain [nội dung] while preserving [nội dung].")
set_position(2026, 'de87', 'largely_disagree',
    pos="Tôi phần lớn không đồng ý rằng đưa tin chi tiết về tội phạm trên báo và truyền hình nên chịu một giới hạn chung. Biên tập viên nên quyết định theo từng trường hợp bằng quyền tự quyết biên tập để bảo vệ nạn nhân và tránh khiến cáo buộc chưa kiểm chứng được chú ý quá mức, đồng thời giữ tự do đưa thông tin phục vụ lợi ích công chúng rõ ràng.",
    rebuild=True)
# de143
set_slot_all(2026, 'de143', 'largely_disagree', 'intro2',
    en="Although urban trees provide important public benefits, I largely disagree that planting trees in open urban spaces is more important than building more housing: on suitable open sites, housing normally outweighs additional planting, and the case is strongest where shortages are severe.",
    vi="Mặc dù cây xanh đô thị mang lại lợi ích công cộng quan trọng, tôi phần lớn không đồng ý rằng trồng cây ở không gian mở đô thị quan trọng hơn xây thêm nhà ở: trên các khu đất trống phù hợp, nhà ở thường nặng hơn việc trồng thêm cây, và lập luận này mạnh nhất nơi thiếu hụt nghiêm trọng.",
    idea="Lập trường của bài: Phần lớn không đồng ý ưu tiên trồng cây; nhà ở thường nặng hơn trên đất trống phù hợp",
    words=['urban trees', 'housing normally outweighs', 'suitable open sites'],
    structure="Although [chủ ngữ] provide [nội dung], I largely disagree that [chủ ngữ] is more important than [nội dung]: on [nội dung], [chủ ngữ] normally outweighs [nội dung].")
set_slot_all(2026, 'de143', 'largely_disagree', 'b2s1',
    en="Housing normally outweighs additional tree planting on suitable open sites because inadequate supply raises rents, overcrowding and homelessness, especially where shortages are severe.",
    vi="Nhà ở thường nặng hơn việc trồng thêm cây trên các khu đất trống phù hợp vì nguồn cung không đủ làm tăng tiền thuê, tình trạng quá tải và vô gia cư, đặc biệt nơi thiếu hụt nghiêm trọng.",
    idea="Luận điểm chính: Nhà ở thường nặng hơn trồng thêm cây trên đất trống phù hợp vì thiếu nhà gây thuê cao, quá tải và vô gia cư",
    words=['normally outweighs', 'suitable open sites', 'homelessness'],
    structure="[chủ ngữ] normally outweighs [nội dung] on [nội dung] because [chủ ngữ] raises [nội dung], [nội dung] and [nội dung].")
set_slot_all(2026, 'de143', 'largely_disagree', 'conclusion',
    en="I largely disagree that tree planting should take priority over housing. Existing green spaces perform valuable local functions, but on suitable open sites housing normally outweighs additional planting, most clearly where shortages are severe.",
    vi="Tôi phần lớn không đồng ý rằng trồng cây nên được ưu tiên hơn nhà ở. Không gian xanh hiện có thực hiện các chức năng địa phương quý giá, nhưng trên các khu đất trống phù hợp nhà ở thường nặng hơn việc trồng thêm cây, rõ nhất nơi thiếu hụt nghiêm trọng.",
    idea="Khép lập luận: Phần lớn không đồng ý ưu tiên trồng cây; nhà ở thường nặng hơn trên đất trống phù hợp",
    words=['take priority over housing', 'housing normally outweighs', 'suitable open sites'],
    structure="I largely disagree that [chủ ngữ] should take priority over [nội dung]. [chủ ngữ] perform [nội dung], but on [nội dung] [chủ ngữ] normally outweighs [nội dung].")
set_position(2026, 'de143', 'largely_disagree',
    pos="Mặc dù cây xanh đô thị mang lại lợi ích công cộng quan trọng, tôi phần lớn không đồng ý rằng trồng cây quan trọng hơn nhà ở: trên các khu đất trống phù hợp, nhà ở thường nặng hơn việc trồng thêm cây, và lập luận mạnh nhất nơi thiếu hụt nghiêm trọng.",
    rebuild=True)
# de86 tab1 + view_b
tab1(2026, 'de86', 1,
     en="The question is whether climate change creates more opportunities than problems for business, or whether the harm it causes is greater.",
     vi="Vấn đề là liệu biến đổi khí hậu tạo ra nhiều cơ hội hơn vấn đề cho doanh nghiệp, hay tác hại nó gây ra lớn hơn.",
     note="Giữ mỏ neo so sánh more: cơ hội nhiều hơn vấn đề/tác hại, không chỉ có cơ hội mới.")
set_slot_all(2026, 'de86', 'view_b_stronger', 'b2s1',
    en="For business generally, climate change creates more opportunities than problems because societies need technologies and services that reduce emissions or adapt to new conditions.",
    vi="Đối với doanh nghiệp nói chung, biến đổi khí hậu tạo ra nhiều cơ hội hơn vấn đề vì xã hội cần các công nghệ và dịch vụ giảm phát thải hoặc thích ứng với điều kiện mới.",
    idea="Luận điểm chính: Với doanh nghiệp nói chung, cơ hội nhiều hơn vấn đề vì nhu cầu công nghệ và dịch vụ thích ứng tăng",
    words=['more opportunities than problems', 'reduce emissions', 'adapt to new conditions'],
    structure="For [nội dung] generally, [chủ ngữ] creates more opportunities than problems because [chủ ngữ] need [nội dung] that reduce [nội dung] or adapt to [nội dung].")
set_slot_all(2026, 'de86', 'view_b_stronger', 'conclusion',
    en="Overall, for business generally, the opportunities created by climate change outweigh the harm: demand for products and services that avoid disruption or cut recurring energy costs can exceed the losses firms face. The disruption remains real, but it is the smaller side of the comparison.",
    vi="Nhìn chung, đối với doanh nghiệp nói chung, cơ hội do biến đổi khí hậu tạo ra lớn hơn tác hại: nhu cầu đối với sản phẩm và dịch vụ tránh gián đoạn hoặc giảm chi phí năng lượng định kỳ có thể vượt qua tổn thất doanh nghiệp đối mặt. Sự gián đoạn vẫn là vấn đề thực tế, nhưng là phía nhỏ hơn trong so sánh.",
    idea="Khép lập luận: Với doanh nghiệp nói chung, cơ hội lớn hơn tác hại dù gián đoạn vẫn thực tế",
    words=['opportunities', 'outweigh the harm', 'recurring energy costs'],
    structure="Overall, for [nội dung] generally, [chủ ngữ] outweigh the harm: [chủ ngữ] can exceed [nội dung]. [chủ ngữ] remains real, but it is [nội dung].")
set_position(2026, 'de86', 'view_b_stronger',
    pos="Dù biến đổi khí hậu gây rủi ro nghiêm trọng, đối với doanh nghiệp nói chung tôi coi cơ hội nó tạo ra lớn hơn tác hại, vì nhu cầu tránh gián đoạn và giảm chi phí năng lượng định kỳ mở ra thị trường rộng.",
    rebuild=True)
# de54 pronoun + cue
phrase_replace(2026, 'de54', en_pairs=[("share part of its harvest", "share part of their harvest"), ("of its harvest", "of their harvest")])
for stance, sec, route, slot in all_records(2026, 'de54'):
    r = rec(2026, 'de54', stance, sec, route, slot)
    w = [('share part of their harvest' if x == 'share part of its harvest' else
          'social interaction in densely populated areas' if x == 'social interaction in densely' else x) for x in r['words']]
    if w != r['words']:
        set_rec(2026, 'de54', stance, sec, route, slot, words=w)
# A corpus gating true cases
set_slot_all(2025, 'de97', 'largely_agree', 'conclusion',
    en="I largely support remaining in school until 18 to complete qualifications and broaden opportunities. Practical options alongside academic subjects still matter, but they are a way to make the extra years work well, not a condition for supporting them.",
    vi="Tôi phần lớn ủng hộ tiếp tục học tới 18 tuổi để hoàn thành bằng cấp và mở rộng cơ hội. Các lựa chọn thực hành bên cạnh môn học thuật vẫn quan trọng, nhưng đó là cách làm cho những năm học thêm hiệu quả, không phải điều kiện để ủng hộ chúng.",
    idea="Khép lập luận: Phần lớn ủng hộ học tới 18 tuổi; lựa chọn thực hành giúp hiệu quả chứ không phải điều kiện",
    words=['remaining in school until 18', 'qualifications', 'Practical options'],
    structure="I largely support [nội dung] until 18 to complete [nội dung] and broaden [nội dung]. [chủ ngữ] still matter, but they are [nội dung].")
set_slot_all(2025, 'de112', 'largely_agree', 'conclusion',
    en="In conclusion, I largely agree that science education deserves a larger share of investment. Other subjects still need a protected basic level, but that safeguard does not cancel the case for prioritising science.",
    vi="Kết lại, tôi phần lớn đồng ý rằng giáo dục khoa học xứng đáng nhận phần đầu tư lớn hơn. Các môn khác vẫn cần mức cơ bản được bảo vệ, nhưng biện pháp bảo vệ đó không làm mất cơ sở ưu tiên khoa học.",
    idea="Khép lập luận: Phần lớn đồng ý khoa học nhận phần đầu tư lớn hơn; bảo vệ môn khác không hủy ưu tiên này",
    words=['science education', 'larger share of investment', 'protected basic level'],
    structure="In conclusion, I largely agree that [chủ ngữ] deserves [nội dung]. [chủ ngữ] still need [nội dung], but that safeguard does not cancel [nội dung].")
set_position(2025, 'de112', 'largely_agree',
    pos="Phần lớn đồng ý giáo dục khoa học nhận phần ngân sách lớn hơn vì chi phí phòng thí nghiệm và đổi mới; các môn khác vẫn cần mức cơ bản được bảo vệ, nhưng điều đó không hủy ưu tiên cho khoa học.", rebuild=True)
set_slot_all(2025, 'de113', 'largely_agree', 'conclusion',
    en="In conclusion, I largely agree that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill. People who are already ill must still receive proper care, but prevention remains the higher priority.",
    vi="Kết lại, tôi phần lớn đồng ý rằng chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi để điều trị người đã bệnh. Người đã bệnh vẫn phải nhận chăm sóc tử tế, nhưng phòng bệnh vẫn là ưu tiên cao hơn.",
    idea="Khép lập luận: Phần lớn đồng ý phòng bệnh quan trọng hơn điều trị; chăm sóc người bệnh vẫn cần nhưng không đảo ưu tiên",
    words=['promoting a healthy lifestyle', 'more important than', 'proper care'],
    structure="In conclusion, I largely agree that [chủ ngữ] is more important than [nội dung]. [chủ ngữ] must still receive [nội dung], but [chủ ngữ] remains [nội dung].")
set_position(2025, 'de113', 'largely_agree',
    pos="Phần lớn đồng ý khuyến khích lối sống lành mạnh để phòng bệnh quan trọng hơn điều trị; người đã bệnh vẫn phải được chăm sóc tử tế, và quan trọng hơn không có nghĩa là chi nhiều tiền hơn cho mọi chương trình phòng bệnh.", rebuild=True)
set_slot_all(2026, 'de76', 'largely_agree', 'intro2',
    en="I largely agree that the benefits of a shared international language will continue to outweigh the disadvantages because English can keep reducing communication costs across borders. Local languages still matter and should be learned and used alongside it.",
    vi="Tôi phần lớn đồng ý rằng lợi ích của một ngôn ngữ quốc tế chung sẽ tiếp tục lớn hơn bất lợi vì tiếng Anh vẫn có thể giảm chi phí giao tiếp xuyên biên giới. Ngôn ngữ địa phương vẫn quan trọng và nên được học, sử dụng song song với nó.",
    idea="Lập trường của bài: Phần lớn đồng ý lợi ích ngôn ngữ chung lớn hơn bất lợi; ngôn ngữ địa phương vẫn được giữ song song",
    words=['shared international language', 'outweigh the disadvantages', 'communication costs'],
    structure="I largely agree that [chủ ngữ] will continue to outweigh [nội dung] because [chủ ngữ] can keep reducing [nội dung]. [chủ ngữ] still matter.")
set_slot_all(2026, 'de76', 'largely_agree', 'conclusion',
    en="I largely agree that the advantages will continue to outweigh the disadvantages. A shared language can keep making international collaboration and knowledge exchange easier, and the languages people use locally should continue alongside it rather than be displaced.",
    vi="Tôi phần lớn đồng ý lợi ích sẽ tiếp tục lớn hơn bất lợi. Ngôn ngữ chung có thể tiếp tục giúp hợp tác quốc tế và trao đổi kiến thức dễ hơn, và ngôn ngữ người ta dùng ở địa phương nên tiếp tục song song thay vì bị lấn át.",
    idea="Khép lập luận: Phần lớn đồng ý lợi ích lớn hơn bất lợi; ngôn ngữ địa phương tiếp tục song song",
    words=['outweigh the disadvantages', 'making international collaboration and knowledge exchange easier', 'the languages people use locally'],
    structure="I largely agree that [chủ ngữ] will continue to outweigh [nội dung]. [chủ ngữ] can keep making [nội dung] easier, and [chủ ngữ] should continue alongside it rather than be displaced.")
set_position(2026, 'de76', 'largely_agree',
    pos="Tôi phần lớn đồng ý lợi ích của một ngôn ngữ quốc tế chung sẽ tiếp tục lớn hơn bất lợi vì nó giảm chi phí giao tiếp xuyên biên giới; ngôn ngữ địa phương vẫn quan trọng và nên được giữ song song.", rebuild=True)
set_slot_all(2026, 'de127', 'largely_agree', 'intro2',
    en="Although universal free tuition requires substantial public funding, I largely agree that governments should cover course fees, because ability to study should not depend on family income.",
    vi="Mặc dù miễn học phí toàn diện đòi hỏi nguồn ngân sách công lớn, tôi phần lớn đồng ý rằng chính phủ nên trả học phí, vì khả năng học tập không nên phụ thuộc vào thu nhập gia đình.",
    idea="Lập trường của bài: Phần lớn đồng ý chính phủ trả học phí để khả năng học không phụ thuộc thu nhập gia đình",
    words=['universal free tuition', 'cover course fees', 'family income'],
    structure="Although [chủ ngữ] requires [nội dung], I largely agree that [chủ ngữ] should cover [nội dung], because [chủ ngữ] should not depend on [nội dung].")
set_slot_all(2026, 'de127', 'largely_agree', 'conclusion',
    en="I largely support full public payment of course fees. Removing fees lowers entry barriers for students who cannot pay upfront or are reluctant to borrow, and living-cost support should be funded as a separate need.",
    vi="Tôi phần lớn ủng hộ việc ngân sách công trả toàn bộ học phí. Miễn học phí giảm rào cản nhập học cho sinh viên không thể trả trước hoặc ngại vay, và hỗ trợ sinh hoạt nên được cấp kinh phí như một nhu cầu riêng.",
    idea="Khép lập luận: Phần lớn ủng hộ trả toàn bộ học phí; hỗ trợ sinh hoạt là nhu cầu riêng cần cấp kinh phí",
    words=['full public payment of course fees', 'entry barriers', 'living-cost support'],
    structure="I largely support [nội dung]. [chủ ngữ] lowers [nội dung] for [nội dung], and [chủ ngữ] should be funded as [nội dung].")
set_position(2026, 'de127', 'largely_agree',
    pos="Mặc dù miễn học phí toàn diện đòi hỏi ngân sách công lớn, tôi phần lớn đồng ý chính phủ nên trả học phí vì khả năng học tập không nên phụ thuộc vào thu nhập gia đình.", rebuild=True)
set_slot_all(2026, 'de131', 'largely_agree', 'conclusion',
    en="I largely favour additional investment in promoting healthy lifestyles because practical programmes can reduce avoidable demand for treatment. Essential care for people who are already ill must still be protected, but that duty does not remove the case for prevention.",
    vi="Tôi phần lớn ưu tiên đầu tư thêm vào việc thúc đẩy lối sống lành mạnh vì các chương trình thiết thực có thể giảm nhu cầu điều trị phòng tránh được. Việc chăm sóc thiết yếu cho người đang mắc bệnh vẫn phải được bảo đảm, nhưng nghĩa vụ đó không làm mất cơ sở của phòng bệnh.",
    idea="Khép lập luận: Phần lớn ưu tiên đầu tư lối sống lành mạnh; bảo đảm chăm sóc thiết yếu không hủy cơ sở phòng bệnh",
    words=['promoting healthy lifestyles', 'avoidable demand for treatment', 'Essential care'],
    structure="I largely favour [nội dung] because [chủ ngữ] can reduce [nội dung]. [chủ ngữ] must still be protected, but that duty does not remove [nội dung].")
# view stronger comparative dropped
set_slot_all(2025, 'de55', 'view_a_stronger', 'conclusion',
    en="On balance, a single global legal system would bring greater benefits than retaining separate national laws, by simplifying cross-border activity and strengthening universal rights, even though national legal traditions deserve consideration.",
    vi="Xét tổng thể, một hệ thống pháp luật toàn cầu duy nhất mang lại lợi ích lớn hơn việc giữ các hệ thống luật quốc gia riêng biệt, bằng cách đơn giản hóa hoạt động xuyên biên giới và củng cố các quyền phổ quát, dù truyền thống pháp lý quốc gia vẫn cần được cân nhắc.",
    idea="Khép lập luận: Hệ thống pháp luật toàn cầu duy nhất có lợi ích lớn hơn luật quốc gia riêng biệt",
    words=['single global legal system', 'greater benefits than', 'universal rights'],
    structure="On balance, [chủ ngữ] would bring greater benefits than [nội dung], by simplifying [nội dung] and strengthening [nội dung].")
set_slot_all(2025, 'de75', 'view_a_stronger', 'conclusion',
    en="On balance, smaller classes are more beneficial than larger classes for language learning because they improve interaction and feedback, even though class size is not the sole determinant of success.",
    vi="Xét tổng thể, lớp nhỏ có lợi hơn lớp lớn đối với việc học ngoại ngữ vì chúng cải thiện tương tác và phản hồi, dù sĩ số không phải yếu tố duy nhất quyết định thành công.",
    idea="Khép lập luận: Lớp nhỏ có lợi hơn lớp lớn nhờ tương tác và phản hồi tốt hơn",
    words=['smaller classes', 'more beneficial than larger classes', 'interaction and feedback'],
    structure="On balance, [chủ ngữ] are more beneficial than [nội dung] for [nội dung] because they improve [nội dung] and [nội dung].")
set_slot_all(2026, 'de58', 'view_b_stronger', 'conclusion',
    en="On balance, retaining printed books carries greater weight than relying on digital convenience alone, because printed books remain valuable for readers who prefer a physical reading experience, need device-independent access or wish to preserve culturally significant editions.",
    vi="Xét tổng thể, việc giữ sách in nặng hơn việc chỉ dựa vào sự tiện lợi của sách số, vì sách in vẫn có giá trị đối với người thích trải nghiệm đọc trực tiếp, cần sử dụng không phụ thuộc thiết bị hoặc muốn giữ những ấn bản có ý nghĩa văn hóa.",
    idea="Khép lập luận: Giữ sách in nặng hơn chỉ dựa vào tiện lợi sách số",
    words=['retaining printed books', 'greater weight than', 'device-independent access'],
    structure="On balance, [chủ ngữ] carries greater weight than [nội dung], because [chủ ngữ] remain valuable for [nội dung].")
append_verdict(2025, 'de40', 'view_a_stronger', 'conclusion',
    "On balance, that public value outweighs the case for relying on online information alone.",
    "Xét tổng thể, giá trị công cộng đó lớn hơn lập luận chỉ dựa vào thông tin trực tuyến.",
    "Khép lập luận: Thư viện công miễn phí có giá trị công cộng lớn hơn việc chỉ dựa vào thông tin trực tuyến",
    ['free public libraries', 'outweighs'], "On balance, [chủ ngữ] remain important because they provide [nội dung]. On balance, [chủ ngữ] outweighs [nội dung].")
append_verdict(2025, 'de44', 'view_a_stronger', 'conclusion',
    "On balance, those wider benefits outweigh the view that sport is merely a leisure activity.",
    "Xét tổng thể, những lợi ích rộng hơn đó lớn hơn quan điểm cho rằng thể thao chỉ là hoạt động giải trí.",
    "Khép lập luận: Lợi ích xã hội rộng hơn của thể thao lớn hơn quan điểm chỉ coi nó là giải trí",
    ['sport', 'outweigh'], "On balance, [chủ ngữ] has [nội dung] because [chủ ngữ] extend beyond [nội dung]. On balance, [chủ ngữ] outweigh [nội dung].")
append_verdict(2026, 'de59', 'view_a_stronger', 'conclusion',
    "On balance, those gains outweigh the risks when employers also plan for displaced workers.",
    "Xét tổng thể, những lợi ích đó lớn hơn rủi ro khi nhà tuyển dụng cũng có kế hoạch cho người lao động bị thay thế.",
    "Khép lập luận: Lợi ích của robot lớn hơn rủi ro khi có kế hoạch cho lao động bị thay thế",
    ['robots', 'outweigh the risks'], "Overall, [chủ ngữ] can support [nội dung]. On balance, [chủ ngữ] outweigh the risks when [chủ ngữ] also plan for [nội dung].")

# ================= B tab2 POS + minors =================
PREP_TAIL = {'of','for','to','from','on','in','with','by','at','among','between','against','over','under','into','through','without','within','about','as','than','towards','toward','upon','per','via'}
def head_noun(term):
    toks = re.findall(r"[A-Za-z][A-Za-z'-]*", term.lower())
    if not toks:
        return ''
    cut = len(toks)
    for i in range(1, len(toks)):
        if toks[i] in PREP_TAIL:
            cut = i
            break
    return toks[cut-1] if cut else toks[-1]
UNC_HEAD = {'news','integrity','ownership','bias','impact','influence','pressure','use','leave','access','ethics','money','research','evidence','information','knowledge','equipment','furniture','traffic','progress','advice','homework','machinery','scenery','luggage','baggage','poetry','vocabulary','grammar','pronunciation','health','wealth','safety','security','privacy','freedom','education','employment','unemployment','pollution','violence','crime','poverty','hunger','thirst','energy','electricity','water','air','land','space','time','work','training','housing','transport','tourism','technology','advertising','marketing','shopping','cooking','reading','writing','listening','speaking','learning','teaching','parenting','ageing','aging'}
SING_HEAD = {'range','pool','opportunity','variety','number','amount','level','rate','degree','type','kind','form','way','means','series','species','headquarters'}
VERB_TERMS = {'searching for life on other planets','sorting waste','limiting car use','studying the past','learning a foreign language','being rich','sorting recyclable materials'}
for p in ACAD['prompts']:
    for v in p['tab2_vocabulary']:
        term = v['term']; pos = v.get('pos',''); head = head_noun(term)
        new = None
        if term.lower() in VERB_TERMS:
            new = 'verb phrase'
        elif '[pl.]' in pos and head in UNC_HEAD:
            new = 'noun [U]' if term.lower() == 'ethics' else 'noun phrase [U]'
        elif '[pl.]' in pos and head in SING_HEAD:
            new = 'noun phrase'
        elif '[pl.]' in pos and head == 'owed':
            new = 'noun phrase [U]'
        if new and new != pos:
            v['pos'] = new; bump('tab2_pos')
# minors (idx1)
V(2025,'de69',7, en="Penalties can deter neglect.", vi="Chế tài có thể ngăn chặn việc bỏ mặc.")
V(2025,'de64',6, en="A humanitarian crisis can overwhelm local hospitals and food supplies.", vi="Một cuộc khủng hoảng nhân đạo có thể làm quá tải bệnh viện và nguồn lương thực địa phương.")
V(2025,'de100',12, en="Governments should introduce measures to reduce traffic congestion.", vi="Chính phủ nên đưa ra các biện pháp để giảm ùn tắc giao thông.")
V(2025,'de109',5, near_synonym_conditions="Caregivers đặc biệt phổ biến trong tiếng Anh Mỹ; carers là từ thường dùng trong tiếng Anh Anh. Professional carers là người được trả lương và/hoặc được đào tạo để chăm sóc.")
V(2026,'de4',6, vi="Bác sĩ, kỹ sư và các chuyên gia khác trong những nghề được quản lý không thể bù đắp việc thiếu chuyên môn kỹ thuật chỉ bằng sự thân thiện.")
V(2026,'de35',7, near_synonym_conditions="Limitations là giới hạn nói chung; constraints là ràng buộc có thể đến từ bên ngoài, nguồn lực, thời gian hoặc hoàn cảnh thực tế.")
V(2026,'de39',9, vi="Trang phục vừa thực tế vừa mang tính biểu tượng.")
V(2026,'de64',7, near_synonym_conditions="Maths skills là kỹ năng toán nói chung; numeracy là khả năng hiểu và dùng số trong đời sống hằng ngày.")
V(2026,'de67',10, en="Some people cannot rely on home access to the internet.", vi="Một số người không thể dựa vào việc truy cập internet tại nhà.")
V(2026,'de70',5, gloss="nhu cầu chăm sóc sát sao cho trẻ sơ sinh", en="The period after birth creates intensive care needs for the newborn at home.", vi="Giai đoạn sau sinh tạo ra nhu cầu chăm sóc sát sao cho trẻ sơ sinh tại nhà.", near_synonym_conditions="Ở đây intensive care needs là nhu cầu chăm sóc sát sao cho trẻ sơ sinh, không phải intensive care unit (đơn vị chăm sóc đặc biệt) trong bệnh viện.")
V(2026,'de94',12, near_synonym_conditions="Focus on entertainment nhấn mạnh giải trí và có thể làm nhẹ phần học tập; prioritise enjoyable visits đặt trải nghiệm thú vị lên trước nhưng vẫn có thể lồng ghép kiến thức.")
V(2025,'de50',2, near_synonym_conditions="Printed book nhấn mạnh bản in trên giấy đối lập bản điện tử; physical book nhấn mạnh cuốn sách cầm được trên tay. Trong ngữ cảnh này hai cụm gần như thay được cho nhau.")
V(2026,'de125',10, vi="Những người ủng hộ quan điểm tích cực hơn chỉ ra sự giúp đỡ thiết thực và các lựa chọn liên lạc có thể khiến cuộc sống hằng ngày của người cao tuổi ngày nay dễ dàng hơn cuộc sống của các thế hệ trước ở độ tuổi tương đương.")
V(2026,'de140',1, gloss="tham vọng cá nhân của mỗi người")
V(2026,'de18',2, pos="noun phrase [U]")

# ================= C idea corpus =================
IDEA_START = re.compile(r'^(Vì|Và|Nhưng|Còn|Chứ|Trong khi)\b')
def idea_core(idea):
    m = re.match(r'^[^:]{1,40}:\s*(.*)$', idea)
    return m.group(1) if m else idea
def gist_from_vi(vi, title):
    text = vi.strip().rstrip('.')
    # split sentences, prefer stance/verdict sentence if present
    sents = [s.strip() for s in re.split(r'\.\s+', text) if s.strip()]
    if len(sents) > 1:
        for s in sents:
            if re.search(r'(tôi|phần lớn|hoàn toàn|nhìn chung|xét tổng thể|kết lại|ủng hộ|đồng ý|không đồng ý|nặng hơn|lớn hơn|vượt)', s, re.I):
                text = s; break
        else:
            text = sents[0]
    # drop leading subordinate clause before first comma when marker present
    m = re.match(r'^(Mặc dù|Dù|Khi|Nếu|Vì|Do|Bởi vì|Trong khi|Đối với|Sau khi|Trước khi|Để)\b[^,;]{0,120},\s*(.+)$', text)
    if m and m.group(1) not in ('Trong khi','Đối với'):
        text = m.group(2)
    # compress: drop reason/example tails but keep verdict tails
    text = re.split(r',\s*(?:vì|bởi vì|do|chẳng hạn|ví dụ)\s+', text)[0]
    text = re.split(r'\s+(?:vì|bởi vì)\s+', text)[0] if len(text) > 150 else text
    # remove leading conjunctions repeatedly
    text = re.sub(r'^(Vì vậy|Do đó|Vì|Và|Nhưng|Còn|Chứ|Trong khi|Tuy nhiên|Mặt khác)\s+', '', text)
    text = text.strip(' ,;')
    if text:
        text = text[0].upper() + text[1:]
    if len(text) > 190:
        cut = text[:190].rsplit(' ',1)[0].rstrip(' ,;')
        text = cut
    prefix = (title or 'Ý chính').strip()
    if ':' in prefix:
        prefix = prefix.split(':')[0]
    return f"{prefix}: {text}"
def repair_ideas():
    n=0
    for year in (2025,2026):
        for de in SRC[year]:
            for stance,sec,route,slot in all_records(year,de):
                r=rec(year,de,stance,sec,route,slot)
                core=idea_core(r['idea'])
                if IDEA_START.match(core):
                    new=gist_from_vi(r['vi'], r.get('title'))
                    if IDEA_START.match(idea_core(new)):
                        new=f"{r.get('title','Ý chính')}: {idea_core(new).split(' ',1)[-1]}"
                    if new!=r['idea'] and new!=r['vi']:
                        r['idea']=new; touched.append((year,de,stance,sec,route,slot)); n+=1
    # handwriting
    for side,slots in HAND.items():
        for slot,r in slots.items():
            if not isinstance(r,dict) or 'idea' not in r: continue
            if IDEA_START.match(idea_core(r['idea'])):
                r['idea']=gist_from_vi(r['vi'], r.get('title')); n+=1; bump('hand_idea')
    bump('idea_fragment_repaired',n)
repair_ideas()
def fix_truncated_ideas():
    n=0
    for year in (2025,2026):
        for de in SRC[year]:
            for stance,sec,route,slot in all_records(year,de):
                r=rec(year,de,stance,sec,route,slot)
                core=idea_core(r['idea']); c=core.strip().lower().rstrip('.'); v=r['vi'].strip().lower().rstrip('.')
                if v.startswith(c) and len(c)<len(v) and not re.match(r'[,;:.]',v[len(c):]):
                    tail=r['vi'].strip()[len(core.strip()):].strip(' ,;.')
                    # take last clause of tail
                    parts=[x.strip() for x in re.split(r'[,;]\s+',tail) if x.strip()]
                    add=parts[-1] if parts else tail
                    if len(add)>90: add=add[:90].rsplit(' ',1)[0]
                    if add:
                        r['idea']=r['idea'].rstrip('.')+'; '+add[0].lower()+add[1:]
                        touched.append((year,de,stance,sec,route,slot)); n+=1
    bump('idea_truncated_fixed',n)
fix_truncated_ideas()
# exact idea hand fixes by EN substring
IDEA_EXACT = [
 ("Restricting substitutable short-haul flights", "Luận điểm chính: Hạn chế các chuyến bay ngắn có thể thay thế có thể thúc đẩy đầu tư vào lựa chọn phát thải thấp như đường sắt cao tốc"),
 ("Non-STEM subjects also create economic", "Luận điểm chính: Giới hạn các môn ngoài STEM trong phần ngân sách nhỏ hơn sẽ làm yếu phát triển quốc gia"),
 ("Many older people avoid exercise", "Luận điểm chính: Nhiều người cao tuổi tránh tập luyện vì sợ chấn thương và không chắc hoạt động nào an toàn"),
]
for year in (2025,2026):
    for de in SRC[year]:
        for stance,sec,route,slot in all_records(year,de):
            r=rec(year,de,stance,sec,route,slot)
            for frag,new in IDEA_EXACT:
                if frag in r['en'] and r['idea']!=new:
                    r['idea']=new; touched.append((year,de,stance,sec,route,slot)); bump('idea_exact_hand')
# guided handwriting ideas/structure
for side in ('positive','negative'):
    if side in HAND and 'b1s2' in HAND[side]:
        HAND[side]['b1s2']['idea']="Lý do trực tiếp: Tin nhắn, biểu mẫu và tài liệu hiện có thể được gõ, chỉnh sửa, sao chép và chia sẻ ngay lập tức"
if 'positive' in HAND:
    if 'intro2' in HAND['positive']:
        HAND['positive']['intro2']['idea']="Lập trường của bài: Công cụ số nhanh hơn và dễ chia sẻ hơn, và xu hướng này chủ yếu tích cực vì tiết kiệm thời gian trong học tập, hành chính và làm việc nhóm"
        HAND['positive']['intro2']['structure']="[chủ ngữ] increasingly type because [chủ ngữ] are faster and easier to share, and I see this shift as mainly positive because it saves time in study, administration and teamwork."
    if 'conclusion' in HAND['positive']:
        HAND['positive']['conclusion']['idea']="Khép lập luận: Viết tay suy giảm vì công cụ số nhanh hơn, dễ chia sẻ hơn và chủ yếu tích cực nhờ tiết kiệm thời gian"
        HAND['positive']['conclusion']['structure']="Overall, [chủ ngữ] is declining because [chủ ngữ] are faster and easier to share, and this is mainly a positive development because it saves time across study, administration and teamwork."
    if 'b2s3' in HAND['positive']:
        HAND['positive']['b2s3']['structure']="For example, [chủ ngữ] can revise [nội dung] and submit it online, while [chủ ngữ] updates [nội dung] instead of passing handwritten drafts around."

# ================= C words cues =================
CUE_MAP = {
 'supervisors helps the student compare':'Feedback from supervisors helps',
 'supervisors helps':'helps the student compare',
 'new water filter actually':'actually removes contaminants',
 'specific advert comes':'specific advert comes to mind',
 'safe make physical activity':'make physical activity seem risky',
 'wind generation use domestic resources':'use domestic resources',
 'wind generation use':'use domestic resources',
 'difficult to pass':'difficult to pass on',
 'argue that it':'argue that it can widen opportunity',
 'distributed according to family':'distributed according to family income',
 'time required for dangerous':'dangerous or exhausting tasks',
 'arts also convey moral':'convey moral and cultural meaning',
 'influencer content make certain choices':'make certain choices highly visible',
 'influencer content make':'make certain choices highly visible',
 'keep making international collaboration':'making international collaboration and knowledge exchange easier',
 'digital settings faster':'exploit new digital settings',
 'social interaction in densely':'social interaction in densely populated areas',
 'share part of its harvest':'share part of their harvest',
 'provided users place reasonable limits':'more substantial',
 'even though regular practice':'regular practice',
 'leave struggling pupils further':'leave struggling pupils further behind',
 'continued value for learning means the decline':'continued value for learning',
 'Travellers often depend':'depend on',
 'Vocational skills often depend':'depend on',
 'younger children still benefit':'benefit from',
}
def repair_cues_in_record(r):
    changed=False; out=[]
    for w in r.get('words',[]):
        nw=CUE_MAP.get(w,w)
        if nw!=w and nw.lower() in r['en'].lower():
            out.append(nw); changed=True
        else:
            out.append(w)
    # generic phrasal severed: cue ends depend/benefit/pass and next word particle
    FUNC_END={'whose','the','a','an','of','to','for','with','without','and','or','but','than','as','in','on','at','by','from','into','over','under','that','which','who','whom','when','where','while','because','although','if','so','such','more','most','less','very','not','no','their','its','his','her','our','your','my','this','these','those','is','are','was','were','be','been','being','can','could','may','might','should','would','will','do','does','did','have','has','had','both','either','neither','until','through','during','before','between','after','across','beyond','towards','toward','among','within','against','upon','per','via','since','despite','onto'}
    out2=[]
    for w in out:
        # trim leading conjunction severing
        toks=w.split()
        if toks and toks[0].lower() in ('and','or','but') and len(toks)>1:
            w=' '.join(toks[1:]); changed=True
        # extend while ending func word and next EN word exists
        for _ in range(4):
            toks=re.findall(r"[a-z][a-z'-]*",w.lower())
            if not toks or toks[-1] not in FUNC_END: break
            idx=r['en'].lower().find(w.lower())
            if idx<0: break
            after=r['en'][idx+len(w):]
            m=re.match(r"\s+([A-Za-z][A-Za-z'-]*)",after)
            if not m: break
            nw=w+' '+m.group(1)
            if nw.lower() not in r['en'].lower(): break
            w=nw; changed=True
        out2.append(w)
    if changed:
        # dedupe preserve order, keep verbatim
        seen=set(); ded=[]
        for w in out2:
            if w.lower() not in seen and w.lower() in r['en'].lower():
                seen.add(w.lower()); ded.append(w)
        if ded:
            r['words']=ded
    return changed
for year in (2025,2026):
    for de in SRC[year]:
        for stance,sec,route,slot in all_records(year,de):
            r=rec(year,de,stance,sec,route,slot)
            if repair_cues_in_record(r):
                touched.append((year,de,stance,sec,route,slot)); bump('cue_repaired')
for side,slots in HAND.items():
    for slot,r in slots.items():
        if isinstance(r,dict) and repair_cues_in_record(r):
            bump('hand_cue')

# ================= C/D structure corpus =================
FUNC = ['rather than','instead of','together with','before','beyond','rather','whenever','unlike']
def regen_frame(en):
    # keep function words/linkers/modals/comparatives, mask content spans
    toks=re.findall(r"[A-Za-z][A-Za-z'-]*|[.,;:!?]",en)
    keep={'although','though','while','whereas','because','since','as','if','when','whenever','once','unless','until','before','after','rather','than','instead','of','together','with','beyond','however','therefore','moreover','furthermore','nevertheless','admittedly','overall','finally','firstly','secondly','for','example','in','conclusion','on','balance','can','could','may','might','should','would','will','must','is','are','was','were','be','been','being','has','have','had','do','does','did','not','no','more','less','most','least','greater','better','worse','higher','lower','faster','slower','and','or','but','so','yet','that','who','which','where','to','from','by','at','into','through','without','within','about','against','between','among','over','under','despite','due','unlike','lead','leads','led','make','makes','made','help','helps','allow','allows','enable','enables','provide','provides','create','creates','cause','causes','reduce','reduces','increase','increases','improve','improves','support','supports','require','requires','depend','depends','rely','relies','focus','focuses','outweigh','outweighs','carry','carries','remain','remains','become','becomes','seem','seems'}
    out=[]; masking=False
    for t in toks:
        low=t.lower()
        if re.fullmatch(r'[.,;:!?]',t):
            if masking:
                out.append('[nội dung]'); masking=False
            out.append(t); continue
        if low in keep:
            if masking:
                out.append('[nội dung]'); masking=False
            out.append(t)
        else:
            masking=True
    if masking:
        out.append('[nội dung]')
    s=' '.join(out)
    s=re.sub(r'\s+([.,;:!?])',r'\1',s)
    s=re.sub(r'(\[nội dung\]\s*){2,}','[nội dung] ',s)
    return s.strip()
def structure_defective(r):
    en=r['en'].lower(); st=(r.get('structure') or '').lower()
    for f in FUNC:
        if re.search(r'\b'+re.escape(f)+r'\b',en) and not re.search(r'\b'+re.escape(f)+r'\b',st):
            return True
    # duplicated word before slot, phrase not in EN
    outside=re.sub(r'\[[^\]]*\]',' [] ',r.get('structure') or '')
    toks=[m.group(0).lower() for m in re.finditer(r"[A-Za-z][A-Za-z'-]*",outside)]
    # pattern X ... X [] handled in guard scan; here adjacent dup in anchors
    for i in range(len(toks)-1):
        if toks[i]==toks[i+1] and toks[i] not in ('had','that'):
            return True
    if re.search(r'\b(compare|fewer|arises|causes|delays)\b[^.]{0,60}\[[^\]]*\]\s*\1\b',st):
        return True
    if re.search(r'\b(faster|more|less|greater|better)\s*\[[^\]]*\]\s*than\b',st):
        return True
    return False
# exact structure hand fixes by EN substring -> structure
STRUCT_EXACT=[
 ("because specialist depth supports","On balance, [chủ ngữ] should be encouraged to focus on their main discipline rather than broaden their studies, because [chủ ngữ] supports [nội dung]."),
 ("because the independence and cross-cultural understanding it develops remain","[nội dung] before [nội dung] is [nội dung] more [tính từ bổ ngữ] than [nội dung] as [nội dung] for [nội dung], because [chủ ngữ] remain [nội dung] after [nội dung] has [nội dung]."),
 ("because specialist systems and successful role models can","[nội dung] from [nội dung] because [chủ ngữ] can [nội dung] beyond [nội dung], although [nội dung]."),
 ("because cars remain a major source of emissions and must also","I largely disagree that [chủ ngữ] should be discouraged rather than limiting car use, because [chủ ngữ] remain [nội dung]."),
 ("discouraged instead of restricting car use, because cars remain","While [chủ ngữ] has [nội dung], I largely disagree that [chủ ngữ] should be discouraged instead of restricting car use, because [chủ ngữ] remain [nội dung]."),
 ("because roads feel unsafe","[nội dung] because [chủ ngữ] are [nội dung] rather than [cụm danh từ]."),
 ("Educational content has value, but that does not erase","Câu 1: [chủ ngữ] can harm [nội dung]. Câu 2: [chủ ngữ] has value, but that does not erase [nội dung] of [nội dung]."),
 ("Offenders may shift to less protected targets","Câu 1: Although [chủ ngữ] prevents [nội dung], I largely disagree that [chủ ngữ] is likely to fall. Câu 2: [chủ ngữ] may shift to [nội dung] or exploit [nội dung] faster than [mệnh đề]."),
 ("advantages outweigh the disadvantages, because vehicle-free days reduce","Câu 1: It is true that [chủ ngữ] can inconvenience people and businesses that genuinely depend on [nội dung]. Câu 2: However, I believe [chủ ngữ] outweigh [nội dung], because [chủ ngữ] reduce [nội dung], [nội dung] and [nội dung]."),
 ("disadvantages outweigh the advantages because vehicle-free days can inconvenience","Câu 1: It is true that [chủ ngữ] can reduce [nội dung], [nội dung] and [nội dung]. Câu 2: However, I believe [chủ ngữ] outweigh [nội dung] because [chủ ngữ] can inconvenience people and businesses that genuinely depend on [nội dung]."),
 ("Feedback from supervisors helps","Feedback from supervisors helps [chủ ngữ] compare [nội dung] with [nội dung]."),
 ("require years of theoretical study together with","[chủ ngữ] require years of [nội dung] together with [nội dung] before [chủ ngữ] can practise safely."),
 ("all wild animals deserve","[chủ ngữ] argue that [chủ ngữ] deserve [nội dung] because [chủ ngữ] can suffer."),
 ("waiting until one species","Safeguarding [nội dung] can make [nội dung] more resilient rather than waiting until [chủ ngữ] is close to disappearing."),
 ("making fruits and vegetables cheaper","[chủ ngữ] argue that making [nội dung] cheaper is [nội dung] to improve [nội dung]."),
 ("their messages reach people","[chủ ngữ] helps [nội dung] select audiences by [nội dung], so their messages reach people who are more likely to be interested in [nội dung]."),
 ("qualities people associate","[chủ ngữ] can also shape [nội dung] people associate with [nội dung]."),
 ("rather than submit its output","[chủ ngữ] may acknowledge using [nội dung] rather than submit its output as [nội dung]."),
 ("their maturity deserves consideration","Because [chủ ngữ] are still developing [nội dung], their maturity deserves consideration when [chủ ngữ] respond to [nội dung]."),
 ("incarcerate someone convicted","[chủ ngữ] may incarcerate someone convicted of [nội dung] while arranging [nội dung] before release."),
 ("printed books are no longer needed","[chủ ngữ] argue that [chủ ngữ] are no longer needed because [chủ ngữ] can be stored electronically."),
 ("fewer career options","[chủ ngữ] may have fewer career options because [chủ ngữ] lack [nội dung]."),
 ("inconvenience people and businesses","Admittedly, [chủ ngữ] can inconvenience people and businesses that genuinely depend on [nội dung]."),
 ("improvement lies in the reduction","[chủ ngữ] lies in the reduction of [nội dung] spent on [nội dung]."),
 ("activity outside working hours","[chủ ngữ] provides opportunities to talk and build relationships without arranging another activity outside working hours."),
 ("confining them to the smaller share","[chủ ngữ] also create [nội dung], so confining them to [nội dung] would weaken [nội dung]."),
 ("same situation arises","[chủ ngữ] gives [nội dung] a response to draw on when [chủ ngữ] arises."),
 ("before an offence occurs","[chủ ngữ] can prevent [nội dung] before an offence occurs."),
 ("shared customs transmit","[chủ ngữ] should generally follow [nội dung] because shared customs transmit [nội dung] and [nội dung] across generations."),
 ("Unlike training or enforcement alone","Câu 1: [chủ ngữ] reduces [nội dung] during [nội dung]. Câu 2: Unlike [nội dung] alone, it removes [nội dung] altogether."),
 ("rather than decisions","[chủ ngữ] can reward [nội dung] rather than decisions that [nội dung]."),
 ("a lot of scientific research conducted today","Although [chủ ngữ] waste [nội dung], I largely disagree that [chủ ngữ] is a waste of time and money, since [chủ ngữ] can lead to [nội dung]."),
 ("where they feed","For example, protecting [nội dung] and [nội dung] where they feed can help [nội dung] set fruit, supporting both [nội dung] and [nội dung]."),
 ("whenever its priorities change","If [chủ ngữ] can change [nội dung] whenever [mệnh đề], [chủ ngữ] cannot count on [nội dung] as they would on [nội dung]."),
 ("A long study of river quality","[chủ ngữ] might produce [nội dung] that help [nội dung] plan [nội dung]."),
 ("self-directed online study may not","[chủ ngữ] also provide [nội dung] and [nội dung] that [chủ ngữ] may not reliably supply."),
 ("borrows heavily for stadiums and infrastructure","For example, [chủ ngữ] that borrows heavily for [nội dung] may be left servicing [nội dung] long after [chủ ngữ] has ended."),
 ("who misses a deadline","A student who [nội dung] can see how [chủ ngữ] affects people [nội dung]."),
 ("damages the environment","[chủ ngữ] that damages [nội dung] should be stopped where [chủ ngữ] depends on [nội dung], [nội dung] and [nội dung]."),
 ("safety rules, clear responsibility and worker support","Overall, [chủ ngữ] can support [nội dung] if [chủ ngữ], [chủ ngữ] and [chủ ngữ] ensure that [chủ ngữ] do not simply transfer risk to society."),
 ("erase the cognitive costs","[chủ ngữ] has value, but that does not erase [nội dung] of [nội dung]."),
 ("reducing financial barriers","I support [nội dung] because [chủ ngữ] can make [nội dung] and expand [nội dung]."),
 ("unlimited driving causes a range of problems","[chủ ngữ] has become essential to [nội dung], yet [chủ ngữ] causes a range of [nội dung]."),
 ("faster than many can retrain","[chủ ngữ] is displacing [nội dung] faster than [mệnh đề], so [chủ ngữ] is needed."),
 ("faster than institutions can respond","[chủ ngữ] may shift to [nội dung] or exploit [nội dung] faster than [mệnh đề]."),
 ("an office team updates one shared document","For example, [chủ ngữ] can revise [nội dung] and submit it online, while [chủ ngữ] updates [nội dung] instead of passing handwritten drafts around."),
]
for year in (2025,2026):
    for de in SRC[year]:
        for stance,sec,route,slot in all_records(year,de):
            r=rec(year,de,stance,sec,route,slot)
            for frag,st in STRUCT_EXACT:
                if frag in r['en']:
                    if r.get('structure')!=st:
                        r['structure']=st; touched.append((year,de,stance,sec,route,slot)); bump('structure_exact')
                    break
            else:
                if structure_defective(r):
                    new=regen_frame(r['en'])
                    if new and new!=r.get('structure') and new.lower()!=r['en'].lower():
                        r['structure']=new; touched.append((year,de,stance,sec,route,slot)); bump('structure_regen')


# generic frame-boundary repairs for check typing guards
FINITE_ANCHOR={'can','could','may','might','must','should','will','would','shall','is','are','was','were','has','have','cannot'}
for year in (2025,2026):
    for de in SRC[year]:
        for stance,sec,route,slot in all_records(year,de):
            r=rec(year,de,stance,sec,route,slot); st=r.get('structure') or ''; orig=st
            # because [NP] + non-finite anchor -> whole reason clause slot
            m=re.search(r'because \[([^\]]+)\]\s*([A-Za-z]*)',st)
            if m and m.group(1) in ('nội dung','chủ ngữ','cụm danh từ chủ ngữ') and m.group(2).lower() not in FINITE_ANCHOR:
                st=st[:m.start()]+'because [lý do]'+st[m.start()+len('because ')+len(m.group(1))+2:]
            st=st.replace('because [mệnh đề]','because [lý do]')
            st=st.replace('than [nội dung].','than [cụm danh từ].')
            st=st.replace('than [nội dung] is.','than [mệnh đề].')
            st=re.sub(r'\bat \[', '[', st)
            st=st.replace('may or may not [nội dung]','[nội dung]')
            st=st.replace('decide case by case','decide [nội dung]')
            if re.search(r'rather than [A-Za-z]+ing\b',r['en']):
                st=st.replace('rather than [cụm danh từ]','rather than [V-ing]')
            if len(re.findall(r'[.!?]\s+(?=[A-Z])',r['en']))>=1 and 'Câu 2:' not in st and (st.startswith('Câu 1:') or '. ' not in st):
                st='Câu 1: [mệnh đề]. Câu 2: [mệnh đề].'
            if st!=orig:
                r['structure']=st; touched.append((year,de,stance,sec,route,slot)); bump('structure_boundary')
            if 'case by case' in r.get('words',[]):
                r['words']=[('general limit' if w=='case by case' else w) for w in r['words']]
                touched.append((year,de,stance,sec,route,slot)); bump('cue_casebycase')

# ================= D assembly/cloze repair =================
def split_sentences(en):
    parts=re.split(r'(?<=[.!?])\s+(?=[A-Z])',en.strip())
    return [p for p in parts if p]
def chunk_sentence(sent):
    toks=sent.split()
    if len(toks)<=6:
        # split into 3 roughly
        n=max(3,min(6,len(toks)//2 or 3))
    else:
        n=5 if len(toks)>18 else 4
    # candidate boundaries: after comma/semicolon, before conjunction/subordinator/prep
    cand=[]
    for i in range(2,len(toks)-1):
        prev=toks[i-1].strip('.,;:').lower(); cur=toks[i].strip('.,;:').lower()
        score=0
        if toks[i-1].endswith((',', ';', ':')): score+=5
        if cur in ('and','but','or','yet','so','because','although','while','whereas','when','whenever','if','since','that','who','which','where','rather','instead','without','through','by','for','with','to'): score+=3
        if prev in ('and','but','or','the','a','an','of','to','for','with','such','who','that'): score-=10
        if score>0: cand.append((score,i))
    cand.sort(reverse=True)
    bounds=[]
    for score,i in cand:
        if all(abs(i-b)>=3 for b in bounds):
            bounds.append(i)
        if len(bounds)>=n-1: break
    if len(bounds)<2:
        step=max(2,len(toks)//3)
        bounds=[step,2*step]
    bounds=sorted(set(b for b in bounds if 1<=b<len(toks)))[:5]
    chunks=[]; start=0
    for b in bounds+[len(toks)]:
        text=' '.join(toks[start:b]).strip()
        if text: chunks.append(text)
        start=b
    # ensure 3-6 by splitting longest / merging shortest
    while len(chunks)<3:
        idx=max(range(len(chunks)),key=lambda i:len(chunks[i].split()))
        words=chunks[idx].split()
        if len(words)<2: break
        mid=len(words)//2
        chunks=chunks[:idx]+[' '.join(words[:mid]),' '.join(words[mid:])]+chunks[idx+1:]
    while len(chunks)>6:
        idx=min(range(len(chunks)-1),key=lambda i:len(chunks[i].split())+len(chunks[i+1].split()))
        chunks=chunks[:idx]+[chunks[idx]+' '+chunks[idx+1]]+chunks[idx+2:]
    return chunks
def role_for(text, idx, total):
    low=text.lower().strip(' .,;')
    first=low.split()[0] if low.split() else ''
    if first in ('however','admittedly','overall','therefore','moreover','furthermore','nevertheless','finally') or low.startswith('for example') or low.startswith('in conclusion') or low.startswith('on balance'):
        return 'linker'
    if first in ('although','though','because','since','when','whenever','if','while','whereas','once','unless','until'):
        return 'subordinate_clause'
    if first in ('and','but','or','yet','so') and idx>0:
        return 'main_clause'
    if idx==0:
        return 'subject_np'
    if re.search(r'\b(is|are|was|were|can|could|may|might|should|would|will|must|has|have|had)\b',low) and len(low.split())<=4:
        return 'verb_phrase'
    if first in ('through','without','by','for','with','in','on','at','from','into','rather','instead'):
        return 'adverbial'
    return 'complement' if idx==total-1 else 'main_clause'
def make_assembly(sent):
    texts=chunk_sentence(sent)
    chunks=[{'id':f'c{i+1}','role':role_for(t,i,len(texts)),'text':t} for i,t in enumerate(texts)]
    return {'chunks':chunks,'precedence':[[f'c{i+1}',f'c{i+2}'] for i in range(len(chunks)-1)],'movable':[],'equivalent':[]}
def assembly_ok(asm,en):
    sents=split_sentences(en)
    if asm is None:
        return False
    if isinstance(asm,list):
        if len(asm)!=len(sents): return False
        return all(assembly_ok(a,s) for a,s in zip(asm,sents))
    chunks=asm.get('chunks',[])
    if not (3<=len(chunks)<=6): return False
    joined=' '.join(c['text'] for c in chunks)
    norm=lambda x: re.sub(r'\s+([.,;:!?])',r'\1',re.sub(r'\s+',' ',x).strip().lower()).rstrip('.')
    return norm(joined)==norm(en)
EXACT_CHUNKS=[
 ("Whether the content children watch", ["Whether the content children watch on television","or the amount of time they spend watching television","has a greater influence on their behaviour","remains a subject of debate"]),
 ("young people who commit serious crimes should be punished", ["A common argument","is","that young people who commit serious crimes","should be punished in the same way as adults"]),
 ("minimum legal age for driving a car or motorbike", ["Some people","argue","that raising the minimum legal age for driving a car or motorbike","would be the best way to improve road safety"]),
 ("one global commercial code governed", ["For example,","if one global commercial code governed cross-border contracts,","a seller and buyer in different countries would know in advance","which rules on payment, delivery and liability applied to their agreement"]),
 ("much depends on decisions that individuals make", ["Once suitable options are available,","much depends on decisions","that individuals make repeatedly"]),
 ("A long study of river quality", ["A long study of river quality","might produce data","that help several towns plan their water supplies"]),
 ("who misses a deadline can see", ["A student","who misses a deadline","can see how that decision affects people","relying on their contribution"]),
 ("need for such support", None),
 ("meadows where they feed can help", ["For example,","protecting wild bees and the meadows where they feed","can help nearby fruit trees set fruit,","supporting both wildlife and local farmers"]),
 ("borrows heavily for stadiums and infrastructure", ["For example,","a host city that borrows heavily for stadiums and infrastructure","may be left servicing those debts","long after the event has ended"]),
 ("a handwritten note can add", ["Admittedly,","a handwritten note","can add a personal touch,","but that benefit matters mainly in personal messages","rather than everyday study or administration"]),
 ("Once the school stores its records in the portal, it can send", ["Once the school stores its records in the portal,","it","can send","the next round of forms through the same system with little additional work"]),
]
BAD_END={'who','which','whose','whom','where','such','a','an','the','this','those','another','some','other','each','most','and','or'}
def repair_one_assembly(asm,en):
    # exact chunks
    for frag,texts in EXACT_CHUNKS:
        if texts and frag in en and ' '.join(texts)==en:
            chunks=[{'id':f'c{i+1}','role':role_for(t,i,len(texts)),'text':t} for i,t in enumerate(texts)]
            if 'a handwritten note' in texts:
                chunks[texts.index('a handwritten note')]['role']='subject_np'
            if texts and texts[0].startswith('Once the school'):
                chunks[0]['role']='subordinate_clause'; chunks[1]['role']='subject_np'; chunks[2]['role']='verb_phrase'
            new={'chunks':chunks,'precedence':[[f'c{i+1}',f'c{i+2}'] for i in range(len(chunks)-1)],'movable':[],'equivalent':[]}
            if new!=asm:
                bump('assembly_exact')
            return new
    if not assembly_ok(asm,en):
        bump('assembly_rechunk')
        return make_assembly(en)
    # corpus merge bad endings / severed adjective-noun
    chunks=[dict(c) for c in asm['chunks']]
    movable=set()
    for m in asm.get('movable',[]):
        if isinstance(m,dict):
            for i in (m.get('ids') or [m.get('chunk') or m.get('id')]):
                if i: movable.add(i)
        else:
            movable.add(m)
    changed=True; guard=0
    while changed and guard<10:
        changed=False; guard+=1
        for i in range(len(chunks)-1):
            last=re.findall(r"[A-Za-z][A-Za-z'-]*",chunks[i]['text'])
            nxt=re.findall(r"[A-Za-z][A-Za-z'-]*",chunks[i+1]['text'])
            if not last or not nxt: continue
            bad = last[-1].lower() in BAD_END and not (last[-1].lower() in ('this','some') and chunks[i]['role'] in ('subject_np','complement'))
            # adjective severed: chunk ends adj, next is single noun verb_phrase etc.
            if chunks[i+1]['role']=='verb_phrase' and len(nxt)==1 and last[-1].lower() in ('handwritten','long','such','certain','specific'):
                bad=True
            if bad and len(chunks)>3 and chunks[i]['id'] not in movable and chunks[i+1]['id'] not in movable:
                chunks[i]={'id':chunks[i]['id'],'role':chunks[i]['role'],'text':chunks[i]['text']+' '+chunks[i+1]['text']}
                if 'handwritten note' in chunks[i]['text']:
                    chunks[i]['role']='subject_np'
                del chunks[i+1]; changed=True; bump('assembly_merge'); break
    def _bad_end(cs):
        return any(re.findall(r"[A-Za-z][A-Za-z'-]*",c['text']) and re.findall(r"[A-Za-z][A-Za-z'-]*",c['text'])[-1].lower() in BAD_END for c in cs[:-1])
    if _bad_end(chunks):
        bump('assembly_badend_rechunk')
        new_asm=make_assembly(en)
        return repair_one_assembly(new_asm,en) if new_asm!=asm else new_asm
    if chunks!=asm['chunks']:
        # renumber ids preserving order, rebuild precedence, drop movable/equivalent referencing removed
        old_ids=[c['id'] for c in chunks]
        for i,c in enumerate(chunks): c['id']=f'c{i+1}'
        return {'chunks':chunks,'precedence':[[f'c{i+1}',f'c{i+2}'] for i in range(len(chunks)-1)],'movable':[],'equivalent':[]}
    # label fixes
    for c in chunks:
        if c['text'].strip()=='and easier to share,' and c['role']=='main_clause':
            c['role']='complement'; bump('assembly_label')
        if c['text'].strip()=='and harder to search or store' and c['role']=='main_clause':
            c['role']='complement'; bump('assembly_label')
    if chunks!=asm['chunks']:
        new=dict(asm); new['chunks']=chunks; return new
    return asm
def repair_tab3():
    for p in ACAD['prompts']:
        for stance in p['stances'].values():
            for s in stance['slots']:
                repair_cues_in_record(s)
                if IDEA_START.match(idea_core(s['idea'])):
                    s['idea']=gist_from_vi(s['vi'],s.get('title'))
                core=idea_core(s['idea']); c=core.strip().lower().rstrip('.'); v=s['vi'].strip().lower().rstrip('.')
                if v.startswith(c) and len(c)<len(v) and not re.match(r'[,;:.]',v[len(c):]):
                    tail=s['vi'].strip()[len(core.strip()):].strip(' ,;.')
                    parts=[x.strip() for x in re.split(r'[,;]\s+',tail) if x.strip()]
                    add=parts[-1] if parts else tail
                    if len(add)>90: add=add[:90].rsplit(' ',1)[0]
                    if add: s['idea']=s['idea'].rstrip('.')+'; '+add[0].lower()+add[1:]
    for p in ACAD['prompts']:
        for stance in p['stances'].values():
            slots={s['slot']:s for s in stance['slots']}
            for t in stance['tab3_sentence_structure']:
                en=t.get('example_en') or (slots.get(t['slot'],{}).get('en',''))
                # cloze repair
                c=t.get('cloze')
                if c and isinstance(c,dict) and c.get('span'):
                    span=c['span']; text=span.get('text','')
                    if text and en[span.get('start',0):span.get('end',0)]!=text:
                        idx=en.find(text)
                        if idx>=0:
                            span['start']=idx; span['end']=idx+len(text); bump('cloze_offset')
                        else:
                            t['cloze']=None
                            t['clozeReasonVi']="Câu đã được biên tập lại nên không còn yếu tố cấu trúc an toàn để che mà không cắt giữa cụm cố định."
                            bump('cloze_nulled')
                    # variants guided
                    if c.get('span',{}).get('text')=='identify' and 'missing replies' in en and 'spot' not in c.get('answers',[]):
                        if 'spot' not in c.get('hintVi','').lower():
                            c['answers'].append('spot'); bump('cloze_variant_spot')
                    if c.get('span',{}).get('text')=='corrected' and 'searched and sent' in en and 'edited' not in c.get('answers',[]):
                        if 'edited' not in c.get('hintVi','').lower():
                            c['answers'].append('edited'); bump('cloze_variant_edited')
                # assembly repair
                asm=t.get('assembly')
                sents=split_sentences(en)
                if asm is None:
                    if 'assemblyReasonVi' not in t:
                        t['assembly']=[make_assembly(s) for s in sents] if len(sents)>1 else make_assembly(en)
                        bump('assembly_created')
                elif isinstance(asm,list):
                    if len(asm)!=len(sents):
                        t['assembly']=[make_assembly(s) for s in sents]; bump('assembly_rechunk')
                    else:
                        t['assembly']=[repair_one_assembly(a,s) for a,s in zip(asm,sents)]
                else:
                    if len(sents)>1:
                        t['assembly']=[make_assembly(s) for s in sents]; bump('assembly_rechunk')
                    else:
                        t['assembly']=repair_one_assembly(asm,en)
    for p in ACAD['prompts']:
        for stance in p['stances'].values():
            by={}
            for s in stance['slots']: by.setdefault(s['section'],[]).append(s)
            want=[]
            if by.get('intro'): want.append('Mở bài: '+' → '.join(s['vi'].rstrip('.') for s in by['intro'])+'.')
            for i,sec in [(1,'body1'),(2,'body2')]:
                if by.get(sec): want.append(f'Thân bài {i}: '+' → '.join(s['vi'].rstrip('.') for s in by[sec])+'.')
            if by.get('conclusion'): want.append('Kết bài: '+' → '.join(s['vi'].rstrip('.') for s in by['conclusion'])+'.')
            if want and stance['tab4_argument_chain']!=want:
                stance['tab4_argument_chain']=want; bump('tab4_chain_repaired')
    # guided overlay formula sync for b2s3 already via source? guided slots not in source de1 stance; fix directly
    p=PROMPTS.get((2026,'de1'))
    if p:
        for sid in ('guided-positive',):
            st=p['stances'].get(sid)
            if not st: continue
            for s in st['slots']:
                if s['slot']=='b2s3':
                    s['structure']="For example, [chủ ngữ] can revise [nội dung] and submit it online, while [chủ ngữ] updates [nội dung] instead of passing handwritten drafts around."
                if s['slot']=='b1s2':
                    s['idea']="Lý do trực tiếp: Tin nhắn, biểu mẫu và tài liệu hiện có thể được gõ, chỉnh sửa, sao chép và chia sẻ ngay lập tức"
                if s['slot']=='intro2':
                    s['idea']="Lập trường của bài: Công cụ số nhanh hơn và dễ chia sẻ hơn, và xu hướng này chủ yếu tích cực vì tiết kiệm thời gian trong học tập, hành chính và làm việc nhóm"
            for t in st['tab3_sentence_structure']:
                slot=next((s for s in st['slots'] if s['slot']==t['slot']),None)
                if slot:
                    t['formula']=slot['structure']; t['example_en']=slot['en']
        st=p['stances'].get('guided-negative')
        if st:
            for s in st['slots']:
                if s['slot']=='b1s2':
                    s['idea']="Lý do trực tiếp: Tin nhắn, biểu mẫu và tài liệu hiện có thể được gõ, chỉnh sửa, sao chép và chia sẻ ngay lập tức"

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


repair_tab3()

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
