#!/usr/bin/env python3
"""Round-37 HAND-EDIT fixes, source-2026 + handwriting only.

Owner order: rules scan for candidates only; final content is
hand-written per record.  No generation logic: every replacement
below is an exact hand-written value for named record paths
(the alone-structure list is exact old->new structure text,
hand-read per unique sentence).  Owns ONLY 2026.json +
handwriting.json (+ this script).  No overlay/2025/JS/docs,
no commit/push.  Idempotent.  Every cue asserted verbatim
(word-boundary) in its EN.

Scope (reports .r31b/manifest.md + .r31e/report.md, base de22bb0):
(1) E 2026 blocking: de23 structure retains essential "alone"
(all copies, see scan list); de30 cue "shape development by
affecting" completed with its object clause and structure
retains head noun "access" (gives the child access to...),
both stance copies; de93 cue "cannot easily" completed to
"individuals cannot easily control" and route label re-gisted
to delivery-history reuse (both stance copies).
(2) B minors, source side: de37 view_b body1 primary
route_label shop-access -> food-safety rules (the route it
labels); de37 b1s2 pro-state reason hedged/attributed with
limited-role limit, both routes; de142 integrated bodies
rewritten own-voice enacting the domestic-reserve /
rest-by-severity-and-effectiveness split, both routes.
(3) E minors 2026 (alt routes de45/de86/de98/de83/de92/de23/
de118/de30/de93/de17/de51/de127): weak/fragment cues completed
to full collocations/complements/lists on every identical
copy, VI/idea/title hand fixes (de45/de23 idea prefix, de23
VI, de118 VI added "Tuy nhiên" removed, de17 idea/title).
(4) Guided handwriting minors, both sides (+ de1 source
copies of the same cues).
(5) Corpus scans, hand-read: structure essential-adverb
deletion -- "only" 0 deletions (always retained); "alone"
117 records / 60 unique sentences, alone retained outside
the slot in every one (exact list below); head-noun deletion
"gives the [ ] to" -- only de30 x2, fixed in (1); cue ending
modal(+adverb) with main verb missing -- de26/de31/de66/de93,
completed below; cue ending transitive -ing -- de30
"affecting" x2 fixed in (1), de72 "are changing" / de147
"keep changing" hand-read as complete intransitive clauses,
rejected.
OVERLAY NOTES (verified read-only in academic-v2.json year2026,
NOT edited here; for overlay worker): de37 view_b_stronger
position still flips ("Mac du nha nuoc co ca quyen luc lan
trach nhiem bao dam cong dan co che do an lanh manh, toi tin
moi ca nhan cuoi cung van phai chiu trach nhiem...") vs source
intro2/conclusion/body1 limited-role -- B blocking, overlay
field only, no position/label field exists in 2026.json;
de93 disadvantages_outweigh label garbled ("Bat loi lon hon
khi gioi han truy cap, dung lai yeu") -- hand-write a clear
disadvantages-outweigh label; generic stance labels de125
integrated "Tich hop hai phia" / view_b "Quan diem B manh
hon", de138 view_a/view_b/integrated generic, de37 view_a/
view_b generic + integrated "Tich hop hai quan diem" --
complete each with its actual position gist.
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


def _all_recs(de):
    for st, sv in D[de]["stances"].items():
        for sec in ("body1", "body2", "intro", "conclusion"):
            for k, val in sv.get(sec, {}).items():
                if isinstance(val, dict) and "en" in val:
                    yield _rec(de, st, sec, None, k)
                elif isinstance(val, dict):
                    for slot in val:
                        yield _rec(de, st, sec, k, slot)


def R(de, st, sec, rt, slot, **fields):
    path, r = _rec(de, st, sec, rt, slot)
    for f, v in fields.items():
        _set(path, r, f, list(v) if f == "words" else v)
    touched.append((path, r))


def T(de, st, sec, routes, slot, en, vi, idea, words, structure):
    for rt in routes:
        R(de, st, sec, rt, slot, en=en, vi=vi, idea=idea,
          words=words, structure=structure)


def C(de, st, sec, rt, slot, old, new):
    path, r = _rec(de, st, sec, rt, slot)
    words = list(r["words"])
    if old in words:
        words[words.index(old)] = new
        _set(path, r, "words", words)
    elif new not in words:
        interim = [w for w in words if new.startswith(w + " ")]
        if len(interim) == 1:
            words[words.index(interim[0])] = new
            _set(path, r, "words", words)
        else:
            missing.append(f"{path} cue {old!r} -> {new!r}")
    touched.append((path, r))


def CALL(de, old, new):
    """Hand cue replacement on every copy of that exact cue in de."""
    found = 0
    for path, r in _all_recs(de):
        if old in r["words"]:
            words = list(r["words"])
            words[words.index(old)] = new
            _set(path, r, "words", words)
            touched.append((path, r))
            found += 1
    if not found:
        if not any(new in r["words"] for _, r in _all_recs(de)):
            missing.append(f"{de} cue {old!r} -> {new!r} (no copy)")


def S(de, old, new):
    """Exact hand-written structure replacement, all copies in de."""
    found = 0
    for path, r in _all_recs(de):
        if r["structure"] == old:
            _set(path, r, "structure", new)
            touched.append((path, r))
            found += 1
    if not found:
        if not any(r["structure"] == new for _, r in _all_recs(de)):
            missing.append(f"{de} structure {old!r} (no copy)")


def L(de, st, sec, rt, label):
    path = f"2026.json/{de}/stances/{st}/route_labels/{sec}/{rt}"
    _set(path, D[de]["stances"][st]["route_labels"][sec], rt, label)


def HW(side, slot, **fields):
    path, r = f"handwriting.json/{side}/{slot}", H[side][slot]
    for f, v in fields.items():
        _set(path, r, f, list(v) if f == "words" else v)
    touched.append((path, r))


def HC(side, slot, old, new):
    path, r = f"handwriting.json/{side}/{slot}", H[side][slot]
    words = list(r["words"])
    if old in words:
        words[words.index(old)] = new
        _set(path, r, "words", words)
    elif new not in words:
        missing.append(f"{path} cue {old!r} -> {new!r}")
    touched.append((path, r))


ALT = ["primary", "alternative"]

# ================================================================
# 1. E blocking de30 + de93 (de23 alone is in the scan list, §5).
# ================================================================
CALL("de30", "shape development by affecting",
     "shape development by affecting which experiences outside "
     "the home are available in the first place")
CALL("de30", "particular group of adults",
     "access to a particular group of adults and peers")
S("de30",
  "A parent who arranges a regular [nội dung] gives the "
  "[nội dung] to a particular [nội dung] of adults and peers.",
  "A parent who arranges a regular [nội dung] gives the "
  "[nội dung] access to a particular [nội dung] of adults "
  "and peers.")
CALL("de93", "cannot easily", "individuals cannot easily control")
L("de93", "disadvantages_outweigh", "body2",
  "editorial_2026_alternative",
  "Thay thế — lịch sử giao hàng bị dùng lại để phân nhóm "
  "khách phục vụ tiếp thị")
L("de93", "advantages_outweigh", "body1",
  "editorial_2026_alternative",
  "Thay thế — lịch sử giao hàng bị dùng lại để phân nhóm "
  "khách phục vụ tiếp thị")

# ================================================================
# 2. B minors: de37 label + b1s2 hedge; de142 integrated split.
# ================================================================
L("de37", "view_b_stronger", "body1", "primary",
  "Chính — nhà nước thực thi quy tắc an toàn thực phẩm, ngăn "
  "sản phẩm không an toàn tới cửa hàng")
T("de37", "view_b_stronger", "body1", ALT, "b1s2",
  "Supporters of a state duty point out that many citizens "
  "lack the time, knowledge or resources to make healthy "
  "choices, especially those from disadvantaged backgrounds; "
  "that constraint supports safety rules and honest "
  "information, not a state duty to decide what people eat.",
  "Người ủng hộ nghĩa vụ của nhà nước chỉ ra rằng nhiều công "
  "dân thiếu thời gian, kiến thức hoặc nguồn lực để lựa chọn "
  "lành mạnh, đặc biệt là người có hoàn cảnh khó khăn; hạn "
  "chế đó biện minh cho quy tắc an toàn và thông tin trung "
  "thực, không phải nghĩa vụ của nhà nước trong việc quyết "
  "định người dân ăn gì.",
  "Nhượng bộ có giới hạn: thiếu thời gian/kiến thức/nguồn "
  "lực chỉ biện minh an toàn + thông tin trung thực, không "
  "phải nhà nước quyết định bữa ăn",
  ["lack the time, knowledge or resources to make healthy "
   "choices",
   "not a state duty to decide what people eat"],
  "Supporters of a state duty point out that many citizens "
  "lack the [nội dung], [nội dung] or resources to make "
  "healthy choices, especially those from disadvantaged "
  "backgrounds; that constraint supports safety rules and "
  "honest information, not a state duty to decide what "
  "people eat.")
T("de142", "integrated", "body1", ALT, "b1s1",
  "Charities should reserve some resources for urgent needs "
  "in their own communities, because local knowledge helps "
  "them find people whom a distant organisation might miss.",
  "Tổ chức từ thiện nên dành một phần nguồn lực cho nhu cầu "
  "khẩn cấp trong cộng đồng của mình, vì hiểu biết địa "
  "phương giúp họ tìm thấy những người mà một tổ chức ở xa "
  "có thể bỏ sót.",
  "Tích hợp phía trong nước: dành một phần cho nhu cầu khẩn "
  "cấp trong cộng đồng của mình",
  ["reserve some resources for urgent needs in their own "
   "communities",
   "local knowledge helps them find people"],
  "Charities should reserve some resources for urgent needs "
  "in their own communities, because local [nội dung] helps "
  "them find people whom a distant organisation might miss.")
T("de142", "integrated", "body1", ALT, "b1s2",
  "That domestic reserve is a limited share, not a "
  "domestic-only rule: nearby charities can identify unmet "
  "needs and monitor how donations are used, while the rest "
  "of their aid follows severity and effectiveness.",
  "Phần dành cho trong nước đó là một phần giới hạn, không "
  "phải quy tắc chỉ giúp trong nước: tổ chức ở gần có thể "
  "xác định nhu cầu chưa được đáp ứng và giám sát cách dùng "
  "tiền quyên góp, trong khi phần viện trợ còn lại đi theo "
  "mức độ nghiêm trọng và hiệu quả.",
  "Phần trong nước có giới hạn; phần còn lại theo mức độ "
  "nghiêm trọng và hiệu quả",
  ["limited share, not a domestic-only rule",
   "rest of their aid follows severity and effectiveness"],
  # Integrator: structure was EN verbatim (no placeholder);
  # hand-masked frame below.
  "That domestic [nội dung] is a limited [nội dung], not a "
  "domestic-only [nội dung]: nearby [nội dung] can identify "
  "unmet [nội dung] and monitor how [nội dung] are used, "
  "while the rest of their aid follows severity and "
  "effectiveness.")
T("de142", "integrated", "body2", ALT, "b2s1",
  "The rest of charitable aid should be allocated mainly by "
  "how severe a need is and how effectively aid can meet "
  "it, rather than by nationality.",
  "Phần viện trợ từ thiện còn lại nên chủ yếu phân bổ theo "
  "mức độ nghiêm trọng của nhu cầu và mức độ hiệu quả mà "
  "viện trợ có thể đáp ứng, thay vì theo quốc tịch.",
  "Tích hợp phía còn lại: phân bổ theo mức độ nghiêm trọng "
  "và hiệu quả, không theo quốc tịch",
  # Integrator: cues completed (no truncated function-word
  # ending), structure hand-masked (was EN verbatim).
  ["allocated mainly by how severe a need is and how "
   "effectively aid can meet it",
   "rather than by nationality"],
  "The rest of charitable [nội dung] should be allocated "
  "mainly by how [nội dung] a need is and how effectively "
  "aid can meet it, rather than by [nội dung].")
T("de142", "integrated", "body2", ALT, "b2s2",
  "An emergency can create an urgent gap in food, water or "
  "shelter in any country, so for that remaining share the "
  "immediate need and the chance of effective help matter "
  "more than a general comparison between nations.",
  "Tình huống khẩn cấp có thể gây thiếu hụt cấp bách về "
  "thực phẩm, nước hoặc nơi ở ở bất kỳ quốc gia nào, nên "
  "với phần còn lại đó, nhu cầu trước mắt và khả năng giúp "
  "hiệu quả quan trọng hơn so sánh chung giữa các quốc gia.",
  "Phần còn lại: nhu cầu trước mắt + khả năng giúp hiệu quả "
  "quyết định",
  ["urgent gap in food, water or shelter",
   "immediate need and the chance of effective help matter "
   "more than a general comparison between nations"],
  # Integrator: structure hand-masked (was EN verbatim).
  "An [nội dung] can create an urgent [nội dung] in food, "
  "water or shelter in any [nội dung], so for that "
  "remaining [nội dung] the immediate need and the chance "
  "of effective help matter more than a general [nội dung] "
  "between nations.")

# ================================================================
# 3. E minors 2026: cues completed (all identical copies),
#    VI/idea/title hand fixes.
# ================================================================
# de45
CALL("de45", "use independently",
     "a method to use independently on a later search")
CALL("de45", "assess information", "find or assess information")
CALL("de45", "internet access",
     "have internet access but are unsure how to find or "
     "assess information")
CALL("de45", "need help narrowing a search",
     "need help narrowing a search and distinguishing an "
     "official record from an unsupported claim")
for _rt in ALT:
    R("de45", "view_b_stronger", "body1", _rt, "b1s1",
      idea="Luận điểm chính: Người ủng hộ thư viện công cộng "
           "miễn phí cho rằng thư viện công cộng miễn phí vẫn "
           "thiết yếu vì tạo cơ hội tiếp cận tri thức công "
           "bằng cho các thành viên xã hội")
# de86
CALL("de86", "reliable locations more expensive to operate",
     "make previously reliable locations more expensive to "
     "operate")
CALL("de86", "extreme heat",
     "extreme heat reduces the crop available from its main "
     "supplier")
CALL("de86", "fill orders", "unable to fill orders")
CALL("de86", "replacement ingredients",
     "pay more for replacement ingredients")
CALL("de86", "enough stock",
     "finding enough stock at short notice")
CALL("de86", "competing firms",
     "competing firms also need those ingredients")
# de98
CALL("de98", "every day", "Keeping the dish on sale every day")
CALL("de98", "recipe and the skill",
     "preserves both the recipe and the skill of preparing it")
CALL("de98", "particular menus",
     "particular menus and eating habits rather than "
     "international fast food as such")
CALL("de98", "portable form",
     "offering its own dish in a quicker, portable form")
C("de98", "largely_disagree", "body1",
  "editorial_2026_alternative", "b1s1", "frequent replacement",
  "frequent replacement can weaken shared cooking routines")
C("de98", "largely_disagree", "conclusion", None, "conclusion",
  "frequent replacement",
  "frequent replacement of traditional foods by "
  "international fast foods")
# de83
CALL("de83", "made by the local makers",
     "choices made by the local makers")
CALL("de83", "suit their materials",
     "altered it to suit their materials or customers")
CALL("de83", "trace a motif", "trace a motif from the book")
CALL("de83", "textile collection",
     "place a local garment beside a pattern book")
CALL("de83", "ideas moved across borders",
     "artistic styles, technologies and ideas moved across "
     "borders")
# de92
CALL("de92", "a young person with less practice",
     "leave a young person with less practice noticing gaps "
     "in a draft")
CALL("de92", "make sense", "make sense to an unfamiliar reader")
CALL("de92", "takes place",
     "most writing takes place under these conditions")
CALL("de92", "quick reply",
     "a quick reply can be useful even if the writer leaves "
     "out context or punctuation")
CALL("de92", "read extended texts",
     "rarely read extended texts or compose sustained "
     "arguments")
# de23 minors (alone structure in scan list)
CALL("de23", "value of a library",
     "value of a library is also apparent when students share "
     "crowded homes")
CALL("de23", "crowded homes",
     "share crowded homes with little space to concentrate")
CALL("de23", "regular place", "regular place to work")
CALL("de23", "connect from home",
     "brief opportunity to connect from home is insufficient")
CALL("de23", "shared equipment",
     "provide guidance, shared equipment or study space")
CALL("de23", "assess sources",
     "assess sources, complete digital tasks or concentrate "
     "on lengthy study")
for _rt in ("illustrate", "illustrate_and_evaluate"):
    R("de23", "view_b_stronger", "body1", _rt, "b1s1",
      vi="Người ủng hộ thư viện công cộng cho rằng thư viện "
         "vẫn có giá trị khi cung cấp hướng dẫn, thiết bị "
         "dùng chung hoặc chỗ học mà chỉ một máy tính cá "
         "nhân không thể bảo đảm.",
      idea="Luận điểm chính: Người ủng hộ thư viện công cộng "
           "cho rằng thư viện vẫn có giá trị khi cung cấp "
           "hướng dẫn, thiết bị dùng chung hoặc chỗ học mà "
           "chỉ một máy tính cá nhân không thể bảo đảm")
# de118
R("de118", "view_b_stronger", "body2", "alternative", "b2s1",
  vi="Tôi tin thành phố dọc bền vững hơn vì chúng sử dụng "
     "đất hiệu quả hơn và giảm mở rộng đô thị lan tỏa.",
  # Integrator: idea completed to match the new VI ending.
  idea="Luận điểm chính: Tôi tin thành phố dọc bền vững hơn "
       "vì chúng sử dụng đất hiệu quả hơn và giảm mở rộng "
       "đô thị lan tỏa")
CALL("de118", "an existing developed site",
     "accommodate additional homes on an existing developed "
     "site")
CALL("de118", "old apartment block",
     "extra floors on an old apartment block in the city "
     "centre")
CALL("de118", "an outward expansion",
     "roads that would serve an outward expansion")
CALL("de118", "use land more efficiently",
     "use land more efficiently and reduce urban sprawl")
# de30 minors
CALL("de30", "influence the child",
     "allows those people to influence the child")
CALL("de30", "established at home",
     "early attachment, values and daily habits are "
     "established at home")
CALL("de30", "provide emotional security",
     "provide emotional security over many years")
# de93 minors
CALL("de93", "use possible without asking the customer",
     "makes this second use possible without asking the "
     "customer for the information again")
CALL("de93", "behavioural information",
     "expose financial, medical or behavioural information")
CALL("de93", "their past orders",
     "their past orders to determine which offers they receive")
CALL("de93", "digital record", "long digital record")
CALL("de93", "customer's address to deliver an order",
     "collect a customer's address to deliver an order")
S("de93",
  "A [tính từ bổ nghĩa] digital [nội dung] makes this second "
  "use possible without asking the [nội dung] for the "
  "[nội dung].",
  "A [tính từ bổ nghĩa] digital [nội dung] makes this second "
  "use possible without asking the [nội dung] for the "
  "[nội dung] again.")
# de17
CALL("de17", "United Nations",
     "establishment of the United Nations after the Second "
     "World War")
CALL("de17", "Second World War",
     "importance governments attached to cooperation")
CALL("de17", "offered a forum",
     "offered a forum in which governments could discuss "
     "disputes")
CALL("de17", "discuss disputes",
     "discuss disputes and their consequences before further "
     "conflict developed")
CALL("de17", "build such a forum",
     "decision to build such a forum")
for _rt in ALT:
    R("de17", "largely_disagree", "body2", _rt, "b2s2",
      idea="Lý do trực tiếp: Hiệp định thương mại, hiệp ước "
           "ngoại giao và liên minh quân sự từ lâu đã định "
           "hình quan hệ giữa các quốc gia và duy trì ổn "
           "định toàn cầu")
R("de17", "largely_disagree", "body2", "alternative",
  "b2_six_a_detail", title="Cơ chế",
  idea="Cơ chế: Tổ chức tạo ra diễn đàn để các chính phủ "
       "thảo luận tranh chấp và hậu quả trước khi xung đột "
       "mới bùng lên (ý chính)")
# de51
CALL("de51", "revise a choice",
     "revise a choice made before they understood their "
     "options")
CALL("de51", "final assessments", "catch up before final "
     "assessments")
CALL("de51", "returning to education",
     "make returning to education more difficult")
CALL("de51", "trying a practical project",
     "discover a stronger interest after trying a practical "
     "project in another subject")
# de127
CALL("de127", "are removed", "enrolment rises after fees are "
     "removed")
CALL("de127", "public budgets",
     "place heavy pressure on public budgets")
CALL("de127", "spare seats", "lecture hall has spare seats")
CALL("de127", "Additional laboratory sessions",
     "Additional laboratory sessions require equipment, "
     "supplies and trained staff")

# ================================================================
# 4. Guided handwriting minors (+ de1 source copies).
# ================================================================
for _side in ("positive", "negative"):
    HC(_side, "intro1", "writing by hand",
       "writing by hand with a pen, pencil or brush")
    HC(_side, "intro1", "less and less common",
       "becoming less and less common")
HC("positive", "intro2", "see this shift as mainly positive",
   "see this shift as mainly positive because it saves time")
HC("positive", "b1_six_p_result", "little additional work",
   "send the next round of forms through the same system "
   "with little additional work")
HC("positive", "b2s1", "shift is mainly positive",
   "This shift is mainly positive because typing saves time")
HC("positive", "b2s3", "updates one shared document",
   "updates one shared document instead of passing "
   "handwritten drafts around")
HC("positive", "b2s4", "matters mainly in personal messages",
   "matters mainly in personal messages rather than everyday "
   "study or administration")
HC("negative", "b2s1", "some forms of learning",
   "supports fine motor skills and some forms of learning")
HC("negative", "b2s2", "organise information",
   "organise information as they take notes")
HC("negative", "b2_six_a_detail", "guide the pen",
   "guide the pen while watching the shape")
HC("negative", "b2_six_a_result", "repeat these movements",
   "repeat these movements as part of ordinary classroom work")
CALL("de1", "little additional work",
     "send the next round of forms through the same system "
     "with little additional work")
CALL("de1", "repeat these movements",
     "repeat these movements as part of ordinary classroom "
     "work")

# ================================================================
# 5. Scan: modal(+adverb) cue missing main verb, completed.
# ================================================================
CALL("de26", "Reducing the income gap alone cannot",
     "Reducing the income gap alone cannot guarantee happiness")
CALL("de26", "reducing the income gap alone cannot",
     "reducing the income gap alone cannot guarantee happiness")
CALL("de31", "selection tests cannot",
     "selection tests cannot remove this problem")
CALL("de66", "historical example cannot",
     "historical example cannot simply be copied")

# ================================================================
# 6. Scan: structure essential "alone" retained outside slot.
#    60 unique sentences / 117 records, exact old->new text.
# ================================================================
S('de5', 'Promptly sharing the findings gives neighbouring authorities time to adjust testing and prepare [nội dung] before local observations [nội dung] would prompt [nội dung].', 'Promptly sharing the findings gives neighbouring authorities time to adjust testing and prepare [nội dung] before local observations alone would prompt [nội dung].')  # x2
S('de7', 'Someone buying for several relatives can use a [nội dung] before it spoils, whereas a [nội dung] living [nội dung] may waste much of it.', 'Someone buying for several relatives can use a [nội dung] before it spoils, whereas a [nội dung] living alone may waste much of it.')  # x2
S('de11', 'A [nội dung] working [nội dung] may skip the difficult [nội dung] of a [nội dung], [nội dung] through a [nội dung] or stop [nội dung], and no [nội dung] is there to notice.', 'A [nội dung] working alone may skip the difficult [nội dung] of a [nội dung], [nội dung] through a [nội dung] or stop [nội dung], and no [nội dung] is there to notice.')  # x1
S('de17', 'Although friendly relations [nội dung] cannot guarantee effective [nội dung], I largely agree that [tính từ bổ nghĩa] relations between countries matter more than ever because [nội dung] threats and disruptions increasingly require a timely [nội dung] from several governments.', 'Although friendly relations alone cannot guarantee effective [nội dung], I largely agree that [tính từ bổ nghĩa] relations between countries matter more than ever because [nội dung] threats and disruptions increasingly require a timely [nội dung] from several governments.')  # x1
S('de17', '[nội dung] change, [nội dung], and economic crises cross national borders and cannot be solved by any single government acting [nội dung].', '[nội dung] change, [nội dung], and economic crises cross national borders and cannot be solved by any single government acting alone.')  # x4
S('de23', 'Supporters of public libraries argue that libraries remain valuable when they provide [nội dung], shared equipment or study [nội dung] that a personal [nội dung] cannot guarantee.', 'Supporters of public libraries argue that libraries remain valuable when they provide [nội dung], shared equipment or study [nội dung] that a personal [nội dung] alone cannot guarantee.')  # x6
S('de24', 'Hosting an international sporting event is worthwhile only when a realistic budget and verifiable [nội dung] gains, such as useful [nội dung] or additional [nội dung], justify the cost. [nội dung] is insufficient.', 'Hosting an international sporting event is worthwhile only when a realistic budget and verifiable [nội dung] gains, such as useful [nội dung] or additional [nội dung], justify the cost. [nội dung] alone is insufficient.')  # x1
S('de24', 'Hosting a major sporting event is worthwhile only when [nội dung] gains from useful facilities or additional [nội dung] are proportionate to the public cost; [nội dung] is not [nội dung].', 'Hosting a major sporting event is worthwhile only when [nội dung] gains from useful facilities or additional [nội dung] are proportionate to the public cost; [nội dung] alone is not [nội dung].')  # x1
S('de26', 'Although narrowing [nội dung] gaps can reduce [nội dung], I largely disagree that it is the best overall [nội dung] to a happier [nội dung]; reliable public services, safety and social connections address needs that [nội dung] comparisons [nội dung] cannot resolve.', 'Although narrowing [nội dung] gaps can reduce [nội dung], I largely disagree that it is the best overall [nội dung] to a happier [nội dung]; reliable public services, safety and social connections address needs that [nội dung] comparisons alone cannot resolve.')  # x1
S('de26', 'Reducing the [nội dung] cannot guarantee [nội dung] because well-being also depends on [nội dung], relationships, safety, [nội dung] and meaningful work.', 'Reducing the [nội dung] alone cannot guarantee [nội dung] because well-being also depends on [nội dung], relationships, safety, [nội dung] and meaningful work.')  # x2
S('de26', 'Admittedly, reducing the [nội dung] cannot guarantee [nội dung] because well-being also depends on [nội dung], relationships, safety, [nội dung] and meaningful work.', 'Admittedly, reducing the [nội dung] alone cannot guarantee [nội dung] because well-being also depends on [nội dung], relationships, safety, [nội dung] and meaningful work.')  # x2
S('de27', '[nội dung] does not show how much [nội dung] is available for a [nội dung] or whether the local [nội dung] needs the same [nội dung].', '[nội dung] alone does not show how much [nội dung] is available for a [nội dung] or whether the local [nội dung] needs the same [nội dung].')  # x2
S('de29', 'Actually transmitting a distinctive, carefully documented signal could create a testable [nội dung] of a reply that listening [nội dung] cannot provide.', 'Actually transmitting a distinctive, carefully documented signal could create a testable [nội dung] of a reply that listening alone cannot provide.')  # x3
S('de29', 'If a later signal contained independently verified features linked to the [nội dung], it would provide [nội dung] of an [nội dung] rather than [nội dung].', 'If a later signal contained independently verified features linked to the [nội dung], it would provide [nội dung] of an [nội dung] rather than [nội dung] alone.')  # x3
S('de29', 'On balance, I would allow carefully planned transmissions because a reply could produce scientific [nội dung] that listening [nội dung] may never provide. The [nội dung] surrounding [nội dung] makes prior [nội dung] essential.', 'On balance, I would allow carefully planned transmissions because a reply could produce scientific [nội dung] that listening alone may never provide. The [nội dung] surrounding [nội dung] makes prior [nội dung] essential.')  # x1
S('de30', 'With equipment and [nội dung] available over several sessions, pupils can revise their designs and develop skills beyond what they could practise [nội dung].', 'With equipment and [nội dung] available over several sessions, pupils can revise their designs and develop skills beyond what they could practise alone.')  # x2
S('de35', 'A highly competitive [nội dung] may offer few openings, while some careers require abilities that cannot be replaced by [nội dung].', 'A highly competitive [nội dung] may offer few openings, while some careers require abilities that cannot be replaced by [nội dung] alone.')  # x9
S('de45', 'Every [nội dung] should provide free local library [nội dung] because [nội dung], a place to study and opportunities for [nội dung] learning are difficult to replace with [nội dung]. The [nội dung] of the [nội dung] can reflect local demand.', 'Every [nội dung] should provide free local library [nội dung] because [nội dung], a place to study and opportunities for [nội dung] learning are difficult to replace with [nội dung] alone. The [nội dung] of the [nội dung] can reflect local demand.')  # x1
S('de46', 'I completely disagree with the [nội dung] that [nội dung] would make many workers prefer unemployment, since a tolerable [nội dung] preserves income and professional contacts while they look for another [nội dung].', 'I completely disagree with the [nội dung] that [nội dung] alone would make many workers prefer unemployment, since a tolerable [nội dung] preserves income and professional contacts while they look for another [nội dung].')  # x1
S('de48', 'Without a clear starting point, putting off the [nội dung] may seem easier than choosing an [nội dung].', 'Without a clear starting point, putting off the [nội dung] may seem easier than choosing an [nội dung] alone.')  # x1
S('de49', 'Most exceptionally dangerous activities should remain prohibited unless independently checked [nội dung] measures justify a limited [nội dung]; personal [nội dung] does not remove the costs imposed on rescuers and public services. I largely agree that exceptionally dangerous sports should generally be banned unless qualified [nội dung] and enforceable [nội dung] standards reduce the risks to an acceptable [nội dung].', 'Most exceptionally dangerous activities should remain prohibited unless independently checked [nội dung] measures justify a limited [nội dung]; personal [nội dung] alone does not remove the costs imposed on rescuers and public services. I largely agree that exceptionally dangerous sports should generally be banned unless qualified [nội dung] and enforceable [nội dung] standards reduce the risks to an acceptable [nội dung].')  # x1
S('de52', 'Additional [nội dung] before [nội dung] can help people establish finances, careers and caregiving [nội dung], although [nội dung] does not guarantee these advantages.', 'Additional [nội dung] before [nội dung] can help people establish finances, careers and caregiving [nội dung], although [nội dung] alone does not guarantee these advantages.')  # x2
S('de56', '[nội dung] should receive most government teaching funds because national development requires practical [nội dung] that cannot be built through inexpensive [nội dung].', '[nội dung] should receive most government teaching funds because national development requires practical [nội dung] that cannot be built through inexpensive [nội dung] alone.')  # x2
S('de58', 'On balance, retaining printed books carries greater [nội dung] than relying on digital [nội dung], because printed books remain valuable for readers who prefer a physical reading experience, need device-independent [nội dung] or wish to preserve culturally significant editions.', 'On balance, retaining printed books carries greater [nội dung] than relying on digital [nội dung] alone, because printed books remain valuable for readers who prefer a physical reading experience, need device-independent [nội dung] or wish to preserve culturally significant editions.')  # x1
S('de60', 'Humans have strong reasons to prevent many modern extinctions because their rate is often accelerated by [nội dung] rather than natural change [nội dung].', 'Humans have strong reasons to prevent many modern extinctions because their rate is often accelerated by [nội dung] rather than natural change alone.')  # x2
S('de61', 'Although parenting [nội dung] can be useful, I largely disagree that parents should take parenting courses every [nội dung] to ensure a [nội dung] family [nội dung] for [nội dung], because family needs vary widely and [nội dung] cannot ensure that [nội dung].', 'Although parenting [nội dung] can be useful, I largely disagree that parents should take parenting courses every [nội dung] to ensure a [nội dung] family [nội dung] for [nội dung], because family needs vary widely and [nội dung] alone cannot ensure that [nội dung].')  # x1
S('de63', 'A temporary [nội dung] after repeated drink-driving has a more direct [nội dung] than increasing the fine [nội dung].', 'A temporary [nội dung] after repeated drink-driving has a more direct [nội dung] than increasing the fine alone.')  # x2
S('de66', 'Neither source is sufficient [nội dung]: historical context and present-day evidence each do a substantial, distinct part of understanding the [nội dung].', 'Neither source is sufficient alone: historical context and present-day evidence each do a substantial, distinct part of understanding the [nội dung].')  # x1
S('de74', 'Passing shows that the [nội dung] can follow the rule while being observed, but reveals little about the choices made when travelling [nội dung].', 'Passing shows that the [nội dung] can follow the rule while being observed, but reveals little about the choices made when travelling alone.')  # x2
S('de75', 'An [nội dung] can observe the whole [nội dung] and ask the [nội dung] to demonstrate [nội dung] and [nội dung] before working [nội dung].', 'An [nội dung] can observe the whole [nội dung] and ask the [nội dung] to demonstrate [nội dung] and [nội dung] before working alone.')  # x3
S('de77', 'Although higher [nội dung] prices can reduce some environmental damage, I largely disagree because [nội dung] prices [nội dung] are not the best global [nội dung]: many environmental problems have other sources, and affordable alternatives are unevenly available.', 'Although higher [nội dung] prices can reduce some environmental damage, I largely disagree because [nội dung] prices alone are not the best global [nội dung]: many environmental problems have other sources, and affordable alternatives are unevenly available.')  # x1
S('de77', '[nội dung] prices [nội dung] are not the best global [nội dung] because environmental problems have many sources and alternatives are unevenly available.', '[nội dung] prices alone are not the best global [nội dung] because environmental problems have many sources and alternatives are unevenly available.')  # x2
S('de79', 'A legal limit gives that [nội dung] a common rule to point to instead of having to negotiate [nội dung] with the [nội dung] who assigns shifts.', 'A legal limit gives that [nội dung] a common rule to point to instead of having to negotiate alone with the [nội dung] who assigns shifts.')  # x2
S('de81', '[nội dung] and [nội dung] often matter more than [nội dung] because they decide who gets access to opportunities before hard work is rewarded.', '[nội dung] and [nội dung] often matter more than [nội dung] alone because they decide who gets access to opportunities before hard work is rewarded.')  # x2
S('de83', 'Visitors gain a fuller [nội dung] of the [nội dung] and can recognise experiences that a [nội dung] of prominent figures [nội dung] might overlook.', 'Visitors gain a fuller [nội dung] of the [nội dung] and can recognise experiences that a [nội dung] of prominent figures alone might overlook.')  # x2
S('de103', 'Although [nội dung] is crucial for [nội dung], I consider environmental [nội dung] the main benefit of international [nội dung] because a [nội dung] cannot solve [nội dung] or manage a shared [nội dung] by acting [nội dung].', 'Although [nội dung] is crucial for [nội dung], I consider environmental [nội dung] the main benefit of international [nội dung] because a [nội dung] cannot solve [nội dung] or manage a shared [nội dung] by acting alone.')  # x1
S('de103', 'I consider environmental [nội dung] the main benefit of international [nội dung] because many sources of harm cannot be controlled by the affected [nội dung]. Common rules also help [nội dung], but shared standards and monitoring are especially valuable when countries depend on one another to make environmental progress.', 'I consider environmental [nội dung] the main benefit of international [nội dung] because many sources of harm cannot be controlled by the affected [nội dung] alone. Common rules also help [nội dung], but shared standards and monitoring are especially valuable when countries depend on one another to make environmental progress.')  # x1
S('de106', 'Although objects proven to have been taken without consent should be returned, I largely disagree that [nội dung] creates a [nội dung] to return historical objects, because [nội dung] histories and shared cultural ties require [nội dung] decisions.', 'Although objects proven to have been taken without consent should be returned, I largely disagree that [nội dung] alone creates a [nội dung] to return historical objects, because [nội dung] histories and shared cultural ties require [nội dung] decisions.')  # x1
S('de106', 'In conclusion, I largely disagree with return based on [nội dung]: objects proven to have been taken without consent should go back, but documented transfers and objects significant to several communities should normally remain where they are or be shared by agreement.', 'In conclusion, I largely disagree with return based on [nội dung] alone: objects proven to have been taken without consent should go back, but documented transfers and objects significant to several communities should normally remain where they are or be shared by agreement.')  # x1
S('de108', '[nội dung] who leave [nội dung] with [tính từ bổ nghĩa] qualifications and limited work experience may struggle to obtain lawful employment, which is one [nội dung] performs poorly.', '[nội dung] who leave [nội dung] with [tính từ bổ nghĩa] qualifications and limited work experience may struggle to obtain lawful employment, which is one [nội dung] alone performs poorly.')  # x2
S('de111', 'Supporters of government [nội dung] argue that governments carry major [nội dung] because transport systems are shaped by [nội dung], [nội dung] and pricing that individuals cannot change [nội dung].', 'Supporters of government [nội dung] argue that governments carry major [nội dung] because transport systems are shaped by [nội dung], [nội dung] and pricing that individuals cannot change alone.')  # x4
S('de111', 'Governments carry major [nội dung] because transport systems are shaped by [nội dung], [nội dung] and pricing that individuals cannot change [nội dung].', 'Governments carry major [nội dung] because transport systems are shaped by [nội dung], [nội dung] and pricing that individuals cannot change alone.')  # x2
S('de114', 'A consistent [nội dung] between offices may reveal a [nội dung] that no single applicant could demonstrate [nội dung].', 'A consistent [nội dung] between offices may reveal a [nội dung] that no single applicant could demonstrate alone.')  # x1
S('de116', 'Admittedly, [nội dung] creates a significant [nội dung] to help others because [nội dung] can fund needs that [tính từ bổ nghĩa] intentions [nội dung] cannot meet.', 'Admittedly, [nội dung] creates a significant [nội dung] to help others because [nội dung] can fund needs that [tính từ bổ nghĩa] intentions alone cannot meet.')  # x2
S('de116', '[nội dung] creates a significant [nội dung] to help others because [nội dung] can fund needs that [tính từ bổ nghĩa] intentions [nội dung] cannot meet.', '[nội dung] creates a significant [nội dung] to help others because [nội dung] can fund needs that [tính từ bổ nghĩa] intentions alone cannot meet.')  # x2
S('de117', 'A [nội dung] who is better able to resist that [nội dung] may avoid a [nội dung] that vehicle-handling skills [nội dung] would not prevent. That [nội dung] over training, enforcement and [nội dung] design is why the [nội dung] rule can be the best overall measure: it removes the [nội dung] from independent driving instead of only reducing its effects.', 'A [nội dung] who is better able to resist that [nội dung] may avoid a [nội dung] that vehicle-handling skills alone would not prevent. That [nội dung] over training, enforcement and [nội dung] design is why the [nội dung] rule can be the best overall measure: it removes the [nội dung] from independent driving instead of only reducing its effects.')  # x1
S('de117', 'The rule therefore reduces exposure to that [nội dung] during the restricted [nội dung] even if the [nội dung] still needs training later. Unlike training or enforcement [nội dung], it removes that [nội dung], which is why it can outperform measures that only reduce [nội dung] while the youngest novices still drive independently.', 'The rule therefore reduces exposure to that [nội dung] during the restricted [nội dung] even if the [nội dung] still needs training later. Unlike training or enforcement alone, it removes that [nội dung], which is why it can outperform measures that only reduce [nội dung] while the youngest novices still drive independently.')  # x1
S('de117', 'While I acknowledge that a higher driving [nội dung] may reduce some crashes among young drivers, I largely disagree that it is the best [nội dung] to improve [nội dung], because safer junctions, consistent enforcement and [nội dung] are more effective than an [nội dung] rule [nội dung].', 'While I acknowledge that a higher driving [nội dung] may reduce some crashes among young drivers, I largely disagree that it is the best [nội dung] to improve [nội dung], because safer junctions, consistent enforcement and [nội dung] are more effective than an [nội dung] rule alone.')  # x1
S('de117', 'A [nội dung] who is better able to resist that [nội dung] may avoid a [nội dung] that vehicle-handling skills [nội dung] would not prevent.', 'A [nội dung] who is better able to resist that [nội dung] may avoid a [nội dung] that vehicle-handling skills alone would not prevent.')  # x2
S('de117', '[nội dung] requires a more comprehensive [nội dung] because serious hazards affect drivers of all ages and [nội dung] does not measure driving experience.', '[nội dung] requires a more comprehensive [nội dung] because serious hazards affect drivers of all ages and [nội dung] alone does not measure driving experience.')  # x2
S('de117', 'The [nội dung] can practise making the same [nội dung] on several routes and receive [nội dung] before driving [nội dung].', 'The [nội dung] can practise making the same [nội dung] on several routes and receive [nội dung] before driving alone.')  # x1
S('de123', '[nội dung] of the gain from [nội dung] reaches people through improved [nội dung] instead of pay [nội dung].', '[nội dung] of the gain from [nội dung] reaches people through improved [nội dung] instead of pay alone.')  # x2
S('de125', 'Neither picture is complete [nội dung]: real decline and better support each shape a substantial part of later life [nội dung].', 'Neither picture is complete alone: real decline and better support each shape a substantial part of later life [nội dung].')  # x1
S('de126', 'Many residents then gain a [nội dung] that [nội dung] could create [nội dung].', 'Many residents then gain a [nội dung] that [nội dung] could create alone.')  # x1
S('de130', 'The arts provide insights into [nội dung] and subjective experience that scientific measurement [nội dung] does not convey in the same [nội dung].', 'The arts provide insights into [nội dung] and subjective experience that scientific measurement alone does not convey in the same [nội dung].')  # x2
S('de130', '[nội dung] can measure and report on [nội dung], but measurement [nội dung] does not by [nội dung] let audiences inhabit love, [nội dung] or [nội dung] from inside a particular [nội dung].', '[nội dung] can measure and report on [nội dung], but measurement alone does not by [nội dung] let audiences inhabit love, [nội dung] or [nội dung] from inside a particular [nội dung].')  # x2
S('de131', 'I completely disagree with giving [nội dung] a general funding [nội dung] over treating existing [nội dung], because people already suffering need timely [nội dung] and many conditions cannot be prevented through [nội dung].', 'I completely disagree with giving [nội dung] a general funding [nội dung] over treating existing [nội dung], because people already suffering need timely [nội dung] and many conditions cannot be prevented through [nội dung] alone.')  # x1
S('de144', 'A [nội dung] who delivers lasting gains can still receive an unusually [nội dung] reward, but a [nội dung] improvement [nội dung] would not trigger it.', 'A [nội dung] who delivers lasting gains can still receive an unusually [nội dung] reward, but a [nội dung] improvement alone would not trigger it.')  # x3
S('de144', 'If a rule caps salary [nội dung], a [nội dung] could keep the stated salary below the limit and offer [nội dung] benefits or shares instead.', 'If a rule caps salary alone, a [nội dung] could keep the stated salary below the limit and offer [nội dung] benefits or shares instead.')  # x2
S('de151', 'Some offending is linked to addiction, limited skills or financial difficulties, which [nội dung] may not resolve.', 'Some offending is linked to addiction, limited skills or financial difficulties, which [nội dung] alone may not resolve.')  # x6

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
    print("round37_hand2026: FAILED checks")
    for b in bad + missing:
        print(" ", b)
    sys.exit(1)
for fn in FILES:
    if not DRY:
        (ROOT / fn).write_text(
            json.dumps(DATA[fn], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")
print(f"round37_hand2026: {len(changes)} field changes"
      + (" (dry-run)" if DRY else ""))
for c in changes:
    print(" ", c)
