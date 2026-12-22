#!/usr/bin/env python3
"""Round-18 (audit round 12) BLOCKING + minor data fixes.

Scope: 2025/2026 source + academic-v2 (tab1/tab2/slots/tab3/tab4/
position/label/route_labels) + handwriting.json (sync only).
No language-lab.js/index/docs, no commit. check.js guards match.

2025: de18 completely body1 opposite; de48 view_b vi/idea
responsibility + garbled analysis; de61 largely unbounded
primary; de32 sponsorship substitution. Minors extent/tab1
thesis append/tab4/de112 position.
2026: de66 tab1 body-order rule vs essay; de46 remain
unemployed vs planned break; de110 tab1 positive pitfall
shared; de118 tab1 internal notes; de141 label conditional;
tab4 meta conclusion systemic rebuild from actual conclusion
corpus + intro meta prefixes. Minors de117/de56 extent, de39,
de15, verbatim.
Tab2: de145 housing-costs substitution article, de113 health
promotion scope; minors curated/outdoor/outweigh/self-esteem/
recurring/expertise/temporary/crowd out/marketable/dietary.
Alt: de6/de29/de31 distinct alt second strand; de104
structured only; de151 dangerous; de88 largely conclusion
contradiction; minors de76 branch drift, de104 slot order.
Tab3 data: de2 frame subject, de60 outline subject, de113
future current needs nonsense.
Idempotent: exact-match edits no-op once applied; corpus rules
(tab4 rebuild, thesis-append strip, attestation, IPA) find
nothing on re-run.

Run: python3 fix/round18_blocking.py && python3 fix/cloze_assembly.py \
  && python3 fix/round3_exercises.py && python3 fix/round3b_frames.py \
  && python3 fix/round7_vocab_hints.py \
  && python3 fix/round10_tab3_data.py \
  && python3 fix/round15_blocking.py \
  && python3 fix/round16_blocking.py \
  && python3 fix/round17_blocking.py \
  && python3 fix/round18_blocking.py && node check.js
(round18 last so its propositions/tab3 data see final slot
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



# =====================================================================
# 2025 BLOCKING
# =====================================================================
# de18 completely_disagree body1: slots 3-5 of every route praised
# online learning (opposite). Rewrite as limits of access/pacing/
# distance provision; route labels follow.
_de18 = {
 "primary": [
  ("b1s3", "Working at one's own pace does not remove that problem: a child who has misunderstood a topic may simply repeat the same error more slowly.",
   "Học theo tốc độ riêng không xóa được vấn đề đó: trẻ đã hiểu sai một chủ đề có thể chỉ lặp lại cùng lỗi ấy chậm hơn.",
   "Tốc độ riêng không tự sửa hiểu sai", ["Working at one's own pace", "repeat the same error"]),
  ("b1s4", "Without a teacher present, there is also no reliable check that the child is studying at all rather than merely opening the material.",
   "Không có giáo viên hiện diện, cũng không có cách kiểm tra đáng tin cậy rằng trẻ thực sự học thay vì chỉ mở tài liệu.",
   "Không giáo viên thì không kiểm chứng được việc học", ["no reliable check", "merely opening the material"]),
  ("b1s5", "For example, a pupil left alone with recorded lessons may skip every difficult exercise and still appear to have completed the course.",
   "Ví dụ, học sinh học một mình với bài giảng ghi sẵn có thể bỏ qua mọi bài tập khó mà vẫn trông như đã hoàn thành khóa học.",
   "Ví dụ bỏ bài khó mà vẫn như hoàn thành", ["skip every difficult exercise", "appear to have completed"]),
 ],
 "g7_full_online_pacing": [
  ("b1g7_de18_completely_disagree_body1_online_pacing_3",
   "Revisiting a recorded explanation is not the same as being taught: the recording cannot see which step the child has misunderstood.",
   "Xem lại lời giải ghi sẵn không giống được dạy trực tiếp: bản ghi không thể thấy trẻ hiểu sai ở bước nào.",
   "Bản ghi không thấy bước hiểu sai", ["not the same as being taught", "cannot see which step"]),
  ("b1g7_de18_completely_disagree_body1_online_pacing_4",
   "Automated feedback, where it exists, marks answers right or wrong but cannot probe the reasoning behind a wrong answer as a teacher in the room can.",
   "Phản hồi tự động, nếu có, chỉ đánh dấu đúng sai chứ không truy được cách lập luận sau đáp án sai như giáo viên trong lớp.",
   "Phản hồi tự động không truy lập luận", ["Automated feedback", "probe the reasoning"]),
  ("b1g7_de18_completely_disagree_body1_online_pacing_5",
   "For example, a pupil who repeatedly misapplies an algebra rule may practise the error through a whole module before anyone notices.",
   "Ví dụ, học sinh liên tục áp dụng sai một quy tắc đại số có thể luyện tập chính lỗi đó suốt cả học phần trước khi có ai nhận ra.",
   "Ví dụ luyện tập chính lỗi đại số", ["practise the error", "before anyone notices"]),
 ],
 "g7_full_online_distance": [
  ("b1g7_de18_completely_disagree_body1_online_distance_3",
   "A remote specialist lesson still depends on a home that can provide a quiet room, a working device and an adult who ensures the child attends.",
   "Bài học chuyên môn từ xa vẫn phụ thuộc vào gia đình có phòng yên tĩnh, thiết bị hoạt động và người lớn bảo đảm trẻ tham gia.",
   "Học từ xa vẫn phụ thuộc điều kiện nhà", ["still depends on a home", "ensures the child attends"]),
  ("b1g7_de18_completely_disagree_body1_online_distance_4",
   "Where those conditions are absent, the same lesson that helps one child simply never reaches another, so access is not equal schooling.",
   "Khi thiếu những điều kiện đó, cùng bài học giúp một trẻ có thể không bao giờ đến được với trẻ khác, nên tiếp cận không phải là học ở trường ngang bằng.",
   "Thiếu điều kiện thì bài học không tới", ["never reaches another", "not equal schooling"]),
  ("b1g7_de18_completely_disagree_body1_online_distance_5",
   "For example, a rural pupil sharing one phone with siblings may miss the scheduled tutorial entirely, however good the teaching is.",
   "Ví dụ, học sinh vùng nông thôn dùng chung một điện thoại với anh chị em có thể bỏ lỡ hoàn toàn buổi hướng dẫn theo lịch, dù việc dạy có tốt đến đâu.",
   "Ví dụ dùng chung điện thoại bỏ buổi học", ["sharing one phone", "miss the scheduled tutorial"]),
 ],
}
for _route, _rows in _de18.items():
    for _slot, _en, _vi, _idea, _words in _rows:
        set_rec(2025, "de18", "completely_disagree", "body1", _route,
                _slot, en=_en, vi=_vi, idea=_idea, words=_words)
route_label(2025, "de18", "completely_disagree", "body1", "primary",
            "Chính — học theo tốc độ riêng không tự sửa hiểu sai và không kiểm chứng được việc học")
route_label(2025, "de18", "completely_disagree", "body1",
            "g7_full_online_pacing",
            "Thay thế 1 — bản ghi và phản hồi tự động không thấy được bước trẻ hiểu sai")
route_label(2025, "de18", "completely_disagree", "body1",
            "g7_full_online_distance",
            "Thay thế 2 — bài học từ xa vẫn phụ thuộc điều kiện tại nhà nên không ngang bằng cho mọi trẻ")
rebuild(2025, "de18", "completely_disagree")

# de48 view_b intro1 vi/idea turned ensure-access into main
# responsibility; tab1 analysis/pitfall garbled mixed wording.
set_rec(2025, "de48", "view_b_stronger", "intro", None, "intro1",
        vi="Việc cá nhân chịu trách nhiệm về sức khoẻ và chế độ ăn của chính mình, hay chính phủ nên bảo đảm công dân tiếp cận được thực phẩm và lối sống lành mạnh, vẫn là chủ đề tranh luận.",
        idea="Tranh luận: cá nhân tự chịu trách nhiệm hay chính phủ bảo đảm tiếp cận lành mạnh",
        words=["responsible for their own health and diet",
               "access to healthy food and lifestyles"])
_t48 = PROMPTS[(2025, "de48")]["tab1_paraphrase"]
for _i, _txt in enumerate([
        "Vế B không nói chính phủ chịu trách nhiệm thay cá nhân, mà bảo đảm khả năng tiếp cận thực phẩm và lối sống lành mạnh; diễn đạt lại thành chính phủ chịu trách nhiệm chính về sức khỏe của công dân là làm lệch vế B.",
        "Ý kiến riêng phải phân vai rõ: cá nhân làm phần nào, chính phủ làm phần nào, đồng thời thừa nhận rào cản thu nhập và môi trường.",
        "Nếu nghiêng về quan điểm B, đừng tuyệt đối hoá kiểu chỉ nhà nước mới làm được: cách nói đó mâu thuẫn với nhượng bộ về trách nhiệm cá nhân."]):
    if _t48["analysis"][_i] != _txt:
        _t48["analysis"][_i] = _txt
        bump("tab1_analysis")
for _i, _txt in enumerate([
        "Đổi bảo đảm khả năng tiếp cận thành chính phủ chịu trách nhiệm chính về sức khỏe của công dân.",
        "Tuyệt đối hoá chỉ nhà nước hoặc mọi người ở kết bài."]):
    if _t48["pitfalls"][_i] != _txt:
        _t48["pitfalls"][_i] = _txt
        bump("tab1_pitfall")
rebuild(2025, "de48", "view_b_stronger")

# de61 largely_agree unbounded primary: bound by the basic-needs
# exception (not a planned break); route labels lose planned-break.
set_rec(2025, "de61", "largely_agree", "intro", None, "intro2",
        en="While I acknowledge that employment provides income and opportunities, I largely agree that being unemployed is better than having a job one does not enjoy where essential living costs can still be met, because persistent dissatisfaction damages health, motivation and life outside work.",
        vi="Dù thừa nhận việc làm mang lại thu nhập và cơ hội, tôi phần lớn đồng ý rằng thất nghiệp tốt hơn có một công việc mình không thích khi các chi phí sinh hoạt thiết yếu vẫn được trang trải, vì bất mãn kéo dài gây hại sức khỏe, động lực và đời sống ngoài công việc.",
        idea="Phần lớn đồng ý khi chi phí thiết yếu vẫn được trang trải",
        words=["I largely agree", "essential living costs can still be met"])
set_rec(2025, "de61", "largely_agree", "conclusion", None, "conclusion",
        en="On balance, I largely agree that being unemployed is better than staying in a job one does not enjoy where essential living costs can still be met: lost income is a real cost, and unemployment that leaves basic needs unmet is the exception, but persistent dissatisfaction otherwise harms health, motivation and relationships every day the job continues.",
        vi="Xét tổng thể, tôi phần lớn đồng ý rằng thất nghiệp tốt hơn ở lại một công việc mình không thích khi các chi phí sinh hoạt thiết yếu vẫn được trang trải: mất thu nhập là chi phí thật, và thất nghiệp khiến nhu cầu cơ bản không được đáp ứng là ngoại lệ, nhưng ngoài trường hợp đó bất mãn kéo dài gây hại sức khỏe, động lực và các mối quan hệ mỗi ngày công việc còn tiếp diễn.",
        idea="Phần lớn đồng ý, ngoại lệ khi nhu cầu cơ bản không được đáp ứng",
        words=["I largely agree", "basic needs unmet is the exception"])
replace_matching(
    2025, "de61",
    "More importantly, persistent dissatisfaction can reduce quality of life, so protecting income is not the only consideration.",
    en="More importantly, where essential living costs can still be met, persistent dissatisfaction can reduce quality of life, so protecting income is not the only consideration.",
    vi="Quan trọng hơn, khi các chi phí sinh hoạt thiết yếu vẫn được trang trải, bất mãn kéo dài có thể làm giảm chất lượng sống, nên bảo vệ thu nhập không phải là điều duy nhất cần cân nhắc.",
    idea="Bất mãn kéo dài giảm chất lượng sống khi chi phí thiết yếu vẫn đủ",
    words=["essential living costs can still be met",
           "protecting income is not the only consideration"],
    stances={"largely_agree"})
route_label(2025, "de61", "largely_agree", "body2",
            "g7_n10_unemployment_health",
            "Thay thế 1 — thất nghiệp có thể cắt đứt áp lực hằng ngày đang ngăn người lao động phục hồi")
route_label(2025, "de61", "largely_agree", "body2",
            "g7_n10_unemployment_reskill",
            "Thay thế 2 — thời gian không đi làm có thể cho người lao động cơ hội hoàn thành khóa đào tạo chuyên sâu khó theo học khi làm toàn thời gian")
set_position(2025, "de61", "largely_agree",
             pos="Phần lớn đồng ý thất nghiệp tốt hơn công việc không thích khi chi phí sinh hoạt thiết yếu vẫn được trang trải; ngoại lệ là thất nghiệp khiến nhu cầu cơ bản không được đáp ứng.",
             rebuild=True)

# de32 sponsorship substitution: prompt subject is large companies
# using sports events to promote products. Sponsorship is only one
# promotional form; source sentences must not substitute it.
phrase_replace(2025, "de32",
    en_pairs=[
        ("corporate sponsorship has a negative impact on sport",
         "large companies using sports events to promote their products has a negative impact on sport"),
        ("a generally negative assessment of corporate sponsorship",
         "a generally negative assessment of large companies using sports events to promote their products"),
        ("Admittedly, corporate sponsorship provides important financial support for sport.",
         "Admittedly, the fees companies pay to promote their products at sports events provide important financial support for sport."),
        ("Corporate sponsorship provides important financial support for sport.",
         "The fees companies pay to promote their products at sports events provide important financial support for sport."),
        ("More importantly, corporate sponsorship can undermine",
         "More importantly, product promotion at sports events can undermine"),
        ("Corporate sponsorship can also expand the audience",
         "Product promotion at sports events can also expand the audience"),
        ("Sponsorship revenue enables sports bodies to invest",
         "Promotional fees enable sports bodies to invest"),
        ("Sponsorship revenue can finance",
         "Promotional fees can finance"),
        ("sponsorship helps cover costs",
         "promotional fees help cover costs"),
        ("Sponsorship can pay for equipment",
         "Promotional fees can pay for equipment"),
        ("sponsorship pressure can harm",
         "promotional pressure can harm"),
        ("Sponsorship deals may also force athletes",
         "Promotional contracts may also force athletes"),
        ("Sponsorship obligations may consume",
         "Promotional obligations may consume"),
        ("a large company's sponsorship to pay for",
         "a large company's promotional fees to pay for"),
        ("use sponsorship to pay for",
         "use promotional fees to pay for"),
        ("a sponsor’s contribution", "a company's promotional payment"),
        ("even if the sponsor also benefits from publicity",
         "even if the company also benefits from publicity"),
        ("a sponsor-friendly time", "a time chosen to suit advertisers"),
        ("A powerful sponsor may seek special treatment",
         "A powerful advertiser may seek special treatment"),
        ("one sponsored club", "one club favoured by advertisers"),
        ("a sequence of sponsor presentations",
         "a sequence of product presentations"),
        ("the sponsor’s message occupies",
         "the product message occupies"),
        ("prioritise sponsor interests over",
         "prioritise advertisers' interests over"),
        ("a sponsor may press for extra promotional appearances",
         "a company may press for extra promotional appearances"),
        ("Major sponsors fund promotion, broadcasting and events",
         "Large companies fund broadcasting and events in return for promotional exposure"),
        ("sponsor-funded streaming", "company-funded streaming"),
        ("A sponsor can pay for broadcasting",
         "A company buying promotional exposure can pay for broadcasting"),
        ("A sponsor could finance accessible highlights",
         "A company promoting its products at the event could finance accessible highlights"),
        ("because it finances sport and can expand",
         "because promotional fees finance sport and can expand"),
        ("because it finances competitions",
         "because promotional fees finance competitions"),
    ],
    vi_pairs=[
        ("tài trợ doanh nghiệp tác động tiêu cực đến thể thao",
         "việc các công ty lớn dùng sự kiện thể thao để quảng bá sản phẩm tác động tiêu cực đến thể thao"),
        ("đánh giá tiêu cực chung về tài trợ doanh nghiệp",
         "đánh giá tiêu cực chung về việc các công ty lớn dùng sự kiện thể thao để quảng bá sản phẩm"),
        ("tài trợ doanh nghiệp mang lại nguồn lực tài chính quan trọng",
         "khoản phí công ty trả để quảng bá sản phẩm tại sự kiện thể thao mang lại nguồn lực tài chính quan trọng"),
        ("tài trợ doanh nghiệp mang lại hỗ trợ tài chính quan trọng",
         "khoản phí công ty trả để quảng bá sản phẩm tại sự kiện thể thao mang lại hỗ trợ tài chính quan trọng"),
        ("tài trợ doanh nghiệp có thể làm tổn hại",
         "quảng bá sản phẩm tại sự kiện thể thao có thể làm tổn hại"),
        ("Tài trợ doanh nghiệp còn có thể mở rộng",
         "Quảng bá sản phẩm tại sự kiện thể thao còn có thể mở rộng"),
        ("Doanh thu tài trợ cho phép", "Phí quảng bá cho phép"),
        ("Doanh thu tài trợ có thể trang trải", "Phí quảng bá có thể trang trải"),
        ("tài trợ giúp trang trải những chi phí",
         "phí quảng bá giúp trang trải những chi phí"),
        ("Tài trợ có thể chi trả trang thiết bị",
         "Phí quảng bá có thể chi trả trang thiết bị"),
        ("áp lực tài trợ có thể hại", "áp lực quảng bá có thể hại"),
        ("Các hợp đồng tài trợ cũng có thể buộc",
         "Các hợp đồng quảng bá cũng có thể buộc"),
        ("Nghĩa vụ tài trợ có thể chiếm", "Nghĩa vụ quảng bá có thể chiếm"),
        ("dựa vào tài trợ của một công ty lớn để trả",
         "dựa vào phí quảng bá của một công ty lớn để trả"),
        ("dùng tiền tài trợ để trả", "dùng phí quảng bá để trả"),
        ("dùng khoản tài trợ để thay", "dùng khoản phí quảng bá để thay"),
        ("dù nhà tài trợ cũng được quảng bá",
         "dù công ty cũng được quảng bá"),
        ("giờ thuận lợi cho nhà tài trợ", "giờ được chọn để thuận lợi cho nhà quảng cáo"),
        ("Nhà tài trợ có thế lực có thể tìm kiếm ưu đãi",
         "Nhà quảng cáo có thế lực có thể tìm kiếm ưu đãi"),
        ("một câu lạc bộ được tài trợ", "một câu lạc bộ được nhà quảng cáo ưu ái"),
        ("giới thiệu hàng loạt nhà tài trợ", "giới thiệu hàng loạt sản phẩm"),
        ("thông điệp nhà tài trợ chiếm", "thông điệp sản phẩm chiếm"),
        ("ưu tiên lợi ích nhà tài trợ hơn", "ưu tiên lợi ích nhà quảng cáo hơn"),
        ("nhà tài trợ có thể gây sức ép để vận động viên tham gia thêm hoạt động quảng bá",
         "công ty có thể gây sức ép để vận động viên tham gia thêm hoạt động quảng bá"),
        ("Nhà tài trợ lớn tài trợ hoạt động quảng bá, phát sóng và sự kiện",
         "Các công ty lớn chi trả phát sóng và sự kiện để đổi lấy quyền quảng bá"),
        ("kinh phí truyền phát trực tuyến từ nhà tài trợ",
         "kinh phí truyền phát trực tuyến từ công ty quảng bá"),
        ("Nhà tài trợ có thể chi trả phát sóng",
         "Công ty mua quyền quảng bá có thể chi trả phát sóng"),
        ("Nhà tài trợ có thể tài trợ video điểm nhấn",
         "Công ty quảng bá sản phẩm tại sự kiện có thể chi trả video điểm nhấn"),
        ("vì nó hỗ trợ tài chính cho thể thao",
         "vì phí quảng bá hỗ trợ tài chính cho thể thao"),
        ("vì nó tài trợ giải đấu", "vì phí quảng bá trang trải giải đấu"),
    ])
# tab2: corporate sponsorship is a form, not the prompt subject.
V(2025, "de32", 2,
  near_synonym_conditions="Funding chỉ tiền; sponsorship là một hình thức quảng bá đổi lấy quyền hiển thị thương hiệu, không thay cho toàn bộ việc công ty lớn dùng sự kiện thể thao để quảng bá sản phẩm.",
  en="Corporate sponsorship is one way companies promote products at sports events.",
  vi="Tài trợ doanh nghiệp là một cách công ty quảng bá sản phẩm tại sự kiện thể thao.")
V(2025, "de32", 6,
  en="Promotional fees help finance athlete development.",
  vi="Phí quảng bá giúp trang trải phát triển vận động viên.")
V(2025, "de32", 10,
  en="Product promotion at events can expand audience reach.",
  vi="Quảng bá sản phẩm tại sự kiện có thể mở rộng phạm vi khán giả.")
V(2025, "de32", 12,
  en="Major events rely heavily on promotional fees.",
  vi="Các sự kiện lớn dựa nhiều vào phí quảng bá.")
rebuild(2025, "de32")

# =====================================================================
# 2026 BLOCKING
# =====================================================================
# de66 tab1 body-order rule contradicted the view_a essay (other
# view first, own view second). Rule: name views; order follows
# stance, not intro order.
_t66 = PROMPTS[(2026, "de66")]["tab1_paraphrase"]
for _i, _txt in enumerate([
        "Quan điểm A phủ định giá trị của lịch sử; quan điểm B khẳng định học quá khứ giúp hiểu hiện tại.",
        "Ba cách trả lời khác nhau: ý kiến tích hợp dùng lịch sử làm bối cảnh chứ không phải đáp án sẵn; nghiêng về A thì lịch sử ít hướng dẫn thực tiễn; nghiêng về B thì học quá khứ là thiết yếu.",
        "Thứ tự thân bài theo lập trường: phía yếu hơn hoặc phía đối lập trình bày trước, phía mình bảo vệ trình bày sau; thứ tự giới thiệu hai quan điểm ở mở bài không bắt buộc thứ tự thân bài, nhưng mỗi thân bài phải nêu tên quan điểm rõ ràng."]):
    if _t66["analysis"][_i] != _txt:
        _t66["analysis"][_i] = _txt
        bump("tab1_analysis")
for _i, _txt in enumerate([
        "Dùng supporters of this view hoặc supporters of the second view mà không nêu tên quan điểm: người đọc không biết thân bài đang bảo vệ phía nào.",
        "Nếu nghiêng về quan điểm A, đừng chỉ nói ưu tiên bằng chứng hiện tại: phải bảo vệ luận điểm lịch sử có ít hoặc không có gì để dạy chúng ta.",
        "Dịch has little to tell us thành chẳng có gì đáng nói."]):
    if _t66["pitfalls"][_i] != _txt:
        _t66["pitfalls"][_i] = _txt
        bump("tab1_pitfall")

# de46 remain unemployed is not a planned/temporary break.
set_rec(2026, "de46", "largely_agree", "intro", None, "intro2",
        en="I largely agree that many workers would rather remain unemployed than do a job they do not enjoy, because persistent dissatisfaction can damage health, motivation and life outside work.",
        vi="Tôi phần lớn đồng ý rằng nhiều người lao động thà thất nghiệp còn hơn làm một công việc họ không thích, vì bất mãn kéo dài có thể gây hại sức khỏe, động lực và đời sống ngoài công việc.",
        idea="Phần lớn đồng ý: thà thất nghiệp còn hơn việc không thích",
        words=["rather remain unemployed", "a job they do not enjoy"])
set_rec(2026, "de46", "largely_agree", "conclusion", None, "conclusion",
        en="On balance, I largely agree that many workers would rather remain unemployed than stay in a job they do not enjoy: lost income is a real cost, but persistent dissatisfaction can harm quality of life every day the job continues.",
        vi="Xét tổng thể, tôi phần lớn đồng ý rằng nhiều người lao động thà thất nghiệp còn hơn ở lại một công việc họ không thích: mất thu nhập là chi phí thật, nhưng bất mãn kéo dài có thể gây hại chất lượng sống mỗi ngày công việc còn tiếp diễn.",
        idea="Kết: thà thất nghiệp còn hơn việc không thích",
        words=["rather remain unemployed", "lost income is a real cost"])
replace_matching(
    2026, "de46",
    "Those costs can turn an intended short break into financial pressure if the search takes longer than expected.",
    en="Those costs are the price of remaining unemployed, and they grow if the search for a suitable job takes longer than expected.",
    vi="Những chi phí đó là cái giá của việc tiếp tục thất nghiệp, và chúng tăng lên nếu việc tìm một công việc phù hợp kéo dài hơn dự kiến.",
    idea="Chi phí của việc tiếp tục thất nghiệp tăng theo thời gian",
    words=["price of remaining unemployed", "takes longer than expected"],
    stances={"largely_agree"})
replace_matching(
    2026, "de46",
    "If attempts to improve the situation have failed, staying can prolong a pattern that a brief pause might interrupt.",
    en="If attempts to improve the situation have failed, staying can prolong a pattern that remaining unemployed would interrupt.",
    vi="Nếu các nỗ lực cải thiện tình hình đã thất bại, ở lại có thể kéo dài một vòng lặp mà việc tiếp tục thất nghiệp sẽ cắt đứt.",
    idea="Ở lại kéo dài vòng lặp bất mãn",
    words=["attempts to improve the situation have failed",
           "remaining unemployed would interrupt"],
    stances={"largely_agree"})
replace_matching(
    2026, "de46",
    "A budgeted period away from work can make those activities possible if the person has already identified a practical route into another role.",
    en="Remaining unemployed can make those activities possible, which is why some workers prefer it to a job that leaves no time to change direction.",
    vi="Tiếp tục thất nghiệp có thể giúp thực hiện những hoạt động đó, và đó là lý do một số người lao động thích thất nghiệp hơn một công việc không để lại thời gian đổi hướng.",
    idea="Thất nghiệp để lại thời gian đổi hướng",
    words=["Remaining unemployed", "leaves no time to change direction"],
    stances={"largely_agree"})
set_position(2026, "de46", "largely_agree",
             pos="Phần lớn đồng ý nhiều người lao động thà thất nghiệp còn hơn làm công việc không thích, vì bất mãn kéo dài gây hại sức khỏe, động lực và đời sống ngoài công việc.",
             rebuild=True)

# de110 tab1 pitfall assumed the positive stance but tab1 is shared
# with the negative stance.
_t110 = PROMPTS[(2026, "de110")]["tab1_paraphrase"]
for _i, _txt in enumerate([
        "Che mất phán quyết: câu nêu lập trường và kết bài phải ghi rõ xu hướng chủ yếu tích cực hay chủ yếu tiêu cực, cùng một phán quyết ở cả hai chỗ.",
        "Viết social networking platforms algorithms: sai ngữ pháp; thuật toán thuộc về nền tảng, phải dùng sở hữu hoặc mệnh đề quan hệ.",
        "Thêm chưa từng có: nâng mức khẳng định vượt quá bằng chứng về ảnh hưởng của mạng xã hội."]):
    if _t110["pitfalls"][_i] != _txt:
        _t110["pitfalls"][_i] = _txt
        bump("tab1_pitfall")

# de118 tab1 internal editorial notes are not learner pitfalls.
_t118 = PROMPTS[(2026, "de118")]["tab1_paraphrase"]
for _i, _txt in enumerate([
        "Thêm quan hệ tương phản mạnh vào một quan điểm khi đề chỉ đặt hai quan điểm cạnh nhau: quan hệ lập luận bị đổi.",
        "Điều kiện hóa cả hai quan điểm theo nơi chốn khiến cả hai cùng đúng tùy nơi: đó là ý kiến tích hợp, không phải nghiêng về A hay B.",
        "Đổi high-rise thành tall multi-storey: gồm cả nhà hai đến ba tầng của phía đối lập, làm mờ ranh giới hai quan điểm."]):
    if _t118["pitfalls"][_i] != _txt:
        _t118["pitfalls"][_i] = _txt
        bump("tab1_pitfall")

# de141 advantages label was conditional; essay verdict is not.
set_position(2026, "de141", "advantages_outweigh",
             label="Lợi ích lớn hơn bất lợi")

# =====================================================================
# TAB4 SYSTEMIC: rebuild every chain from actual slot vi (actual
# conclusion, no meta prefix, no intro gist/meta prefixes).
# =====================================================================
tab4_chain_only = set()
for _p in ACAD["prompts"]:
    for _sid in _p["stances"]:
        tab4_chain_only.add((_p["year"], _p["id"], _sid))
bump("tab4_rebuild_all", len(tab4_chain_only))

# =====================================================================
# MINORS: extent explicit (de117/de56 + 2025 sampled conclusions),
# de112 position, de39/de15, tab1 thesis append, verbatim.
# =====================================================================
replace_matching(
    2026, "de117",
    "While I acknowledge that a higher driving age may reduce some crashes among young drivers, I believe safer junctions, consistent enforcement and vehicle technology are more effective than an age rule alone.",
    en="While I acknowledge that a higher driving age may reduce some crashes among young drivers, I largely disagree that it is the best way to improve road safety, because safer junctions, consistent enforcement and vehicle technology are more effective than an age rule alone.",
    vi="Dù thừa nhận rằng nâng tuổi lái xe có thể giảm một số vụ tai nạn ở tài xế trẻ, tôi phần lớn không đồng ý rằng đó là cách tốt nhất cải thiện an toàn đường bộ, vì giao lộ an toàn hơn, việc thực thi quy định nhất quán và công nghệ trên xe hiệu quả hơn chỉ riêng quy định về tuổi.",
    idea="Phần lớn không đồng ý nâng tuổi là cách tốt nhất",
    words=["I largely disagree", "best way to improve road safety"],
    stances={"largely_disagree"})
replace_matching(
    2026, "de56",
    "While I acknowledge science's importance for technological progress, I believe balanced support across disciplines develops broader capabilities than a general rule giving science a larger share.",
    en="While I acknowledge science's importance for technological progress, I largely disagree that most government funding should be invested in teaching science subjects, because balanced support across disciplines develops broader capabilities.",
    vi="Dù thừa nhận khoa học quan trọng đối với tiến bộ công nghệ, tôi phần lớn không đồng ý rằng phần lớn kinh phí nhà nước nên dành cho dạy các môn khoa học, vì cân bằng nguồn lực giữa các lĩnh vực sẽ phát triển năng lực toàn diện hơn.",
    idea="Phần lớn không đồng ý dành đa số kinh phí cho khoa học",
    words=["I largely disagree", "most government funding"],
    stances={"largely_disagree"})
replace_matching(
    2026, "de56",
    "I oppose a general funding preference for science because decisions should consider specific needs and the economic, cultural and civic value created across disciplines.",
    en="I completely disagree with a general funding preference for science because decisions should consider specific needs and the economic, cultural and civic value created across disciplines.",
    vi="Tôi hoàn toàn không đồng ý với quy tắc mặc định dành ưu tiên kinh phí cho khoa học, vì cần cân nhắc nhu cầu cụ thể và những giá trị kinh tế, văn hóa, công dân mà nhiều lĩnh vực cùng tạo ra.",
    idea="Hoàn toàn không đồng ý quy tắc ưu tiên khoa học",
    words=["I completely disagree", "general funding preference for science"],
    stances={"completely_disagree"})
# 2025 extent conclusions for the sampled blocking prompts.
replace_matching(
    2025, "de18",
    "Schools remain necessary for most children because they provide guidance, socialisation and supervision, even though well-supported home study can replace some classroom functions for motivated learners.",
    en="I largely disagree that schools are no longer necessary: they remain necessary for most children because they provide guidance, socialisation and supervision, even though well-supported home study can replace some classroom functions for motivated learners.",
    vi="Tôi phần lớn không đồng ý rằng trường học không còn cần thiết: trường vẫn cần thiết với đa số trẻ vì chúng cung cấp hướng dẫn, xã hội hóa và giám sát, dù học tại nhà có hỗ trợ tốt có thể thay một số chức năng lớp học cho người học có động lực.",
    idea="Phần lớn không đồng ý trường không còn cần thiết",
    words=["I largely disagree", "necessary for most children"],
    stances={"largely_disagree"})
replace_matching(
    2025, "de18",
    "Schools remain necessary for all children: Internet access is a resource, but it cannot replace direct guidance, daily socialisation, supervision and safeguarding for any child.",
    en="I completely disagree that schools are no longer necessary: they remain necessary for all children, because Internet access is a resource that cannot replace direct guidance, daily socialisation, supervision and safeguarding for any child.",
    vi="Tôi hoàn toàn không đồng ý rằng trường học không còn cần thiết: trường vẫn cần thiết cho mọi trẻ, vì truy cập Internet là một nguồn tài nguyên không thể thay hướng dẫn trực tiếp, xã hội hóa hằng ngày, giám sát và bảo vệ cho bất kỳ trẻ nào.",
    idea="Hoàn toàn không đồng ý trường không còn cần thiết",
    words=["I completely disagree", "necessary for all children"],
    stances={"completely_disagree"})

# de112 position: clean Vietnamese, match essay scope.
set_position(2025, "de112", "largely_agree",
             pos="Phần lớn đồng ý giáo dục khoa học nhận phần ngân sách lớn hơn vì chi phí phòng thí nghiệm và đổi mới, với điều kiện các môn khác giữ mức cơ bản được bảo vệ.")
set_position(2025, "de112", "largely_disagree",
             pos="Phần lớn không đồng ý dành cho khoa học phần ngân sách lớn hơn như quy tắc chung; khoa học quan trọng nhưng chương trình cân bằng phục vụ phát triển quốc gia tốt hơn.")
set_position(2025, "de112", "completely_disagree",
             pos="Hoàn toàn không đồng ý dành cho khoa học phần ngân sách lớn hơn các môn khác; phát triển quốc gia cần chương trình cân bằng gồm các môn ngang nhau.")

# de39 minor: tab1 analysis shorthand -> learner sentences.
_t39 = PROMPTS[(2026, "de39")]["tab1_paraphrase"]
for _i, _txt in enumerate([
        "Thân bài 1 trả lời vì sao xu hướng xảy ra; thân bài 2 phán quyết xu hướng tích cực hay tiêu cực.",
        "Increasingly là xu hướng tăng dần, không phải mọi người đã bỏ trang phục truyền thống.",
        "Hai loại trang phục có thể cùng tồn tại: lựa chọn hằng ngày khác với trang phục cho dịp văn hóa."]):
    if _t39["analysis"][_i] != _txt:
        _t39["analysis"][_i] = _txt
        bump("tab1_analysis")
# de15 minor: paraphrase vi dropped attribution and added vì vậy.
tab1(2026, "de15", 0,
     vi="Theo một ý kiến, các chuyến bay đường dài không thiết yếu như du lịch, vốn tiêu thụ lượng nhiên liệu lớn và gây ô nhiễm, nên không được khuyến khích thay vì hạn chế sử dụng ô tô.")

# Tab1 thesis append: paraphrase must not append this-essay outline/
# thesis (that belongs in intro2). Strip corpus-wide, en+vi+note.
for _p in ACAD["prompts"]:
    for _t in _p["tab1_paraphrase"]["paraphrases"]:
        if "this essay" not in _t["en"]:
            continue
        _en = re.split(r"(?:;|, and|, so) this essay\b", _t["en"])[0]
        _vi = re.split(r"(?:;|, và|, vì vậy) bài viết\b", _t["vi"])[0]
        if _en == _t["en"] or _vi == _t["vi"]:
            missing.append(("thesis-append", _p["year"], _p["id"],
                            _t["en"][:60]))
            continue
        _t["en"] = _en.rstrip(" ,;") + "."
        _t["vi"] = _vi.rstrip(" ,;") + "."
        _note = _t["note"]
        _note = re.sub(r"Paraphrase \+ (báo trước|luận điểm chính)[^;.]*[;.]?\s*",
                       "", _note)
        _note = re.sub(r"Báo trước[^;.]*[;.]?\s*", "", _note)
        _note = re.sub(r"[^;.]*báo trước[^;.]*[;.]?\s*", "", _note)
        _note = re.sub(r"[^;.]*paraphrase nêu[^;.]*[;.]?\s*", "", _note,
                       flags=re.I)
        _note = _note.strip(" ;")
        if len(_note) < 25:
            _note = "Chỉ diễn đạt lại đề; hướng bài và phán quyết nằm riêng ở câu nêu lập trường."
        else:
            if not _note.endswith("."):
                _note += "."
            _note += " Chỉ diễn đạt lại đề, không kèm hướng bài."
        _t["note"] = _note
        bump("tab1_thesis_append_stripped")

# Verbatim paraphrases: near-copy of the question stem rewritten.
tab1(2025, "de7", 1,
     en="A country's success is often judged by economic progress alone, although other factors arguably deserve consideration too.",
     vi="Thành công của một quốc gia thường chỉ được đánh giá bằng tiến bộ kinh tế, dù có thể lập luận rằng các yếu tố khác cũng đáng được cân nhắc.",
     note="Judged by thay used to measure; alone làm rõ cách đánh giá chỉ dựa vào kinh tế.")
tab1(2025, "de34", 0,
     en="Prison is the usual response to crime in many countries, although some argue that better education would cut crime more effectively.",
     vi="Nhà tù là cách xử lý tội phạm thông thường ở nhiều quốc gia, dù một số người cho rằng giáo dục tốt hơn sẽ giảm tội phạm hiệu quả hơn.",
     note="Usual response thay most common response; cut crime giữ nghĩa giảm tội phạm.")
tab1(2025, "de40", 0,
     en="Free libraries in every town are supported by some, whereas others regard them as a waste of money in the Internet age.",
     vi="Thư viện miễn phí ở mọi thị trấn được một số người ủng hộ, trong khi người khác coi đó là lãng phí tiền trong thời đại Internet.",
     note="Đảo cấu trúc bị động; in the Internet age tóm lý do thông tin có sẵn trực tuyến.")
tab1(2025, "de55", 0,
     en="A single legal system for the whole world is favoured by some, whereas others prefer each country to keep its own laws.",
     vi="Một hệ thống pháp luật duy nhất cho toàn thế giới được một số người ủng hộ, trong khi người khác thích mỗi quốc gia giữ luật riêng.",
     note="Favoured by some đảo chủ thể; keep its own laws giữ quyền tự có luật.")
tab1(2025, "de60", 0,
     en="Children should not be forced to learn a foreign language at school, it is argued, since not every pupil has a natural aptitude for languages.",
     vi="Trẻ em không nên bị ép học ngoại ngữ ở trường, theo một ý kiến, vì không phải học sinh nào cũng có năng khiếu bẩm sinh về ngôn ngữ.",
     note="Natural aptitude thay natural ability; not every pupil giữ phạm vi some students.")
tab1(2025, "de83", 1,
     en="Advertisements may amuse or annoy people who nevertheless insist that such messages do not sway what they buy.",
     vi="Quảng cáo có thể làm người ta thích thú hoặc khó chịu, nhưng họ vẫn khẳng định những thông điệp đó không tác động đến việc họ mua gì.",
     note="Sway what they buy thay influence purchasing decisions; nevertheless giữ tương phản.")
tab1(2025, "de89", 0,
     en="Public transport deserves more government spending, some argue, whereas others see new roads as the best answer to congestion.",
     vi="Giao thông công cộng xứng đáng nhận thêm chi tiêu nhà nước, một số người cho rằng vậy, trong khi người khác xem đường mới là cách tốt nhất xử lý ùn tắc.",
     note="Deserves more spending đảo cấu trúc; best answer to congestion giữ so sánh nhất.")
tab1(2026, "de11", 0,
     en="With so much information available online, children can supposedly study at home just as effectively, making schools unnecessary.",
     vi="Với rất nhiều thông tin có sẵn trực tuyến, trẻ em được cho là có thể học tại nhà hiệu quả không kém, khiến trường học không còn cần thiết.",
     note="Supposedly giữ tính chất lập luận của đề; making schools unnecessary đặt kết luận ở cuối.")
tab1(2026, "de18", 0,
     en="Peer influence on young people is common, and whether its drawbacks exceed its benefits is debated.",
     vi="Ảnh hưởng của bạn bè đồng trang lứa lên người trẻ là phổ biến, và việc bất lợi của nó có vượt lợi ích hay không vẫn gây tranh luận.",
     note="Exceed thay outweigh; peer influence tóm peer pressure mà không mất chủ thể.")
tab1(2026, "de102", 0,
     en="Because competitive sport puts young people under emotional strain, some suggest barring them from such competitions.",
     vi="Vì thể thao thi đấu gây áp lực cảm xúc cho người trẻ, một số người đề xuất cấm họ tham gia các cuộc thi như vậy.",
     note="Emotional strain thay emotional stress; barring giữ nghĩa cấm tham gia.")
tab1(2026, "de111", 0,
     en="Moving goods and people pollutes heavily, and responsibility for tackling this is disputed between governments and individuals.",
     vi="Vận chuyển hàng hóa và con người gây ô nhiễm lớn, và trách nhiệm xử lý việc này gây tranh cãi giữa chính phủ và cá nhân.",
     note="Pollutes heavily thay is a major source of pollution; disputed giữ tranh luận trách nhiệm.")

tab1(2025, "de101", 0,
     en="Some people put more effort into their studies and jobs than others do.",
     vi="Một số người bỏ nhiều công sức vào học tập và công việc hơn những người khác.",
     note="Put more effort into thay work harder; giữ so sánh than others và hai bối cảnh học tập, công việc.")

# =====================================================================
# TAB2
# =====================================================================
# de145 housing costs substitution needs the article: reduce the
# cost of housing, not reduce cost of housing.
V(2026, "de145", 7, near_synonym="the cost of housing",
  near_synonym_conditions="Thay được khi thêm mạo từ: reduce housing costs thành reduce the cost of housing; housing costs số nhiều gồm thuê/mua và chi phí liên quan tùy ngữ cảnh.")
# de113 health promotion is broader than promoting a healthy
# lifestyle (also screening, vaccination, environments).
V(2025, "de113", 2,
  gloss="nâng cao sức khỏe cộng đồng (rộng hơn khuyến khích lối sống lành mạnh)",
  near_synonym_conditions="Không thay trực tiếp cho promoting a healthy lifestyle trong đề này: health promotion còn gồm sàng lọc, tiêm chủng và môi trường sống, ngoài phạm vi lối sống.",
  en="Health promotion includes screening and vaccination as well as lifestyle programmes.",
  vi="Nâng cao sức khỏe cộng đồng gồm sàng lọc và tiêm chủng cũng như các chương trình lối sống.")
phrase_replace(2025, "de113",
    en_pairs=[("Health promotion matters most because it stops illness",
               "Promoting a healthy lifestyle matters most because it stops illness"),
              ("Health promotion prevents pain, disability and early death",
               "Promoting a healthy lifestyle prevents pain, disability and early death"),
              ("Community-based health promotion can improve health",
               "Community programmes promoting a healthy lifestyle can improve health")],
    vi_pairs=[("Nâng cao sức khoẻ quan trọng nhất vì nó ngăn bệnh tật",
               "Khuyến khích lối sống lành mạnh quan trọng nhất vì nó ngăn bệnh tật"),
              ("Nâng cao sức khoẻ ngăn đau đớn, tàn tật và tử vong sớm",
               "Khuyến khích lối sống lành mạnh ngăn đau đớn, tàn tật và tử vong sớm")])
rebuild(2025, "de113")

# Tab2 minors (all occurrences of the named terms where flawed).
for _p in ACAD["prompts"]:
    for _v in _p["tab2_vocabulary"]:
        _t = _v["term"].lower()
        if _t == "self-esteem" or _t == "low self-esteem":
            _new = ("sự tự đánh giá giá trị bản thân" if _t == "self-esteem"
                    else "sự tự đánh giá thấp về giá trị bản thân")
            if _v["vi"] != _new:
                _v["vi"] = _new
                bump("vocab_self_esteem_gloss")
            _v["example_vi"] = _v["example_vi"].replace(
                "lòng tự trọng thấp", "sự tự đánh giá thấp về giá trị bản thân"
            ).replace("lòng tự trọng", "sự tự đánh giá giá trị bản thân")
        if _t.startswith("recurring"):
            _v["ipa_br"] = _v["ipa_br"].replace("rɪˈkʌrɪŋ", "rɪˈkɜːrɪŋ")
V(2025, "de41", 6,
  en="Curated narratives can help visitors question a single official account of the past.",
  vi="Các câu chuyện trưng bày được biên tuyển có thể giúp khách tham quan chất vấn một cách kể chính thức duy nhất về quá khứ.")
V(2026, "de67", 6,
  en="Curated information can help readers judge which sources deserve trust.",
  vi="Thông tin được chọn lọc có thể giúp người đọc đánh giá nguồn nào đáng tin.")
V(2025, "de43", 12,
  near_synonym_conditions="Open space là thuật ngữ quy hoạch cho đất trống hoặc công viên công cộng; outdoor space còn gồm sân và vườn riêng.",
  en="Residents value outdoor space for exercise and meeting neighbours.",
  vi="Cư dân coi trọng không gian ngoài trời để vận động và gặp gỡ hàng xóm.")
V(2026, "de118", 8,
  en="Access to outdoor space can improve residents' daily lives.",
  vi="Tiếp cận không gian ngoài trời có thể cải thiện đời sống hằng ngày của cư dân.")
V(2025, "de99", 9,
  en="For many families, the advantages outweigh the disadvantages.",
  vi="Với nhiều gia đình, lợi ích vượt trội hơn bất lợi.")
V(2025, "de47", 4,
  en="The costs of the scheme often outweigh its benefits.",
  vi="Chi phí của chương trình thường vượt lợi ích của nó.")
V(2026, "de35", 8,
  en="Sustained interest helps learners build the expertise a demanding job requires.",
  vi="Hứng thú bền bỉ giúp người học xây dựng chuyên môn mà một công việc đòi hỏi cao cần có.")
V(2026, "de70", 9, gloss="sự thay thế tạm thời (nhân sự hoặc dịch vụ)",
  en="The owner may pay for temporary cover while an employee is on leave.",
  vi="Chủ doanh nghiệp có thể trả tiền cho nhân sự thay thế tạm thời trong lúc một nhân viên nghỉ phép.")
V(2026, "de33", 11,
  en="Intensive training can crowd out time for play.",
  vi="Tập luyện cường độ cao có thể chiếm mất thời gian dành cho vui chơi.")
V(2026, "de108", 9, gloss="kỹ năng được nhà tuyển dụng cần đến",
  en="Schools should teach marketable skills alongside academic subjects.",
  vi="Trường học nên dạy các kỹ năng được nhà tuyển dụng cần đến bên cạnh các môn học thuật.")
V(2025, "de115", 4,
  en="Changes in dietary habits are raising demand for meat.",
  vi="Thay đổi trong thói quen ăn uống đang làm tăng nhu cầu thịt.")
V(2026, "de3", 2, gloss="kiểu ăn uống tổng thể")

# =====================================================================
# ALT ROUTES
# =====================================================================
# de6/de29/de31 distinct alt dropped the intro's second strand.
replace_matching(
    2025, "de6",
    "Frequent repetition of these convenient transactions can make daily waste accumulate even without an increase in food consumption.",
    en="Frequent repetition of these convenient transactions can make daily waste accumulate, especially where the packaging cannot be recycled locally.",
    vi="Việc lặp lại thường xuyên những giao dịch tiện lợi này có thể khiến rác hằng ngày tích tụ, nhất là nơi bao bì không tái chế được tại chỗ.",
    idea="Rác tích tụ, nhất là bao bì không tái chế tại chỗ",
    words=["daily waste accumulate", "cannot be recycled locally"],
    stances={"default"})
replace_matching(
    2025, "de6",
    "The possibility of reclaiming the deposit encourages returns while giving the business a supply of containers to wash and circulate.",
    en="The possibility of reclaiming the deposit encourages returns, while better recycling infrastructure is still needed for packaging that cannot be reused.",
    vi="Khả năng nhận lại tiền đặt cọc khuyến khích việc trả lại hộp đựng, trong khi hạ tầng tái chế tốt hơn vẫn cần cho bao bì không thể tái sử dụng.",
    idea="Trả hộp đựng cộng hạ tầng tái chế cho phần còn lại",
    words=["reclaiming the deposit", "recycling infrastructure is still needed"],
    stances={"default"})
replace_matching(
    2025, "de29",
    "Without timely support, opportunities to correct these patterns before serious harm occurs may be missed.",
    en="Without timely support, harmful peer influence can fill the gap left by weak adult guidance and reward further offending.",
    vi="Không có hỗ trợ kịp thời, ảnh hưởng xấu từ bạn bè có thể lấp khoảng trống do hướng dẫn yếu từ người lớn để lại và khuyến khích phạm tội thêm.",
    idea="Ảnh hưởng bạn bè lấp khoảng trống hướng dẫn",
    words=["harmful peer influence", "weak adult guidance"],
    stances={"default"})
replace_matching(
    2025, "de31",
    "If fewer young animals survive to maturity, the population may struggle to replace adults lost naturally.",
    en="If fewer young animals survive to maturity while poaching and overfishing continue to remove adults, the population may struggle to recover.",
    vi="Nếu ít con non sống tới trưởng thành trong khi săn trộm và đánh bắt quá mức tiếp tục loại bỏ con trưởng thành, quần thể có thể khó phục hồi.",
    idea="Mất con non cộng khai thác trực tiếp",
    words=["poaching and overfishing", "struggle to recover"],
    stances={"default"})
replace_matching(
    2025, "de31",
    "As these habitats recover, protected species may gain more suitable areas in which to survive and breed.",
    en="As these habitats recover inside protected reserves, stricter enforcement against poaching gives species safer areas in which to survive and breed.",
    vi="Khi các sinh cảnh này phục hồi trong khu bảo tồn, việc thực thi nghiêm hơn chống săn trộm cho các loài nơi an toàn hơn để sống và sinh sản.",
    idea="Phục hồi sinh cảnh cộng thực thi chống săn trộm",
    words=["protected reserves", "enforcement against poaching"],
    stances={"default"})
rebuild(2025, "de6", "default")
rebuild(2025, "de29", "default")
rebuild(2025, "de31", "default")

# de104 completely_disagree defended structured interviews only,
# contradicting its general claim. Body1 -> interviews in general.
_de104 = [
 ("primary", "b1s1",
  "Interviews in general, not only structured ones, can reveal how a candidate communicates and reasons about the work.",
  "Phỏng vấn nói chung, không chỉ phỏng vấn có cấu trúc, có thể cho thấy cách ứng viên giao tiếp và lập luận về công việc.",
  "Phỏng vấn nói chung cho thấy giao tiếp và lập luận",
  ["Interviews in general", "communicates and reasons"]),
 ("primary", "b1s2",
  "An interviewer can ask a candidate to explain a past decision and then follow up on anything that remains unclear.",
  "Người phỏng vấn có thể yêu cầu ứng viên giải thích một quyết định trước đây rồi hỏi tiếp bất cứ điểm nào chưa rõ.",
  "Hỏi tiếp điểm chưa rõ trong quyết định cũ",
  ["explain a past decision", "follow up"]),
 ("primary", "b1s3",
  "That exchange tests whether the candidate understands the actual demands of the role, not merely whether a written application sounds impressive.",
  "Cuộc trao đổi đó kiểm tra ứng viên có hiểu yêu cầu thực tế của vị trí hay không, không chỉ đơn xin việc viết có ấn tượng hay không.",
  "Trao đổi kiểm tra hiểu yêu cầu thực tế",
  ["actual demands of the role", "written application"]),
 ("primary", "b1s4",
  "Employers therefore gain direct evidence of judgement and communication before making an appointment.",
  "Nhà tuyển dụng vì vậy có bằng chứng trực tiếp về khả năng phán đoán và giao tiếp trước khi bổ nhiệm.",
  "Bằng chứng trực tiếp trước bổ nhiệm",
  ["direct evidence of judgement", "before making an appointment"]),
 ("primary", "b1s5",
  "For example, a manager who asks how a candidate handled a disagreement with a colleague can judge the answer against the teamwork the job requires.",
  "Ví dụ, nhà quản lý hỏi ứng viên đã xử lý bất đồng với đồng nghiệp thế nào có thể đánh giá câu trả lời theo yêu cầu làm việc nhóm của công việc.",
  "Ví dụ xử lý bất đồng với đồng nghiệp",
  ["handled a disagreement", "teamwork the job requires"]),
]
for _route, _slot, _en, _vi, _idea, _words in _de104:
    set_rec(2025, "de104", "completely_disagree", "body1", _route,
            _slot, en=_en, vi=_vi, idea=_idea, words=_words)
route_label(2025, "de104", "completely_disagree", "body1", "primary",
            "Chính — phỏng vấn nói chung cho thấy cách ứng viên giao tiếp và lập luận về công việc")
route_label(2025, "de104", "completely_disagree", "body1",
            "g7_n13_interview_structured_1",
            "Thay thế 1 — đưa cùng một tình huống công việc cho mọi ứng viên giúp so sánh câu trả lời theo tiêu chí liên quan dễ hơn")
# Alt structured routes keep their slots but must not be the only
# defence: their topic sentences are shared b1s1/b1s2 (now general).
rebuild(2025, "de104", "completely_disagree")

# de104 slot order: s5 before s4 in completely_agree body2 alt
# (and same class corpus-wide where marks run S1 S2 S3 S5 S4).
for _year in (2025, 2026):
    for _de, _p in SRC[_year].items():
        for _sid, _s in _p["stances"].items():
            for _sec in ("body1", "body2"):
                for _route, _slots in _s[_sec].items():
                    _marks = [r["mark"] for r in _slots.values()]
                    if _marks == ["S1", "S2", "S3", "S5", "S4"]:
                        _items = list(_slots.items())
                        _items[3], _items[4] = _items[4], _items[3]
                        _s[_sec][_route] = dict(_items)
                        bump("slot_order_fixed")
                        rebuild_tab4.add((_year, _de, _sid))
# Academic slots/tab3 order follows source representative route.
for _p in ACAD["prompts"]:
    for _sid, _st in _p["stances"].items():
        _order = {"intro": 0, "body1": 1, "body2": 2, "conclusion": 3}
        _sorted = sorted(
            _st["slots"],
            key=lambda s: (_order[s["section"]],
                           int(s["mark"][1:]) if s["mark"][1:].isdigit()
                           else 9))
        if _sorted != _st["slots"]:
            _st["slots"] = _sorted
            _pos = {s["slot"]: i for i, s in enumerate(_sorted)}
            _st["tab3_sentence_structure"] = sorted(
                _st["tab3_sentence_structure"],
                key=lambda t: _pos.get(t["slot"], 99))
            bump("acad_slot_order_fixed")

# de151 dangerous: minor offenders are not dangerous individuals.
replace_matching(
    2026, "de151",
    "Removing dangerous individuals from society prevents them from committing further crimes and provides justice to victims.",
    en="Removing offenders from society, including minor offenders, prevents further crimes during the sentence and provides justice to victims.",
    vi="Đưa người phạm tội ra khỏi xã hội, kể cả người phạm tội nhẹ, ngăn tội phạm thêm trong thời gian thi hành án và mang lại công lý cho nạn nhân.",
    idea="Cách ly cả người phạm tội nhẹ ngăn tái phạm trong án",
    words=["including minor offenders", "during the sentence"],
    stances={"view_a_stronger"})
rebuild(2026, "de151", "view_a_stronger")

# de88 largely_agree conclusion contradicted its concession.
replace_matching(
    2025, "de88",
    "I largely agree that traditional face-to-face classroom teaching between students and teachers will disappear by 2050, as supervision, practice and personal support move into guided online settings.",
    en="I largely agree that traditional face-to-face classroom teaching between students and teachers will disappear by 2050 as routine instruction moves online, even though some supervised and practical activities may still take place in person outside that classroom format.",
    vi="Tôi phần lớn đồng ý rằng dạy học trực tiếp truyền thống trong lớp giữa học sinh và giáo viên sẽ biến mất vào năm 2050 khi việc giảng dạy thường quy chuyển lên trực tuyến, dù một số hoạt động có giám sát và thực hành vẫn có thể diễn ra trực tiếp ngoài hình thức lớp học đó.",
    idea="Phần lớn đồng ý lớp truyền thống biến mất, thực hành trực tiếp còn ngoài lớp",
    words=["I largely agree", "routine instruction moves online"],
    stances={"largely_agree"})
rebuild(2025, "de88", "largely_agree")

# de76 branch drift (both years): alt branch must stay on strand.
replace_matching(
    2025, "de76",
    "Common approaches include discount campaigns, loyalty programmes, and online advertising designed to boost short-term purchases.",
    en="Common approaches include discount campaigns, loyalty programmes, wider distribution and targeted advertising.",
    vi="Các cách phổ biến gồm chiến dịch giảm giá, chương trình thân thiết, phân phối rộng hơn và quảng cáo có mục tiêu.",
    idea="Bốn cách: giảm giá, thân thiết, phân phối, quảng cáo mục tiêu",
    words=["discount campaigns", "wider distribution", "targeted advertising"],
    stances={"default"})
for _route, _slot, _en, _vi, _idea, _words in [
    ("editorial_2026_alternative", "b1_six_a_branch",
     "A minority language may also lose ground when schooling and media reward English while offering few materials in the local language.",
     "Một ngôn ngữ thiểu số cũng có thể mất vị thế khi trường học và truyền thông ưu ái tiếng Anh trong khi ít có tài liệu bằng ngôn ngữ địa phương.",
     "Ngôn ngữ thiểu số mất vị thế trong trường và truyền thông",
     ["minority language", "few materials in the local language"]),
    ("editorial_2026_alternative", "b1_six_a_detail",
     "Children then meet the family language mainly at home, while English carries the subjects and stories that shape their ambitions.",
     "Trẻ em khi đó chủ yếu gặp ngôn ngữ gia đình ở nhà, trong khi tiếng Anh mang các môn học và câu chuyện định hình tham vọng của chúng.",
     "Ngôn ngữ gia đình chỉ còn ở nhà",
     ["mainly at home", "shape their ambitions"]),
    ("editorial_2026_alternative", "b1_six_a_result",
     "That imbalance can weaken cultural expression as fewer young speakers learn to use the smaller language beyond everyday conversation.",
     "Sự mất cân bằng đó có thể làm yếu biểu đạt văn hóa khi ít người trẻ học dùng ngôn ngữ nhỏ hơn ngoài giao tiếp hằng ngày.",
     "Mất cân bằng làm yếu biểu đạt văn hóa",
     ["weaken cultural expression", "beyond everyday conversation"]),
]:
    for _sid, _sec in (("largely_agree", "body1"),
                       ("largely_disagree", "body2")):
        _slot2 = _slot if _sec == "body1" else _slot.replace("b1_", "b2_", 1)
        set_rec(2026, "de76", _sid, _sec, _route, _slot2,
                en=_en, vi=_vi, idea=_idea, words=_words)
    route_label(2026, "de76", "largely_agree", "body1", _route,
                "Thay thế — ngôn ngữ thiểu số mất vị thế khi trường học và truyền thông ưu ái tiếng Anh")
    route_label(2026, "de76", "largely_disagree", "body2", _route,
                "Thay thế — ngôn ngữ thiểu số mất vị thế khi trường học và truyền thông ưu ái tiếng Anh")
rebuild(2025, "de76", "default")
rebuild(2026, "de76")

# =====================================================================
# TAB3 DATA
# =====================================================================
# de2 (2026) frame subject: intro1 subject/frame mangled.
for _sid in SRC[2026]["de2"]["stances"]:
    set_rec(2026, "de2", _sid, "intro", None, "intro1",
            en="Whether art classes such as painting and drawing should be compulsory in high schools, given their importance to a child's development, remains a subject of debate.",
            vi="Việc các lớp nghệ thuật như hội họa và vẽ có nên bắt buộc ở trường trung học hay không, xét tầm quan trọng của chúng đối với sự phát triển của trẻ, vẫn là chủ đề tranh luận.",
            idea="Tranh luận nghệ thuật bắt buộc ở trung học",
            words=["art classes such as painting and drawing",
                   "compulsory in high schools"],
            structure="Whether [môn học] should be compulsory in [cấp học], given [tầm quan trọng], remains a subject of debate.")
rebuild(2026, "de2")
# de60 (2025) outline subject: assembly subject chunk cut mid-NP.
for _st in PROMPTS[(2025, "de60")]["stances"].values():
    for _t in _st["tab3_sentence_structure"]:
        if _t["example_en"].startswith("Time freed from a subject"):
            _t["assembly"] = {
                "chunks": [
                    {"id": "c1", "role": "subject_np",
                     "text": "Time freed from a subject a pupil finds demoralising"},
                    {"id": "c2", "role": "verb_phrase",
                     "text": "can be spent"},
                    {"id": "c3", "role": "complement",
                     "text": "developing a genuine strength,"},
                    {"id": "c4", "role": "relative_clause",
                     "text": "which may do more for their confidence and future prospects than years of reluctant language lessons."},
                ],
                "precedence": [["c1", "c2"], ["c2", "c3"], ["c3", "c4"]],
                "movable": [],
                "equivalent": [],
            }
            bump("tab3_de60_assembly_subject")
# de113 future current needs nonsense (alt slot).
phrase_replace(2025, "de113",
    en_pairs=[("reduces future current needs instead of only reacting to them",
               "reduces future treatment needs instead of only reacting to illness after it occurs")],
    vi_pairs=[("giảm nhu cầu hiện tại trong tương lai thay vì chỉ phản ứng với chúng",
               "giảm nhu cầu điều trị trong tương lai thay vì chỉ phản ứng sau khi bệnh đã xảy ra")])
rebuild(2025, "de113")

# de109 structure claimed a which-relative clause; the which-clauses
# are indirect questions governed by distort.
_r109 = rec(2026, "de109", "disadvantages_outweigh", "intro", None,
            "intro2")
set_rec(2026, "de109", "disadvantages_outweigh", "intro", None,
        "intro2", en=_r109["en"], vi=_r109["vi"],
        structure="Although [mệnh đề nhượng bộ], [lập trường + mức độ] + because [lý do] — cụm then chốt: greater disadvantages.")
rebuild(2026, "de109", "disadvantages_outweigh")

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
