#!/usr/bin/env python3
"""Round-42 HAND-EDIT fixes, source-2026 only (+ handwriting read).

Owner confirmation verbatim: "Xác nhận, cứ xử lý repo Language Lab
tiếp đi".  Rules scan candidates only; final
content hand-written per record, hand-read.  Owns ONLY 2026.json
(+ this script); handwriting.json read, unchanged.  No overlay/
2025/JS/docs, no commit/merge/deploy.  Idempotent.  Every cue of
every touched record asserted verbatim (word-boundary) in its EN.
Base 01bf6a09143016ece210ac1a465518b2428833bd.

Verified in data (reports .r36b B stance2026, .r36e E alt/guided):
(1) de22 intro1 BOTH stances: Q "people in large cities ... small
family units" became "Urban residents ... with just a partner and
children" (scope widened large cities->urban; small family unit
narrowed to partner+children only) -> restored "people in large
cities ... live alone or in small family units" EN/VI/idea/words/
structure.  Same widening in positive conclusion "many urban
residents" -> "many people in large cities".
(2) de132 view_b_stronger redefinition: verdict was only
"environmentally destructive growth should be stopped" /
"Stopping destructive growth" / body2 "Growth that damages the
environment should be stopped" (x2 routes), collapsing into
integrated (cleaner productive growth + limits on destructive
projects).  Hand-rewritten to the full stop-growth verdict of the
question, distinct from integrated: intro2 (concession: growth
can create jobs/revenue, but it should be stopped; tackle hunger/
poverty directly), body2 b2s1 both routes ("Economic growth
should be stopped because expanding production ..."), conclusion
("stopping economic growth rather than pursuing cleaner growth")
EN/VI/idea/words/structure.
(3) de154 Tab1 everyone->household is OVERLAY-owned: source
intro1/intro2/conclusion in both stances already say "everyone
owned/owning"; no source edit.  OVERLAY MIRROR: Tab1 paraphrase
must restore "everyone" (each person owns a car/TV/fridge), not
one set per household.
(4) E de40 alt cue "long retirement savings" garbled splice of
"how long retirement savings will have to last" (long = duration,
not adjective on savings; source structure labelled it
[tính từ bổ nghĩa]) -> hand-written complete cue "how long
retirement savings will have to last" + structure fixed, all 3
identical alt-route copies (integrated/body1, view_a/body2,
view_b/body1 editorial_2026_alternative branch).
(5) Corpus scans, every candidate hand-read:
- S1 intro scope widening vs question: scope-lexeme scan of
  unique intro1 (155 topics) 11 hits + time/group-lexeme scan 18
  hits.  Only de22 confirmed (above).  Rejected as paraphrase
  equivalents: de6/de62/de74 everyone (=basic need / free at all
  levels / drivers), de21 around the world (=all over), de76
  worldwide (=global), de79 in some countries (=Q), de82 urban/
  rural (=cities/countryside), de91 large cities (=major cities),
  de107/de109/de134/de136 today/nowadays trend paraphrase, de146
  at home (=Earth), de45 every town (=each town), de73 families
  (=at home), de9/de17/de20/de105/de110/de119 today/increasingly/
  more-and-more (=Q trend wording), de26/de126 citizens, de148
  consumers, de82 households (group paraphrase, no scope change).
- S2 view-stronger redefinition adjective narrowing: pattern
  (destructive|harmful|damaging|... ) X should/must be stopped/
  banned/... in view_*_stronger = 1 hit (de132 intro2); relative-
  clause variant "X that damages/harms... should be stopped" =
  de132 body2 x2 only; broader adjective-in-intro2/conclusion
  10 hits hand-read: de50 dangerous/extreme is the question's own
  category banned "as a class" (full verdict), de59 view_b danger
  "to society in general" + limited "in general" (no narrowing),
  de103 commercial neutral.  Only de132 confirmed.
- S3 garbled cue splices: 0/13,805 cues non-verbatim in EN (the
  splice is syntactic, cue is a verbatim substring crossing a
  constituent boundary).  Boundary scans hand-read unique:
  prev=how 8 unique/13 copies, prev=so/too 21/36, prev=as 45/69,
  degree-prev+aux-follow 17 unique, short degree-prev 35 unique.
  Confirmed besides de40: de29 cue "common intelligent life"
  (how common | intelligent life is; common is predicative, not a
  modifier of life) x3 copies -> "how common intelligent life
  is" + structure.  Rejected: de92 "much text" (much determines
  text), too-little + noun, so/as clause and complement cues,
  more/less/very/much + adjective truly modifying its noun
  (efficient motor, familiar option, long food supply chains...).
Handwriting guided read (28 records/50 cues): no scope widening,
no redefinition, no garbled cue; unchanged.
OVERLAY NOTES (integrator, NOT edited here): mechanical sync of
changed source EN/VI/idea/words/structure -- de22 intro1 x2 +
positive conclusion; de132 view_b intro2/body2 b2s1 x2/
conclusion (stance label/Tab1/Tab4 must state stop-growth, not
destructive-growth-only); de40 alt cue+structure x3 (Tab3 frame
label [tính từ bổ nghĩa]="long" must go); de29 cue+structure x3;
de154 Tab1 everyone-not-household as in (3).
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


# (1) de22 intro1 both stances: large cities + small family units.
for st in ("negative", "positive"):
    R("de22", st, "intro", None, "intro1",
      en="In many countries, people in large cities nowadays tend "
         "to live alone or in small family units, instead of "
         "sharing a home with several generations of relatives.",
      vi="Ở nhiều quốc gia, người dân ở các thành phố lớn ngày nay "
         "có xu hướng sống một mình hoặc trong các đơn vị gia đình "
         "nhỏ, thay vì ở chung nhà với nhiều thế hệ họ hàng.",
      idea="Diễn đạt lại đề: Ở nhiều quốc gia, người dân ở các "
           "thành phố lớn ngày nay có xu hướng sống một mình hoặc "
           "trong các đơn vị gia đình nhỏ, thay vì ở chung nhà với "
           "nhiều thế hệ họ hàng.",
      words=["live alone or in small family units",
             "sharing a home with several generations of relatives"],
      structure="In many countries, people in large cities "
                "nowadays tend to live alone or in small family "
                "units, instead of sharing a [nội dung] with "
                "several generations of relatives.")
# (1b) de22 positive conclusion: urban residents -> large cities.
R("de22", "positive", "conclusion", None, "conclusion",
  en="Overall, I consider this mainly positive. Although smaller "
     "households can weaken daily family support, the greater "
     "privacy and freedom to organise work and relationships "
     "offer many people in large cities a genuine improvement in "
     "personal choice.",
  vi="Nhìn chung, tôi xem đây chủ yếu là tích cực. Dù hộ gia đình "
     "nhỏ có thể làm suy yếu hỗ trợ gia đình hằng ngày, sự riêng "
     "tư và tự do sắp xếp công việc, quan hệ nhiều hơn đem lại cho "
     "nhiều người ở các thành phố lớn một cải thiện thực sự về "
     "quyền lựa chọn cá nhân.",
  idea="Khép lập luận: Nhìn chung, tôi xem đây chủ yếu là tích "
       "cực. Dù hộ gia đình nhỏ có thể làm suy yếu hỗ trợ gia đình "
       "hằng ngày, sự riêng tư và tự do sắp xếp công việc, quan hệ "
       "nhiều hơn đem lại cho nhiều người ở các thành phố lớn một "
       "cải thiện thực sự về quyền lựa chọn cá nhân",
  structure="Overall, I consider this mainly positive. Although "
            "smaller households can weaken daily family support, "
            "the greater [nội dung] and [nội dung] to organise "
            "work and relationships offer many people in large "
            "cities a [nội dung] improvement in personal "
            "[nội dung].")

# (2) de132 view_b_stronger: full stop-growth verdict.
R("de132", "view_b_stronger", "intro", None, "intro2",
  en="Although economic growth can create jobs and revenue, I "
     "believe it should be stopped, because expanding production "
     "damages the environment and undermines the health, farming "
     "and livelihoods that poverty policy is meant to protect; "
     "hunger and poverty should be tackled directly instead.",
  vi="Dù tăng trưởng kinh tế có thể tạo việc làm và nguồn thu, tôi "
     "cho rằng nó nên bị dừng, vì mở rộng sản xuất gây hại cho môi "
     "trường và phá hoại sức khỏe, nông nghiệp và sinh kế mà chính "
     "sách giảm nghèo cần bảo vệ; thay vào đó, đói nghèo nên được "
     "xử lý trực tiếp.",
  idea="Lập trường B: dừng tăng trưởng kinh tế, xử lý trực tiếp "
       "đói nghèo",
  words=["it should be stopped",
         "undermines the health, farming and livelihoods"],
  structure="Although economic growth can create jobs and "
            "[nội dung], I believe it should be stopped, because "
            "expanding production damages the environment and "
            "undermines the health, farming and livelihoods that "
            "poverty policy is meant to [nội dung]; hunger and "
            "poverty should be tackled directly instead.")
for rt in ("primary", "editorial_2026_alternative"):
    R("de132", "view_b_stronger", "body2", rt, "b2s1",
      en="Economic growth should be stopped because expanding "
         "production, with its fossil fuels, extraction and land "
         "conversion, damages the environment and destroys "
         "livelihoods.",
      vi="Tăng trưởng kinh tế nên bị dừng vì mở rộng sản xuất, với "
         "nhiên liệu hóa thạch, khai thác và chuyển đổi đất, gây "
         "hại cho môi trường và phá hoại sinh kế.",
      idea="Luận điểm chính B: dừng tăng trưởng kinh tế vì mở rộng "
           "sản xuất phá hoại môi trường và sinh kế",
      words=["Economic growth should be stopped",
             "land conversion, damages the environment and "
             "destroys livelihoods"],
      structure="Economic growth should be stopped because "
                "expanding production, with its fossil fuels, "
                "extraction and land conversion, damages the "
                "environment and destroys [nội dung].")
R("de132", "view_b_stronger", "conclusion", None, "conclusion",
  en="I therefore favour stopping economic growth rather than "
     "pursuing cleaner growth: redistribution, public services "
     "and protecting land and water can reduce poverty without "
     "destroying livelihoods.",
  vi="Vì vậy, tôi ủng hộ dừng tăng trưởng kinh tế thay vì theo "
     "đuổi tăng trưởng sạch hơn: phân phối lại, dịch vụ công và "
     "bảo vệ đất, nước có thể giảm nghèo mà không phá hoại sinh "
     "kế.",
  idea="Khép lập luận B: dừng tăng trưởng kinh tế thay vì tăng "
       "trưởng sạch hơn, giảm nghèo bằng phân phối/dịch vụ/bảo vệ "
       "đất nước",
  words=["stopping economic growth rather than pursuing cleaner "
         "growth",
         "reduce poverty without destroying livelihoods"],
  structure="I therefore favour stopping economic growth rather "
            "than pursuing cleaner growth: redistribution, public "
            "services and protecting land and water can reduce "
            "poverty without destroying [nội dung].")

# (4) de40 alt cue splice -> complete hand-written cue, 3 copies.
for st, sec, rt, slot in (
        ("integrated", "body1", "editorial_2026_alternative",
         "b1_six_a_branch"),
        ("view_a_stronger", "body2", "editorial_2026_alternative",
         "b2_six_a_branch"),
        ("view_b_stronger", "body1", "editorial_2026_alternative",
         "b1_six_a_branch")):
    R("de40", st, sec, rt, slot,
      words=["how long retirement savings will have to last"],
      structure="An individual can also find it difficult to "
                "predict how long [nội dung] will have to "
                "last.")

# (5) de29 cue splice -> complete hand-written cue, 3 copies.
for st, sec, rt, slot in (
        ("integrated", "body1", "illustrate_and_evaluate",
         "b1_six_e_result"),
        ("view_a_stronger", "body2", "illustrate_and_evaluate",
         "b2_six_e_result"),
        ("view_b_stronger", "body1", "illustrate_and_evaluate",
         "b1_six_e_result")):
    R("de29", st, sec, rt, slot,
      words=["wider conclusions", "how common intelligent life is"],
      structure="It would still be necessary to distinguish what "
                "the [nội dung] establishes from wider conclusions "
                "about how common intelligent life is.")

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
    print("round42_hand2026: FAILED checks")
    for b in bad + missing:
        print(" ", b)
    sys.exit(1)
for fn in FILES:
    if not DRY:
        (ROOT / fn).write_text(
            json.dumps(DATA[fn], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")
print(f"round42_hand2026: {len(changes)} field changes, "
      f"{len(seen)} records touched"
      + (" (dry-run)" if DRY else ""))
for c in changes:
    print(" ", c)
