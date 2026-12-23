#!/usr/bin/env python3
"""Round-41 HAND-EDIT fixes, source-2026 + handwriting only.

Owner order: rules scan for candidates only; final content is
hand-written per record.  No generation logic: every replacement
below is an exact hand-written value for a named record or an
exact hand-read cue, applied to every identical copy.
Owns ONLY 2026.json + handwriting.json (+ this script).  No
overlay/2025/JS/docs, no commit/push.  Idempotent.  Every cue of
every touched record asserted verbatim (word-boundary) in its EN.

Scope (base 024cf88).  Round35-B findings file was not present
at ~/workspace/.r35b/findings.md; each item verified in data:
(1) de3 subgroup narrowing: intro2 solutions only "during
ordinary working days" (people -> workers/working days) ->
"in everyday life".
(2) de5 intro quantifier drift: Q "Most urgent global
problems" (most = quantifier) became intro1 "the world's most
pressing shared crises" (superlative) in both stances ->
"most urgent global problems".  Tab1 paraphrase is overlay
slice: mirror needed there.
(3) de26 largely_agree conclusion narrowed the verdict to
reducing the gap "by raising low incomes" (intro is general)
-> method phrase removed.
(4) de44 largely_agree conclusion narrowed shopping to "many
planned purchases" -> general need/price/past-experience
guidance.  Tab1 dropping "some" is overlay slice.
(5) de58 view_a label "practical for most daily needs" vs
verdict "printed books are no longer needed": the stance label
is NOT in source (2026.json stances carry only body1/body2/
intro/conclusion/route_labels; route_labels are example gists).
It lives in overlay academic-v2.json
stances/view_a_stronger/label = "Quan diem A manh hon: ban
dien tu thuc te hon cho da so nhu cau hang ngay".  No source
edit; OVERLAY MIRROR: relabel to state the verdict, e.g.
"Quan diem A manh hon: sach in khong con can thiet trong ky
nguyen so" (with diacritics as in file).
(6) de129 default label causes-only, losing the
disadvantages-outweigh verdict: likewise overlay-owned
(academic-v2.json stances/default/label = "Nguyen nhan cac noi
ngay cang giong nhau"); source intro2/conclusion/body2 already
state disadvantages greater/outweigh.  No source edit; OVERLAY
MIRROR: e.g. "Nguyen nhan cac noi ngay cang giong nhau + bat
loi nang hon" (with diacritics).
(7) E alt cue de119: "scale often overwhelms housing" drops
the growth head and the coordinated object -> "growth at this
scale often overwhelms housing, transport and environmental
systems" (2 alt-route copies, source-owned words).
(8) Corpus scans 2026 + guided, hand-read every candidate:
- S1 intro1 quantifier vs question (92 unique intro1 with a
  quantifier; 61 set-mismatches read; superlative-most 4 read):
  all are paraphrase equivalents (some-people attribution,
  numerous/bulk/majority, every=all, most-important matching Q)
  except de5 fixed above; rejected.
- S3 subgroup term in intro2/conclusion absent from question
  (61 hits read): topic-inherent subgroups (jobs->workers/
  employees, schools->students, child->children/teachers,
  driving->drivers) or affected-group examples under a general
  verdict, except de3 above and de46 "many workers" for Q's
  "many people" in 4 verdict records (fixed to "many people";
  largely_disagree/completely_disagree already used people in
  the parallel records, proving the drift).
- S2 conclusion by-ing/many/some/planned/only (62 conclusions
  read): general verdict + mechanism/concession/exception
  except de26/de44 above and three same-class narrowings
  fixed below: de37 view_a conclusion duty only "by removing
  barriers" (body/intro broader: regulation, policy, obtain/
  identify) -> general duty with state-power reason; de75
  view_a conclusion "most practical tasks" vs intro/body
  "generally learn practical skills better" -> "in general";
  de148 largely_agree intro2+conclusion scope "in many
  consumer markets" -> removed (largely already hedges).
- Label losing verdict: source has no stance label field in
  any of 339 stances (verified); 1,380 route_labels are
  example gists, not verdict labels.  de58/de129 above are
  overlay-owned.
Guided handwriting read in full (positive+negative intro/
conclusion/body): verdicts general, quantifiers match, no
subgroup narrowing; unchanged.
OVERLAY NOTES (integrator, NOT edited here): mechanical sync
of changed source sentences/cues/VI -- de3 default intro2;
de5 intro1 (both stances) + Tab1 paraphrase must restore
most-quantifier; de26 largely_agree conclusion; de44
largely_agree conclusion (+ Tab1 "some" drop is overlay's);
de119 alt cue (2 copies); de46 intro2/conclusion x4; de37
view_a_stronger conclusion; de75 view_a_stronger conclusion;
de148 largely_agree intro2+conclusion; stance labels de58
view_a_stronger and de129 default as in (5)/(6).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["2026.json", "handwriting.json"]
DATA = {fn: json.loads((ROOT / fn).read_text(encoding="utf-8"))
        for fn in FILES}
D = DATA["2026.json"]
changes, missing, touched = [], [], []
DRY = "--dry-run" in sys.argv


def _set(path, rec, field, new):
    if rec.get(field) != new:
        rec[field] = new
        changes.append(f"{path} [{field}]")


def _rec(de, st, sec, rt, slot):
    sv = D[de]["stances"][st]
    if rt is None:
        return f"2026.json/{de}/stances/{st}/{sec}/{slot}", sv[sec][slot]
    return (f"2026.json/{de}/stances/{st}/{sec}/{rt}/{slot}",
            sv[sec][rt][slot])


def _all_recs(de=None):
    for tid, t in D.items():
        if de and tid != de:
            continue
        for st, sv in t["stances"].items():
            for sec in ("body1", "body2", "intro", "conclusion"):
                for k, val in sv.get(sec, {}).items():
                    if isinstance(val, dict) and "en" in val:
                        yield _rec(tid, st, sec, None, k)
                    elif isinstance(val, dict):
                        for slot, s in val.items():
                            if isinstance(s, dict) and "en" in s:
                                yield _rec(tid, st, sec, k, slot)


def R(de, st, sec, rt, slot, **fields):
    path, r = _rec(de, st, sec, rt, slot)
    for f, v in fields.items():
        _set(path, r, f, list(v) if f == "words" else v)
    touched.append((path, r))


def CUE(old, new, de=None):
    """Hand-written cue completion, every identical copy."""
    hits = 0
    for path, r in _all_recs(de):
        if old in r["words"]:
            words = list(r["words"])
            words[words.index(old)] = new
            _set(path, r, "words", words)
            touched.append((path, r))
            hits += 1
        elif new in r["words"]:
            touched.append((path, r))
            hits += 1
    if not hits:
        missing.append(f"CUE not found: {old!r}")


# (1) de3 working-days narrowing -> everyday life.
R("de3", "default", "intro", None, "intro2",
  en="Poor diets are often linked to time pressure, so solutions "
     "should make healthy food easier to choose in everyday life.",
  vi="Chế độ ăn kém lành mạnh thường gắn với áp lực thời gian, "
     "vì vậy giải pháp nên giúp mọi người dễ chọn thực phẩm lành "
     "mạnh hơn trong đời sống hằng ngày.",
  idea="Lập trường của bài: Chế độ ăn kém lành mạnh thường gắn "
       "với áp lực thời gian, vì vậy giải pháp nên giúp mọi "
       "người dễ chọn thực phẩm lành mạnh hơn trong đời sống "
       "hằng ngày",
  words=["make healthy food easier to choose", "everyday life"],
  structure="[nội dung] diets are often linked to time [nội dung], "
            "so solutions should make [nội dung] easier to choose "
            "in everyday life.")

# (2) de5 most-quantifier restored in intro1, both stances.
for st in ("largely_agree", "largely_disagree"):
    R("de5", st, "intro", None, "intro1",
      en="Whether countries must act together to tackle most "
         "urgent global problems, or whether other routes can "
         "work, is disputed.",
      vi="Liệu các quốc gia có phải hành động cùng nhau để xử lý "
         "phần lớn các vấn đề toàn cầu cấp bách, hay các cách "
         "khác cũng hiệu quả, vẫn gây tranh luận.",
      idea="Diễn đạt lại đề: Liệu các quốc gia có phải hành động "
           "cùng nhau để xử lý phần lớn các vấn đề toàn cầu cấp "
           "bách, hay các cách khác cũng hiệu quả, vẫn gây tranh "
           "luận.",
      words=["must act together", "most urgent global problems"],
      structure="Whether countries must act together to tackle "
                "most urgent global [nội dung], or whether "
                "other routes can work, is disputed.")

# (3) de26 conclusion method narrowing removed.
R("de26", "largely_agree", "conclusion", None, "conclusion",
  en="I largely agree that reducing the income gap is the best "
     "way to ensure a happier society: it can ease several "
     "household constraints at once. Reliable public services "
     "remain necessary, especially where one missing service is "
     "the immediate barrier.",
  vi="Tôi phần lớn đồng ý rằng giảm khoảng cách thu nhập là cách "
     "tốt nhất để bảo đảm một xã hội hạnh phúc hơn: nó có thể "
     "nới lỏng nhiều ràng buộc của hộ gia đình cùng lúc. Dịch vụ "
     "công đáng tin cậy vẫn cần thiết, đặc biệt khi một dịch vụ "
     "còn thiếu là rào cản trước mắt.",
  idea="Khép lập luận: Tôi phần lớn đồng ý rằng giảm khoảng "
       "cách thu nhập là cách tốt nhất để bảo đảm một xã hội hạnh "
       "phúc hơn: nó có thể nới lỏng nhiều ràng buộc của hộ gia "
       "đình cùng lúc. Dịch vụ công đáng tin cậy vẫn cần thiết, "
       "đặc biệt khi một dịch vụ còn thiếu là rào cản trước mắt",
  words=["I largely agree",
         "reducing the income gap is the best way"],
  structure="I largely agree that reducing the [nội dung] is the "
            "best [nội dung] to ensure a happier [nội dung]: it "
            "can ease several [nội dung] constraints at once. "
            "Reliable public services remain necessary, "
            "especially where [nội dung] missing [nội dung] is "
            "the [nội dung].")

# (4) de44 conclusion planned-purchases narrowing removed.
R("de44", "largely_agree", "conclusion", None, "conclusion",
  en="I largely agree that the final choice can be relatively "
     "independent of advertising because need, price and past "
     "experience often guide what people buy. Advertising can "
     "still affect which brands receive attention, especially "
     "when there is little time to compare.",
  vi="Tôi phần lớn đồng ý rằng quyết định mua cuối cùng có thể "
     "ít chịu ảnh hưởng của quảng cáo, vì nhu cầu, giá cả và "
     "kinh nghiệm sử dụng thường định hướng món người ta mua. "
     "Quảng cáo vẫn có thể tác động đến việc thương hiệu nào "
     "được chú ý, đặc biệt khi người mua có ít thời gian so "
     "sánh.",
  idea="Khép lập luận: Tôi phần lớn đồng ý rằng quyết định mua "
       "cuối cùng có thể ít chịu ảnh hưởng của quảng cáo, vì nhu "
       "cầu, giá cả và kinh nghiệm sử dụng thường định hướng món "
       "người ta mua. Quảng cáo vẫn có thể tác động đến việc "
       "thương hiệu nào được chú ý, đặc biệt khi người mua có ít "
       "thời gian so sánh",
  words=["need, price and past experience", "receive attention"],
  structure="I largely agree that the final [nội dung] can be "
            "relatively independent of advertising because need, "
            "price and past experience often guide what people "
            "buy. Advertising can still affect which brands "
            "receive [nội dung], especially when there is little "
            "[nội dung] to compare.")

# (7) de119 alt cue: growth head + coordinated object restored.
CUE("scale often overwhelms housing",
    "growth at this scale often overwhelms housing, transport "
    "and environmental systems", de="de119")

# (8a) de46 many workers -> many people (Q wording), 4 records.
R("de46", "largely_agree", "intro", None, "intro2",
  en="I largely agree that many people would rather remain "
     "unemployed than do a job they do not enjoy, because "
     "persistent dissatisfaction can damage health, motivation "
     "and life outside work.",
  vi="Tôi phần lớn đồng ý rằng nhiều người thà thất nghiệp còn "
     "hơn làm một công việc họ không thích, vì bất mãn kéo dài "
     "có thể gây hại sức khỏe, động lực và đời sống ngoài công "
     "việc.",
  structure="I largely agree that many people would rather "
            "remain unemployed than do a [nội dung] they do not "
            "enjoy, because persistent [nội dung] can damage "
            "[nội dung], [nội dung] and [nội dung] outside work.")
R("de46", "largely_agree", "conclusion", None, "conclusion",
  en="On balance, I largely agree that many people would rather "
     "remain unemployed than stay in a job they do not enjoy: "
     "lost income is a real cost, but persistent dissatisfaction "
     "can harm quality of life every day the job continues.",
  vi="Xét tổng thể, tôi phần lớn đồng ý rằng nhiều người thà "
     "thất nghiệp còn hơn ở lại một công việc họ không thích: "
     "mất thu nhập là chi phí thật, nhưng bất mãn kéo dài có thể "
     "gây hại chất lượng sống mỗi ngày công việc còn tiếp diễn.",
  structure="On balance, I largely agree that many people would "
            "rather remain unemployed than stay in a [nội dung] "
            "they do not enjoy: lost [nội dung] is a real cost, "
            "but persistent [nội dung] can harm [nội dung] of "
            "[nội dung] every [nội dung] the [nội dung] continues.")
R("de46", "largely_disagree", "intro", None, "intro2",
  en="While job satisfaction matters, I largely disagree that "
     "many people would prefer unemployment, because remaining "
     "employed protects their income and leaves them free to "
     "look for a better job.",
  structure="While [nội dung] matters, I largely disagree that "
            "many people would prefer unemployment, because "
            "remaining employed protects their [nội dung] and "
            "leaves them free to look for a better [nội dung].")
R("de46", "completely_disagree", "conclusion", None, "conclusion",
  en="I completely disagree that many people would rather remain "
     "unemployed than stay in a job they do not enjoy. Even an "
     "unsatisfying role can provide income, routine and social "
     "contact while they look for a better fit.",
  vi="Tôi hoàn toàn không đồng ý rằng nhiều người thà thất "
     "nghiệp còn hơn ở lại công việc họ không thích. Ngay cả vai "
     "trò không thỏa mãn vẫn có thể cho thu nhập, nếp sinh hoạt "
     "và tiếp xúc xã hội trong khi họ tìm công việc phù hợp hơn.",
  words=["completely disagree that many people would rather "
         "remain unemployed",
         "Even an unsatisfying role can provide income"],
  structure="I completely disagree that many people would rather "
            "remain unemployed than stay in a job they do not "
            "enjoy. Even an unsatisfying [nội dung] can provide "
            "income, routine and social contact while they look "
            "for a better fit.")

# (8b) de37 conclusion method-only duty -> general duty.
R("de37", "view_a_stronger", "conclusion", None, "conclusion",
  en="On balance, the government has a duty to ensure citizens "
     "have a healthy diet, because only the state can make "
     "healthy food easier to obtain and identify for everyone.",
  vi="Xét tổng thể, chính phủ có trách nhiệm bảo đảm công dân có "
     "chế độ ăn lành mạnh, vì chỉ nhà nước mới có thể giúp mọi "
     "người dễ tiếp cận và nhận biết thực phẩm lành mạnh hơn.",
  idea="Khép lập luận: Chính phủ có trách nhiệm bảo đảm công dân "
       "có chế độ ăn lành mạnh, vì chỉ nhà nước mới giúp mọi "
       "người dễ tiếp cận và nhận biết thực phẩm lành mạnh hơn",
  words=["healthy diet",
         "make healthy food easier to obtain and identify"],
  structure="On balance, the government has a [nội dung] to "
            "ensure citizens have a [nội dung], because only the "
            "state can make healthy food easier to obtain and "
            "identify for everyone.")

# (8c) de75 conclusion most-tasks -> general.
R("de75", "view_a_stronger", "conclusion", None, "conclusion",
  en="I favour independent learning in general because adults "
     "can practise what they need at a convenient time and see "
     "many of their own errors. Tasks with hidden errors or "
     "serious consequences still justify supervised instruction.",
  vi="Tôi ủng hộ tự học nói chung vì người lớn luyện điều cần "
     "vào thời gian thuận tiện và thấy nhiều lỗi của mình. Nhiệm "
     "vụ lỗi ẩn hoặc hậu quả nghiêm trọng vẫn biện minh hướng "
     "dẫn có giám sát.",
  idea="Khép lập luận: Tôi ủng hộ tự học nói chung vì người lớn "
       "luyện điều cần vào thời gian thuận tiện và thấy nhiều "
       "lỗi của mình. Nhiệm vụ lỗi ẩn hoặc hậu quả nghiêm trọng "
       "vẫn biện minh hướng dẫn có giám sát",
  structure="I favour independent learning in general because "
            "adults can practise what they need at a convenient "
            "[nội dung] and see many of their own errors. Tasks "
            "with hidden errors or serious consequences still "
            "justify supervised [nội dung].")

# (8d) de148 many-consumer-markets scope removed, intro+concl.
R("de148", "largely_agree", "intro", None, "intro2",
  en="Although advertisements can inform buyers, I largely agree "
     "that their main purpose is to generate additional "
     "purchases beyond what people originally needed.",
  vi="Dù quảng cáo có thể cung cấp thông tin, tôi phần lớn đồng "
     "ý mục đích chính của chúng là tạo thêm giao dịch ngoài "
     "nhu cầu ban đầu.",
  structure="Although advertisements can inform buyers, I largely "
            "agree that their main [nội dung] is to generate "
            "additional purchases beyond what [nội dung] "
            "originally needed.")
R("de148", "largely_agree", "conclusion", None, "conclusion",
  en="I largely agree that the main purpose of advertising is to "
     "increase sales of products people do not really need, even "
     "though advertising also informs consumers and supports "
     "competition.",
  vi="Tôi phần lớn đồng ý rằng mục đích chính của quảng cáo là "
     "tăng doanh số sản phẩm người ta không thực sự cần, dù "
     "quảng cáo cũng cung cấp thông tin và hỗ trợ cạnh tranh.",
  idea="Khép lập luận: Tôi phần lớn đồng ý rằng mục đích chính "
       "của quảng cáo là tăng doanh số sản phẩm người ta không "
       "thực sự cần, dù quảng cáo cũng cung cấp thông tin và hỗ "
       "trợ cạnh tranh",
  structure="I largely agree that the main [nội dung] of "
            "advertising is to increase sales of products people "
            "do not really need, even though advertising also "
            "informs consumers and supports competition.")

# Assert every cue of every touched record is a verbatim
# word-boundary subspan of its EN; then write.
bad, seen = [], set()
for path, r in touched:
    if path in seen:
        continue
    seen.add(path)
    for cue in r.get("words", []):
        hits = [m for m in re.finditer(re.escape(cue), r["en"])
                if (m.start() == 0 or not r["en"][m.start() - 1].isalnum())
                and (m.end() == len(r["en"])
                     or not r["en"][m.end()].isalnum())]
        if not hits:
            bad.append(f"{path} cue {cue!r} not verbatim in EN")
if bad or missing:
    print("round41_hand2026: FAILED checks")
    for b in bad + missing:
        print(" ", b)
    sys.exit(1)
for fn in FILES:
    if not DRY:
        (ROOT / fn).write_text(
            json.dumps(DATA[fn], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")
print(f"round41_hand2026: {len(changes)} field changes, "
      f"{len(seen)} records touched"
      + (" (dry-run)" if DRY else ""))
for c in changes:
    print(" ", c)
