#!/usr/bin/env python3
"""Round-40 HAND-EDIT fixes, source-2026 + handwriting only.

Owner order: rules scan for candidates only; final content is
hand-written per record.  No generation logic: every replacement
below is an exact hand-written value for a named record or an
exact hand-read cue, applied to every identical copy.
Owns ONLY 2026.json + handwriting.json (+ this script).  No
overlay/2025/JS/docs, no commit/push.  Idempotent.  Every cue of
every touched record asserted verbatim (word-boundary) in its EN.

Scope (base 2813cae):
(1) B blocking: de59 view_b_stronger limited rapid adoption only
where workers could not retrain / errors could not be stopped
(= integrated conditional benefit with safeguards) -> general
B ranking: robots more dangerous than essential, adoption
limited in general (intro2, conclusion, body2 topic both
routes).  de17 largely_agree conclusion agreed only where
threats require quick joint action, value greatest when trust
becomes action -> general largely verdict (conclusion).
de71 Tab1 "cannot repay" is an OVERLAY note only: source
intro1 en/vi/idea already say borrowers are unable to clear
what they owe / khong the tra het khoan no, so no source edit.
(2) E blocking: de70 cue cut before head noun "needs"
("period after birth creates intensive care" / "creates
intensive care", 4 copies) -> completed with "needs".
(3) Corpus scans 2026 + guided handwriting, hand-read every
candidate:
- integrated/stronger conditional (where/when/if/unless/only/
  provided/for-those in intro2/conclusion, 59 hits read):
  de59 fixed above; de24 view_b conclusion "can outweigh when
  facilities become costly" + intro/body2 "often greater,
  especially for developing countries" and de35 view_b intro
  priority only when no feasible route ranked only for a
  subgroup/case -> general ranking below.  Integrated splits
  de8, de23, de24, de35, de40, de58, de59, de72, de73, de75,
  de103, de104, de111, de118, de142, de150, de151, de153 are
  genuine splits distinct from both stronger stances; stronger
  hits de37, de72, de73, de75, de81, de94, de96, de103,
  de104, de111, de132, de133, de137, de138, de140, de142,
  de144, de146, de150, de153 state a general verdict with a
  mechanism, concession, exception or the proposition's own
  scope ("provided" in de23/de144 is verb/design condition);
  rejected.
- conclusion where/when narrowing verdict (83 hits read, all
  stances + handwriting): de17/de24 fixed above; de12 largely
  intro/conclusion not justified only where/when money could
  be used better, de15 largely intro/conclusion/body2 priority
  only where alternatives scarce / flights with substitutes,
  de41 default negative only where/when journeys add cost
  (intro/conclusion/body2), de69 largely conclusion higher
  salaries only when responsibility/scarcity clear, de129
  default disadvantages greater only when convenience costs
  identity (intro/conclusion, body2 "do not fully outweigh")
  -> general verdicts below.  The other 76 state a general
  verdict first with mechanism/concession/exception, embed
  where/when in the proposition (de7, de70), or are cause
  conclusions (de68, de91, de101, de124, de145); rejected.
- cue head/idiom cut: (a) adjective/adverb-ending cue + next
  word (104 unique read) and -ly-ending cue (137 unique read):
  true predicate/head cuts de139 mainly->negative, de142
  allocated mainly->according to..., de129 increasingly->
  alike, de16 inherently->harmful, de30 increasingly->
  important, de65 nationally->according to capacity, de21
  supply->chains, de68 takeaway->box, de63 risky->choices,
  de148 buy->products... (completed below); subject-NP + verb,
  complete adverbials and comparative/adjunct endings rejected.
  (b) modifier + plural head (70 unique read): true head cuts
  de70 care->needs (blocking), de8 childcare->fees, de63
  risky->choices, de21 supply->chains, de148 buy->products,
  de114 way->officials make decisions (completed); subject NP
  + verb (matters/shows/is/has...) rejected.  (c) idiom partial
  overlap (6 unique read): true cuts de117 due->due to
  inexperience (2 variants), de83 concentrate->concentrate on
  works..., de133 as well->as well as providing... (completed);
  "first cut"/"most government funding" substring false hits
  rejected.  Function-word-ending cues (9 unique) are complete
  phrasal endings (sending anyone in, built in, switched on),
  rejected.
- label gist: hierarchy/only/mainly markers in all 1,380 route
  labels (88 hits read) are example gists matching their
  branch (chi = only in the example / chi ra = point out);
  labels of every touched prompt read against branch text and
  match; no label edit.
Guided handwriting read: intro/conclusion verdicts general,
no cue head/idiom cut; unchanged.
OVERLAY NOTES (for integrator, NOT edited here): overlay slots
mirroring changed source sentences/cues/VI need the usual
mechanical sync -- de59 view_b intro2/conclusion/body2 topic;
de17 largely_agree conclusion; de24 view_b intro2/conclusion/
body2 topic; de35 view_b intro2; de12 largely_agree intro2/
conclusion; de15 largely_agree intro2/conclusion/body2 topic;
de41 default intro2/conclusion/body2 topic; de69 largely_agree
conclusion; de129 default intro2/conclusion/body2 topic; cue
completions de70/de8/de16/de21/de30/de63/de65/de68/de83/
de114/de117/de129/de133/de139/de142/de148.  de71 Tab1:
"cannot repay" gloss/idea must mean unable to repay the debt
(khong the tra het khoan no), matching source intro1 "some
borrowers are unable to clear what they owe"; source intro
needs no change.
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
H = DATA["handwriting.json"]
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


# ================================================================
# (1) B blocking
# ================================================================
# de59 view_b_stronger: subgroup/rapid limit -> general ranking.
R("de59", "view_b_stronger", "intro", None, "intro2",
  en="Although robots can perform valuable work in dangerous or "
     "repetitive tasks, I give more weight to the danger they "
     "pose to society in general: wider robot adoption displaces "
     "workers faster than they can retrain and lets design "
     "errors or unaccountable decisions affect many people at "
     "once, so adoption should be limited rather than treated "
     "as essential to future development.",
  vi="Dù robot có thể làm những công việc hữu ích nguy hiểm hoặc "
     "lặp lại, tôi coi trọng hơn mối nguy chúng gây cho xã hội "
     "nói chung: việc dùng robot rộng hơn khiến người lao động "
     "mất việc nhanh hơn khả năng học nghề mới và để lỗi thiết "
     "kế hay quyết định thiếu trách nhiệm ảnh hưởng nhiều người "
     "cùng lúc, nên cần hạn chế việc áp dụng thay vì coi đó là "
     "thiết yếu cho phát triển tương lai.",
  idea="Lập trường B: robot nguy hiểm hơn là thiết yếu nói chung, "
       "cần hạn chế áp dụng",
  words=["give more weight to the danger they pose to society in general",
         "adoption should be limited"],
  structure="Although robots can perform valuable work in "
            "dangerous or repetitive tasks, I give more [nội dung] "
            "to the danger they pose to society in general: wider "
            "robot adoption displaces workers faster than they can "
            "retrain and lets design errors or unaccountable "
            "decisions affect many people at once, so adoption "
            "should be limited rather than treated as [nội dung] "
            "to future development.")
R("de59", "view_b_stronger", "conclusion", None, "conclusion",
  en="Overall, robots are more dangerous than essential to "
     "human development: their productivity gains do not "
     "outweigh the displacement of workers and the harm that "
     "repeated errors or unaccountable decisions can cause. "
     "Robot adoption should therefore be limited in general, "
     "not expanded as a necessary part of the future.",
  vi="Nhìn chung, robot nguy hiểm hơn là thiết yếu cho sự phát "
     "triển của con người: lợi ích năng suất không lớn hơn việc "
     "người lao động bị thay thế và tác hại lỗi lặp lại hay "
     "quyết định thiếu trách nhiệm có thể gây ra. Vì vậy cần hạn "
     "chế việc áp dụng robot nói chung, không mở rộng như phần "
     "cần thiết của tương lai.",
  idea="Khép lập luận B: nguy hiểm hơn thiết yếu, hạn chế áp "
       "dụng nói chung",
  words=["more dangerous than essential",
         "Robot adoption should therefore be limited in general"],
  structure="Overall, robots are more dangerous than [nội dung] "
            "to human development: their productivity gains do "
            "not outweigh the displacement of workers and the "
            "harm that repeated errors or unaccountable decisions "
            "can cause. Robot adoption should therefore be "
            "limited in [nội dung], not expanded as a necessary "
            "part of the future.")
for rt, words in [
        ("primary",
         ["make high-stakes decisions without adequate accountability",
          "robot adoption"]),
        ("editorial_2026_alternative",
         ["make high-stakes decisions without adequate accountability"])]:
    R("de59", "view_b_stronger", "body2", rt, "b2s1",
      en="Wider robot adoption harms society in general because "
         "machines replace jobs and can make high-stakes "
         "decisions without adequate accountability.",
      vi="Việc áp dụng robot rộng hơn gây hại cho xã hội nói "
         "chung vì máy móc thay thế việc làm và có thể đưa ra "
         "quyết định quan trọng mà thiếu trách nhiệm giải trình "
         "đầy đủ.",
      idea="Luận điểm chính: áp dụng robot rộng hơn gây hại nói "
           "chung, mất việc và quyết định thiếu trách nhiệm",
      words=words,
      structure="Wider robot [nội dung] harms society in general "
                "because machines replace jobs and can make "
                "high-stakes decisions without adequate "
                "[nội dung].")

# de17 largely_agree: where-threats narrowing -> general verdict.
R("de17", "largely_agree", "conclusion", None, "conclusion",
  en="I largely agree that good relations between countries "
     "matter more than ever in general, because cross-border "
     "threats and disruptions increasingly require several "
     "governments to act quickly. Friendly relations alone do "
     "not guarantee effective action, but trust and timely "
     "contact make a joint response far easier to organise.",
  vi="Tôi phần lớn đồng ý rằng quan hệ tốt giữa các nước quan "
     "trọng hơn bao giờ hết nói chung, vì các mối đe dọa và "
     "gián đoạn xuyên biên giới ngày càng đòi hỏi nhiều chính "
     "phủ hành động nhanh. Quan hệ hữu hảo tự nó không bảo đảm "
     "hành động hiệu quả, nhưng sự tin cậy và liên lạc kịp thời "
     "giúp tổ chức phản ứng chung dễ hơn nhiều.",
  idea="Khép lập luận: phần lớn đồng ý quan trọng hơn bao giờ "
       "hết nói chung, tin cậy/liên lạc giúp phản ứng chung",
  words=["matter more than ever in general", "timely contact"],
  structure="I largely agree that good relations between "
            "countries matter more than ever in [nội dung], "
            "because cross-border threats and disruptions "
            "increasingly require several governments to act "
            "quickly. Friendly relations alone do not guarantee "
            "effective action, but trust and timely [nội dung] "
            "make a joint response far easier to organise.")

# ================================================================
# (3) Minor B: scan-found subgroup/conditional verdicts
# ================================================================
# de24 view_b_stronger: can outweigh when / often, especially
# developing -> generally bad.
R("de24", "view_b_stronger", "intro", None, "intro2",
  en="Although major sports events can bring tourism and "
     "investment, I believe hosting them is generally bad for a "
     "country because the financial risks outweigh those gains, "
     "especially for developing countries.",
  vi="Dù các sự kiện thể thao lớn có thể mang lại du lịch và đầu "
     "tư, tôi cho rằng đăng cai nói chung có hại cho một quốc "
     "gia vì rủi ro tài chính lớn hơn những lợi ích đó, đặc "
     "biệt với các nước đang phát triển.",
  idea="Lập trường B: đăng cai nói chung có hại, rủi ro tài "
       "chính lớn hơn lợi ích",
  words=["hosting them is generally bad for a country",
         "financial risks outweigh those gains"],
  structure="Although major sports events can bring tourism and "
            "[nội dung], I believe hosting them is generally bad "
            "for a country because the financial risks outweigh "
            "those [nội dung], especially for developing "
            "countries.")
R("de24", "view_b_stronger", "conclusion", None, "conclusion",
  en="Overall, the financial risks of hosting major sports "
     "events outweigh the benefits in general: venues, security "
     "and maintenance must be paid for long after the event has "
     "ended, while the tourism and investment gains are "
     "uncertain.",
  vi="Nhìn chung, rủi ro tài chính của việc đăng cai sự kiện "
     "thể thao lớn lớn hơn lợi ích nói chung: địa điểm, an ninh "
     "và bảo trì phải được chi trả rất lâu sau khi sự kiện kết "
     "thúc, trong khi lợi ích du lịch và đầu tư không chắc chắn.",
  idea="Khép lập luận B: rủi ro tài chính lớn hơn lợi ích nói "
       "chung",
  words=["outweigh the benefits in general", "financial risks"],
  structure="Overall, the financial risks of hosting major "
            "sports events outweigh the benefits in [nội dung]: "
            "venues, security and maintenance must be paid for "
            "long after the event has ended, while the tourism "
            "and investment gains are [nội dung].")
for rt in ("primary", "alternative"):
    R("de24", "view_b_stronger", "body2", rt, "b2s1",
      en="I believe the financial risks of hosting major sports "
         "events generally outweigh the benefits, especially for "
         "developing countries.",
      vi="Tôi cho rằng rủi ro tài chính của việc đăng cai các sự "
         "kiện thể thao lớn nói chung lớn hơn lợi ích, đặc biệt "
         "với các nước đang phát triển.",
      idea="Rủi ro tài chính nói chung lớn hơn lợi ích, đặc biệt "
           "nước đang phát triển",
      words=["financial risks of hosting major sports events generally outweigh the benefits"],
      structure="I believe the financial risks of hosting major "
                "sports events generally outweigh the [nội dung], "
                "especially for developing countries.")

# de35 view_b_stronger: priority only when no feasible route ->
# priority in general.
R("de35", "view_b_stronger", "intro", None, "intro2",
  en="Although young people's interests matter, I believe "
     "realistic constraints should take priority in career "
     "choice in general, because labour-market demand, aptitude "
     "and training costs limit what is possible; interests "
     "should guide the choice among feasible paths.",
  vi="Dù hứng thú của người trẻ quan trọng, tôi cho rằng các "
     "ràng buộc thực tế nên được ưu tiên trong lựa chọn nghề "
     "nghiệp nói chung, vì nhu cầu thị trường lao động, năng "
     "khiếu và chi phí đào tạo giới hạn những gì có thể; hứng "
     "thú nên dẫn dắt lựa chọn giữa các hướng khả thi.",
  idea="Lập trường B: ràng buộc thực tế ưu tiên nói chung, hứng "
       "thú chọn trong hướng khả thi",
  words=["realistic constraints should take priority",
         "choice among feasible paths"],
  structure="Although young people's interests matter, I "
            "believe realistic constraints should take [nội dung] "
            "in career choice in general, because labour-market "
            "demand, aptitude and training costs limit what is "
            "possible; interests should guide the choice among "
            "[nội dung] paths.")

# de12 largely_agree: not justified only where/when -> general.
R("de12", "largely_agree", "intro", None, "intro2",
  en="Although developing space-exploration technology can "
     "produce useful innovations, I largely agree that money "
     "spent on it is not justified in general, because the same "
     "money has more beneficial uses, such as addressing urgent "
     "shortages in essential services.",
  vi="Dù phát triển công nghệ khám phá vũ trụ có thể tạo ra đổi "
     "mới hữu ích, tôi phần lớn đồng ý rằng tiền chi cho việc đó "
     "không chính đáng nói chung, vì cùng số tiền có những cách "
     "dùng có lợi hơn, như xử lý thiếu hụt cấp bách trong các "
     "dịch vụ thiết yếu.",
  idea="Lập trường: phần lớn đồng ý không chính đáng nói chung, "
       "tiền có cách dùng có lợi hơn",
  words=["not justified in general",
         "urgent shortages in essential services"],
  structure="Although developing space-exploration technology "
            "can produce useful [nội dung], I largely agree that "
            "money spent on it is not justified in general, "
            "because the same money has more beneficial uses, "
            "such as addressing urgent shortages in essential "
            "[nội dung].")
R("de12", "largely_agree", "conclusion", None, "conclusion",
  en="Overall, I largely agree that money spent on developing "
     "technology for space exploration is not justified, "
     "because urgent social needs are a more beneficial use of "
     "the same money, although the technology can still produce "
     "useful scientific benefits.",
  vi="Nhìn chung, tôi phần lớn đồng ý rằng tiền chi cho phát "
     "triển công nghệ khám phá vũ trụ không chính đáng, vì nhu "
     "cầu xã hội cấp thiết là cách dùng cùng số tiền có lợi "
     "hơn, dù công nghệ ấy vẫn có thể tạo ra lợi ích khoa học "
     "hữu ích.",
  idea="Khép lập luận: phần lớn đồng ý không chính đáng, nhu cầu "
       "xã hội có lợi hơn",
  words=["useful scientific benefits",
         "urgent social needs are a more beneficial use"],
  structure="Overall, I largely agree that money spent on "
            "developing technology for space exploration is not "
            "justified, because urgent social [nội dung] are a more "
            "beneficial use of the same money, although the "
            "technology can still produce useful scientific "
            "[nội dung].")

# de15 largely_agree: priority only where alternatives scarce /
# flights with substitutes -> general priority.
R("de15", "largely_agree", "intro", None, "intro2",
  en="Although transport policy should still address car "
     "emissions, I largely agree that discouraging "
     "non-essential flights should take priority over limiting "
     "car use in general, because discretionary flights can be "
     "avoided or replaced while many car journeys meet daily "
     "needs.",
  vi="Dù chính sách giao thông vẫn cần xử lý phát thải ô tô, "
     "tôi phần lớn đồng ý rằng không khuyến khích chuyến bay "
     "không thiết yếu nên được ưu tiên hơn hạn chế sử dụng ô tô "
     "nói chung, vì chuyến bay tùy ý có thể tránh hoặc thay thế "
     "trong khi nhiều chuyến ô tô đáp ứng nhu cầu hằng ngày.",
  idea="Lập trường: phần lớn đồng ý ưu tiên giảm chuyến bay "
       "không thiết yếu hơn hạn chế ô tô nói chung",
  words=["discouraging non-essential flights",
         "take priority over limiting car use in general"],
  structure="Although transport policy should still address car "
            "[nội dung], I largely agree that discouraging "
            "non-essential flights should take priority over "
            "limiting car use in general, because discretionary "
            "flights can be avoided or replaced while many car "
            "journeys meet daily [nội dung].")
R("de15", "largely_agree", "conclusion", None, "conclusion",
  en="On balance, I largely agree that policy should first "
     "discourage non-essential long-haul flights rather than "
     "limit car use, because avoiding discretionary trips cuts "
     "substantial emissions without restricting necessary daily "
     "journeys. Car emissions still deserve attention, but "
     "they do not reverse that priority.",
  vi="Nhìn chung, tôi phần lớn đồng ý rằng chính sách nên ưu "
     "tiên không khuyến khích các chuyến bay đường dài không "
     "thiết yếu thay vì hạn chế sử dụng ô tô, vì tránh chuyến "
     "đi tùy ý cắt giảm lượng phát thải đáng kể mà không hạn "
     "chế đi lại thiết yếu hằng ngày. Phát thải ô tô vẫn cần "
     "được xử lý, nhưng không đảo ngược ưu tiên đó.",
  idea="Khép lập luận: phần lớn đồng ý ưu tiên chuyến bay không "
       "thiết yếu, phát thải ô tô không đảo ưu tiên",
  words=["discourage non-essential long-haul flights",
         "necessary daily journeys"],
  structure="On balance, I largely agree that policy should "
            "first discourage non-essential long-haul flights "
            "rather than limit car [nội dung], because avoiding "
            "discretionary trips cuts substantial emissions "
            "without restricting necessary daily journeys. Car "
            "emissions still deserve [nội dung], but they do not "
            "reverse that priority.")
for rt in ("primary", "alternative"):
    R("de15", "largely_agree", "body2", rt, "b2s1",
      en="More importantly, discouraging non-essential flights "
         "deserves priority because avoiding discretionary trips "
         "can reduce substantial emissions without removing "
         "access to necessary daily travel.",
      vi="Quan trọng hơn, không khuyến khích chuyến bay không "
         "thiết yếu đáng được ưu tiên vì tránh chuyến đi tùy ý "
         "có thể giảm lượng phát thải đáng kể mà không làm mất "
         "khả năng đi lại thiết yếu hằng ngày.",
      idea="Luận điểm chính: ưu tiên giảm chuyến bay không thiết "
           "yếu, cắt phát thải lớn",
      words=["discouraging non-essential flights deserves priority"],
      structure="More importantly, discouraging non-essential "
                "flights deserves [nội dung] because avoiding "
                "discretionary trips can reduce substantial "
                "emissions without removing access to necessary "
                "daily [nội dung].")

# de41 default: negative only where/when -> mainly negative.
R("de41", "default", "intro", None, "intro2",
  en="Modern supply chains make food from distant sources "
     "affordable and available year-round, but I regard the "
     "trend as mainly negative in general because long journeys "
     "add environmental costs and supply risks that outweigh "
     "the gain for consumers.",
  vi="Chuỗi cung ứng hiện đại giúp thực phẩm từ xa có giá phải "
     "chăng và được bán quanh năm, nhưng tôi xem xu hướng này "
     "chủ yếu tiêu cực nói chung vì vận chuyển đường dài làm "
     "tăng chi phí môi trường và rủi ro nguồn cung, lớn hơn lợi "
     "ích cho người mua.",
  idea="Lập trường: chủ yếu tiêu cực nói chung, chi phí/rủi ro "
       "lớn hơn lợi ích",
  words=["mainly negative in general", "available year-round"],
  structure="Modern supply chains make food from distant "
            "sources affordable and available [nội dung], but I "
            "regard the trend as mainly negative in general "
            "because long journeys add environmental costs and "
            "supply risks that outweigh the [nội dung] for "
            "consumers.")
R("de41", "default", "conclusion", None, "conclusion",
  en="Food travels long distances because storage, transport "
     "and large orders can make distant supply commercially "
     "viable. I regard the development as mainly negative "
     "overall, because the environmental cost and supply risk "
     "of such journeys outweigh the advantage over local "
     "alternatives.",
  vi="Thực phẩm đi xa vì bảo quản, vận chuyển và đơn hàng lớn "
     "có thể giúp nguồn xa khả thi về kinh tế. Tôi coi xu hướng "
     "chủ yếu tiêu cực xét tổng thể, vì chi phí môi trường và "
     "rủi ro nguồn cung của các hành trình ấy lớn hơn lợi thế "
     "so với hàng địa phương.",
  idea="Khép lập luận: chủ yếu tiêu cực tổng thể, chi phí/rủi ro "
       "lớn hơn lợi thế",
  words=["mainly negative overall", "commercially viable"],
  structure="Food travels long distances because storage, "
            "transport and large orders can make distant supply "
            "commercially [nội dung]. I regard the development "
            "as mainly negative overall, because the "
            "environmental cost and supply risk of such journeys "
            "outweigh the [nội dung] over local alternatives.")
for rt in ("primary", "editorial_2026_alternative"):
    R("de41", "default", "body2", rt, "b2s1",
      en="This system has real benefits for food availability, "
         "but long-distance supply is mainly a drawback because "
         "it increases emissions and leaves retailers exposed to "
         "disruption without meaningfully improving what "
         "consumers can buy.",
      vi="Hệ thống này giúp thực phẩm dễ mua hơn, nhưng cung ứng "
         "từ xa chủ yếu là bất lợi vì nó làm tăng phát thải và "
         "khiến nhà bán lẻ dễ bị gián đoạn nguồn cung mà ít cải "
         "thiện lựa chọn của người mua.",
      idea="Luận điểm chính: cung ứng từ xa chủ yếu bất lợi, phát "
           "thải và gián đoạn",
      words=["real benefits for food availability",
             "mainly a drawback"],
      structure="This system has real benefits for food "
                "[nội dung], but long-distance supply is mainly a "
                "drawback because it increases emissions and "
                "leaves retailers exposed to disruption without "
                "meaningfully improving what consumers can "
                "[nội dung].")

# de69 largely_agree: higher only when clear -> general.
R("de69", "largely_agree", "conclusion", None, "conclusion",
  en="I largely agree that senior managers should have much "
     "higher salaries than other workers in general, because "
     "of the scale of their responsibilities and the scarcity "
     "of suitable candidates. Bonuses and other executive "
     "rewards are separate questions and do not by themselves "
     "justify the salary gap.",
  vi="Tôi phần lớn đồng ý rằng quản lý cấp cao nên có lương cao "
     "hơn nhiều so với người lao động khác nói chung, vì quy mô "
     "trách nhiệm và sự khan hiếm ứng viên phù hợp. Tiền thưởng "
     "và các khoản đãi ngộ điều hành khác là vấn đề riêng và tự "
     "chúng không biện minh cho chênh lệch lương.",
  idea="Kết đồng ý phần lớn: lương cao hơn nhiều nói chung vì "
       "trách nhiệm và khan hiếm, thưởng là vấn đề riêng",
  words=["much higher salaries than other workers in general",
         "Bonuses and other executive rewards are separate"],
  structure="I largely agree that senior managers should have "
            "much higher salaries than other workers in "
            "[nội dung], because of the scale of their "
            "responsibilities and the scarcity of suitable "
            "candidates. Bonuses and other executive rewards are "
            "separate questions and do not by themselves justify "
            "the salary [nội dung].")

# de129 default: disadvantages greater only when -> overall.
R("de129", "default", "intro", None, "intro2",
  en="Places are becoming more alike because global firms "
     "repeat shop formats and developers reuse building plans. "
     "I regard the disadvantages as greater overall, because "
     "the convenience of familiar services comes at the cost "
     "of local identity and independent businesses.",
  vi="Các nơi ngày càng giống nhau vì doanh nghiệp toàn cầu lặp "
     "lại mô hình cửa hàng và nhà phát triển tái sử dụng bản "
     "thiết kế. Tôi cho rằng bất lợi lớn hơn xét tổng thể, vì "
     "sự tiện lợi của dịch vụ quen thuộc phải đánh đổi bằng bản "
     "sắc địa phương và các cơ sở kinh doanh độc lập.",
  idea="Lập trường: bất lợi lớn hơn tổng thể, tiện lợi đánh đổi "
       "bản sắc và kinh doanh độc lập",
  words=["disadvantages as greater overall", "local identity"],
  structure="Places are becoming more alike because global "
            "firms repeat shop formats and developers reuse "
            "building plans. I regard the disadvantages as "
            "greater [nội dung], because the convenience of "
            "familiar services comes at the cost of local "
            "identity and independent [nội dung].")
R("de129", "default", "conclusion", None, "conclusion",
  en="Places become more similar because firms and developers "
     "can save time and money by repeating familiar formats. I "
     "consider the disadvantages greater overall, because the "
     "resulting convenience comes at the cost of distinctive "
     "places and businesses that are difficult to restore.",
  vi="Nơi chốn giống nhau vì doanh nghiệp và nhà phát triển "
     "tiết kiệm thời gian và tiền bằng cách lặp mẫu quen. Tôi "
     "coi bất lợi lớn hơn xét tổng thể, vì tiện lợi đổi bằng "
     "nơi chốn và cơ sở riêng khó khôi phục.",
  idea="Khép lập luận: bất lợi lớn hơn tổng thể, nơi chốn riêng "
       "khó khôi phục",
  words=["disadvantages greater overall", "difficult to restore"],
  structure="Places become more similar because firms and "
            "developers can save time and money by repeating "
            "familiar [nội dung]. I consider the disadvantages "
            "greater overall, because the resulting convenience "
            "comes at the cost of distinctive places and "
            "businesses that are difficult to [nội dung].")
for rt in ("primary", "editorial_2026_alternative"):
    R("de129", "default", "body2", rt, "b2s1",
      en="The disadvantages outweigh the advantages overall "
         "because convenience is gained at the cost of local "
         "identity and economic diversity.",
      vi="Bất lợi lớn hơn lợi ích xét tổng thể vì sự tiện lợi "
         "đạt được phải đánh đổi bằng bản sắc địa phương và đa "
         "dạng kinh tế.",
      idea="Luận điểm chính: bất lợi lớn hơn lợi ích tổng thể, "
           "đánh đổi bản sắc và đa dạng",
      words=["disadvantages outweigh the advantages overall"],
      structure="The disadvantages outweigh the advantages "
                "[nội dung] because convenience is gained at the "
                "cost of local identity and economic diversity.")

# ================================================================
# (2)+(3) E cue head/idiom completions (hand-read copies)
# ================================================================
CUE("period after birth creates intensive care",
    "period after birth creates intensive care needs", de="de70")
CUE("creates intensive care", "creates intensive care needs",
    de="de70")
CUE("parent paying both rent and childcare",
    "parent paying both rent and childcare fees", de="de8")
CUE("games are not inherently", "games are not inherently harmful",
    de="de16")
CUE("very long food supply", "very long food supply chains",
    de="de21")
CUE("outside influences become increasingly",
    "outside influences become increasingly important", de="de30")
CUE("penalties for repeat drink-driving raise the cost of risky",
    "penalties for repeat drink-driving raise the cost of risky choices",
    de="de63")
CUE("should be set nationally",
    "should be set nationally according to capacity", de="de65")
CUE("clear guidance on a takeaway",
    "clear guidance on a takeaway box", de="de68")
CUE("should not concentrate",
    "should not concentrate on works from their own country",
    de="de83")
CUE("prompt changes to the way",
    "prompt changes to the way officials make decisions",
    de="de114")
CUE("more prone to accidents due",
    "more prone to accidents due to inexperience", de="de117")
CUE("prone to accidents due",
    "prone to accidents due to inexperience", de="de117")
CUE("are becoming increasingly", "are becoming increasingly alike",
    de="de129")
CUE("tell local stories as well",
    "tell local stories as well as providing the stories themselves",
    de="de133")
CUE("Excessive pressure is mainly",
    "Excessive pressure is mainly negative", de="de139")
CUE("allocated mainly",
    "allocated mainly according to how severe a need is and "
    "how effectively aid can meet it",
    de="de142")
CUE("some advertising encourages people to buy",
    "some advertising encourages people to buy products they do not really need",
    de="de148")

# ================================================================
# Assert every cue of every touched record is a verbatim
# word-boundary subspan of its EN; then write.
# ================================================================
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
    print("round40_hand2026: FAILED checks")
    for b in bad + missing:
        print(" ", b)
    sys.exit(1)
for fn in FILES:
    if not DRY:
        (ROOT / fn).write_text(
            json.dumps(DATA[fn], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")
print(f"round40_hand2026: {len(changes)} field changes, "
      f"{len(seen)} records touched"
      + (" (dry-run)" if DRY else ""))
for c in changes:
    print(" ", c)
