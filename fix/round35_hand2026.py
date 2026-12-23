#!/usr/bin/env python3
"""Round-35 HAND-EDIT fixes, source-2026 + handwriting only.

Owner order: rules scan for candidates only; final content is
hand-written per record.  No generation logic: every replacement
below is an exact hand-written value for named record paths.
Owns ONLY 2026.json + handwriting.json (+ this script).
No overlay/2025/JS/docs, no commit/push.  Idempotent.
Every cue asserted verbatim (word-boundary) in its EN.

Scope: (1) five blocking integrated==stronger collapses
(de153/138/31/37/73) hand-differentiated intro2/conclusion/body
topics EN+VI+idea+words+structure: stronger commits to its view,
integrated is a genuine split; (2) corpus scan of all 39
integrated prompts (77 stronger comparisons): further true
collapses hand-differentiated the same way; (3) B minors
de144/70/108/74/24/131; (4) E de19/de84 + E minors 2026 +
guided handwriting weak cues; (5) corpus cue object-drop scan
(gave/spends/excludes + ditransitive/V-ing/prep complements) and
structure particle/list-boundary slot scan, hand-reviewed.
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


def R(de, st, sec, rt, slot, **fields):
    path, r = _rec(de, st, sec, rt, slot)
    for f, v in fields.items():
        _set(path, r, f, list(v) if f == "words" else v)
    touched.append((path, r))


def T(de, st, sec, routes, slot, en, vi, idea, words, structure):
    """Same hand-written topic text on each named route copy."""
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
    """Hand cue replacement on every copy of that exact cue in de.

    Paths are enumerated from the data at run time only to reach
    the identical copies the hand review named; the replacement
    text itself is the hand-written value above.
    """
    found = 0
    for st, sv in D[de]["stances"].items():
        for sec in ("body1", "body2", "intro", "conclusion"):
            v = sv.get(sec, {})
            for k, val in v.items():
                if isinstance(val, dict) and "en" in val:
                    if old in val["words"]:
                        C(de, st, sec, None, k, old, new); found += 1
                elif isinstance(val, dict):
                    for slot, r in val.items():
                        if old in r["words"]:
                            C(de, st, sec, k, slot, old, new)
                            found += 1
    if not found:
        # idempotent re-run: new cue already present somewhere
        present = False
        for sv in D[de]["stances"].values():
            for sec in ("body1", "body2", "intro", "conclusion"):
                for val in sv.get(sec, {}).values():
                    recs = ([val] if isinstance(val, dict)
                            and "en" in val else val.values())
                    if any(new in r["words"] for r in recs):
                        present = True
        if not present:
            missing.append(f"{de} cue {old!r} -> {new!r} (no copy)")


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
EALT = ["primary", "editorial_2026_alternative"]

# ================================================================
# 1a. de153 view_b (parents) == integrated.  Stronger: parents
#     are the default for normal journeys; public transport is
#     only a safety net.  Integrated: genuine split by barrier.
# ================================================================
R("de153", "view_b_stronger", "intro", None, "intro2",
  en="Although public transport can act as a safety net for the "
     "few families with no safe option, I believe parents should "
     "normally transport their own children to school, because "
     "they know each child's needs and daily arrangements best.",
  vi="Dù giao thông công cộng có thể là lưới an toàn cho số ít "
     "gia đình không có lựa chọn an toàn, tôi cho rằng cha mẹ "
     "nên thường tự đưa con đến trường, vì họ hiểu rõ nhất nhu "
     "cầu và lịch sinh hoạt hằng ngày của từng trẻ.",
  idea="Lập trường B: cha mẹ là mặc định, nhà nước chỉ là lưới "
       "an toàn cho số ít không có lựa chọn an toàn",
  words=["act as a safety net", "normally transport their own children"],
  structure="Although public transport can act as a [nội dung] "
            "for the few families with no safe option, I believe "
            "parents should normally transport their own "
            "[nội dung] to school, because they know each "
            "child's needs and daily arrangements best.")
R("de153", "view_b_stronger", "conclusion", None, "conclusion",
  en="On balance, school journeys should remain a parental "
     "responsibility as the normal rule, with public support "
     "reserved for exceptional cases where no safe family "
     "arrangement is possible.",
  vi="Nhìn chung, việc đưa trẻ đến trường nên vẫn là trách "
     "nhiệm của cha mẹ như quy tắc thông thường, còn hỗ trợ "
     "công chỉ dành cho trường hợp ngoại lệ khi gia đình không "
     "thể thu xếp an toàn.",
  idea="Khép lập luận B: cha mẹ là quy tắc, hỗ trợ công chỉ cho "
       "ngoại lệ không thu xếp được an toàn",
  words=["remain a parental responsibility", "reserved for exceptional cases"],
  structure="On balance, school journeys should remain a "
            "[nội dung] responsibility as the normal rule, with "
            "public support reserved for [nội dung] cases where "
            "no safe family arrangement is possible.")
R("de153", "integrated", "intro", None, "intro2",
  en="Responsibility should be genuinely shared according to "
     "the journey: governments should guarantee transport where "
     "distance, cost or safety is a real barrier, while parents "
     "take charge of the many journeys that are short and "
     "manageable.",
  vi="Trách nhiệm nên được chia sẻ thực chất theo hành trình: "
     "chính phủ bảo đảm đưa đón khi khoảng cách, chi phí hay "
     "an toàn là rào cản thực sự, còn cha mẹ phụ trách nhiều "
     "hành trình ngắn và thu xếp được.",
  idea="Tích hợp: chia sẻ thực chất theo hành trình, nhà nước "
       "lo rào cản thật, cha mẹ lo hành trình ngắn thu xếp được",
  words=["genuinely shared according to the journey",
         "distance, cost or safety is a real barrier"],
  structure="Responsibility should be genuinely shared "
            "according to the [nội dung]: governments should "
            "guarantee transport where distance, cost or safety "
            "is a real [nội dung], while parents take charge of "
            "the many journeys that are short and manageable.")
R("de153", "integrated", "conclusion", None, "conclusion",
  en="Neither side should carry the whole burden: public "
     "provision and parental responsibility each cover a "
     "substantial share, divided by how practical and safe the "
     "journey is for the family.",
  vi="Không phía nào nên gánh toàn bộ: dịch vụ công và trách "
     "nhiệm của cha mẹ mỗi bên đảm nhận một phần đáng kể, phân "
     "chia theo mức độ khả thi và an toàn của hành trình đối "
     "với gia đình.",
  idea="Khép tích hợp: mỗi bên một phần đáng kể, chia theo độ "
       "khả thi và an toàn của hành trình",
  words=["Neither side should carry the whole burden",
         "each cover a substantial share"],
  structure="Neither side should carry the whole [nội dung]: "
            "public provision and parental responsibility each "
            "cover a substantial [nội dung], divided by how "
            "practical and safe the journey is for the family.")
T("de153", "view_b_stronger", "body1", ALT, "b1s1",
  "Public school transport has a limited role as a safety net "
  "for children whose families genuinely cannot arrange a safe "
  "journey.",
  "Đưa đón học sinh công cộng chỉ có vai trò giới hạn như lưới "
  "an toàn cho trẻ mà gia đình thực sự không thể thu xếp hành "
  "trình an toàn.",
  "Quan điểm A giới hạn: đưa đón công chỉ là lưới an toàn khi "
  "gia đình không thu xếp được",
  ["limited role as a safety net", "genuinely cannot arrange a safe journey"],
  "Public school transport has a limited role as a [nội dung] "
  "for children whose families genuinely cannot arrange a safe "
  "[nội dung].")
T("de153", "view_b_stronger", "body2", ALT, "b2s1",
  "I believe parents should be the normal providers of school "
  "journeys, because manageable trips let them respond to a "
  "child's needs and adjust to family routines.",
  "Tôi cho rằng cha mẹ nên là người đưa đón thông thường, vì "
  "hành trình thu xếp được cho phép họ đáp ứng nhu cầu của trẻ "
  "và điều chỉnh theo nếp sinh hoạt gia đình.",
  "Luận điểm chính B: cha mẹ là người đưa đón mặc định vì đáp "
  "ứng nhu cầu và nếp nhà",
  ["normal providers of school journeys", "adjust to family routines"],
  "I believe parents should be the normal [nội dung] of school "
  "journeys, because manageable trips let them respond to a "
  "child's needs and adjust to family [nội dung].")
T("de153", "integrated", "body1", ALT, "b1s1",
  "Government-organised transport should cover a substantial "
  "share of journeys, namely those where income, distance or "
  "safety would otherwise block attendance.",
  "Đưa đón do chính phủ tổ chức nên đảm nhận một phần đáng kể "
  "các hành trình, cụ thể là những hành trình mà thu nhập, "
  "khoảng cách hay an toàn nếu không sẽ cản trở việc đến trường.",
  "Tích hợp phía A: nhà nước đảm nhận phần đáng kể khi thu "
  "nhập/khoảng cách/an toàn cản trở đến trường",
  ["cover a substantial share of journeys",
   "would otherwise block attendance"],
  "Government-organised transport should cover a substantial "
  "[nội dung] of journeys, namely those where income, distance "
  "or safety would otherwise block [nội dung].")
T("de153", "integrated", "body2", ALT, "b2s1",
  "Parents should likewise cover a substantial share, taking "
  "charge of short, manageable journeys where they can respond "
  "to a child's needs and family routines.",
  "Cha mẹ cũng nên đảm nhận một phần đáng kể, phụ trách các "
  "hành trình ngắn, thu xếp được, nơi họ có thể đáp ứng nhu cầu "
  "của trẻ và nếp sinh hoạt gia đình.",
  "Tích hợp phía B: cha mẹ đảm nhận phần đáng kể với hành "
  "trình ngắn thu xếp được",
  ["likewise cover a substantial share", "short, manageable journeys"],
  "Parents should likewise cover a substantial [nội dung], "
  "taking charge of short, manageable [nội dung] where they "
  "can respond to a child's needs and family routines.")

# ================================================================
# 1b. de138 view_b (no separate subject, use existing lessons)
#     == integrated (embed in existing lessons).  Stronger: no
#     timetable place at all; news only incidentally serves core
#     subjects.  Integrated: regular embedded strand.
# ================================================================
R("de138", "view_b_stronger", "intro", None, "intro2",
  en="Although international news can broaden students' "
     "horizons, I oppose giving it any regular place in the "
     "timetable, whether as a separate subject or as an "
     "embedded strand, because core learning time is too "
     "limited.",
  vi="Dù tin quốc tế có thể mở rộng tầm nhìn của học sinh, tôi "
     "phản đối dành cho nó bất kỳ vị trí thường xuyên nào trong "
     "thời khóa biểu, dù là môn riêng hay mạch lồng ghép, vì "
     "thời gian học cốt lõi quá hạn chế.",
  idea="Lập trường B: không vị trí thường xuyên nào trong thời "
       "khóa biểu, kể cả lồng ghép",
  words=["any regular place in the timetable", "core learning time is too limited"],
  structure="Although international news can broaden students' "
            "[nội dung], I oppose giving it any regular place "
            "in the timetable, whether as a separate subject "
            "or as an embedded [nội dung], because core "
            "learning time is too limited.")
R("de138", "view_b_stronger", "conclusion", None, "conclusion",
  en="On balance, international news should not claim school "
     "time in its own right; teachers may mention a report only "
     "when it directly serves a core-subject objective.",
  vi="Nhìn chung, tin quốc tế không nên chiếm thời gian học "
     "như một nội dung tự thân; giáo viên chỉ nên nhắc một bản "
     "tin khi nó phục vụ trực tiếp mục tiêu của môn cốt lõi.",
  idea="Khép lập luận B: tin quốc tế không chiếm giờ học tự "
       "thân, chỉ nhắc khi phục vụ mục tiêu môn cốt lõi",
  words=["should not claim school time in its own right",
         "directly serves a core-subject objective"],
  structure="On balance, international news should not claim "
            "school [nội dung] in its own right; teachers may "
            "mention a report only when it directly serves a "
            "[nội dung] objective.")
R("de138", "integrated", "intro", None, "intro2",
  en="Schools should protect core subjects and still build "
     "global awareness, so I favour a regular international-news "
     "strand embedded within existing lessons rather than a "
     "separate subject.",
  vi="Trường học nên bảo vệ các môn cốt lõi đồng thời xây dựng "
     "nhận thức toàn cầu, nên tôi ủng hộ một mạch tin quốc tế "
     "thường xuyên lồng ghép trong các tiết học hiện có thay vì "
     "môn riêng.",
  idea="Tích hợp: mạch tin quốc tế thường xuyên lồng ghép, vừa "
       "bảo vệ môn cốt lõi vừa xây nhận thức toàn cầu",
  words=["regular international-news strand",
         "embedded within existing lessons"],
  structure="Schools should protect core [nội dung] and still "
            "build global awareness, so I favour a regular "
            "international-news strand embedded within "
            "existing [nội dung] rather than a separate subject.")
R("de138", "integrated", "conclusion", None, "conclusion",
  en="A timetabled embedded strand gives global awareness a "
     "real, recurring share of school time without sacrificing "
     "core learning to a separate course.",
  vi="Một mạch lồng ghép có trong thời khóa biểu dành cho nhận "
     "thức toàn cầu một phần thời gian học thực chất, lặp lại "
     "thường xuyên mà không hy sinh học cốt lõi cho một môn riêng.",
  idea="Khép tích hợp: mạch lồng ghép có giờ thật, thường xuyên, "
       "không hy sinh môn cốt lõi",
  words=["timetabled embedded strand", "real, recurring share of school time"],
  structure="A timetabled embedded [nội dung] gives global "
            "awareness a real, recurring share of school "
            "[nội dung] without sacrificing core learning to a "
            "separate course.")
T("de138", "view_b_stronger", "body1", ALT, "b1s1",
  "Supporters of studying international news argue that it can "
  "broaden horizons, but that benefit alone does not justify "
  "claiming timetable time.",
  "Người ủng hộ học tin quốc tế cho rằng nó mở rộng tầm nhìn, "
  "nhưng lợi ích đó tự nó không đủ biện minh cho việc chiếm "
  "thời gian trong thời khóa biểu.",
  "Quan điểm A bị giới hạn: mở rộng tầm nhìn chưa đủ để chiếm "
  "giờ thời khóa biểu",
  ["broaden horizons", "does not justify claiming timetable time"],
  "Supporters of studying international news argue that it can "
  "broaden [nội dung], but that benefit alone does not justify "
  "claiming timetable [nội dung].")
T("de138", "view_b_stronger", "body2", ALT, "b2s1",
  "I oppose any regular international-news provision because "
  "every recurring slot displaces core learning that students "
  "need for further study.",
  "Tôi phản đối mọi hình thức dành giờ thường xuyên cho tin "
  "quốc tế vì mỗi khoảng giờ lặp lại đều chiếm chỗ của học cốt "
  "lõi mà học sinh cần cho việc học tiếp.",
  "Luận điểm chính B: mọi giờ thường xuyên cho tin quốc tế đều "
  "chiếm chỗ học cốt lõi",
  ["any regular international-news provision",
   "displaces core learning"],
  'I oppose any regular international-news [nội dung] because every recurring slot displaces core learning that students need for further study.')
T("de138", "integrated", "body1", ALT, "b1s1",
  "Regular guided discussion of international news deserves a "
  "real share of school time because it builds global "
  "awareness and source-checking.",
  "Thảo luận tin quốc tế có hướng dẫn, thường xuyên xứng đáng "
  "có một phần thời gian học thực chất vì nó xây dựng nhận "
  "thức toàn cầu và kỹ năng kiểm chứng nguồn.",
  "Tích hợp phía A: thảo luận thường xuyên xứng đáng có phần "
  "giờ học thực chất",
  ["Regular guided discussion of international news",
   "builds global awareness and source-checking"],
  'Regular guided discussion of international [nội dung] deserves a real share of school time because it builds global awareness and source-checking.')
T("de138", "integrated", "body2", ALT, "b2s1",
  "Embedding that discussion within existing lessons protects "
  "core subjects while still giving news a recurring place.",
  "Lồng ghép thảo luận đó trong các tiết học hiện có vừa bảo "
  "vệ môn cốt lõi vừa dành cho tin tức một vị trí thường xuyên.",
  "Tích hợp phía B: lồng ghép bảo vệ môn cốt lõi mà tin tức "
  "vẫn có vị trí thường xuyên",
  ["Embedding that discussion within existing lessons",
   "giving news a recurring place"],
  "Embedding that discussion within existing [nội dung] "
  "protects core subjects while still giving news a recurring "
  "[nội dung].")

# ================================================================
# 1c. de31 view_a (equal access, same standards) == integrated.
#     Stronger: equal role as principle, standards must reflect
#     actual duties.  Integrated: outcome split by whether the
#     full unchanged standard is met, role by role.
# ================================================================
R("de31", "view_a_stronger", "intro", None, "intro2",
  en="Although some roles impose extreme physical demands, I "
     "believe women should play an equal role in the police and "
     "military, and any standard that excludes them must be "
     "justified by the actual duties of the post.",
  vi="Dù một số vai trò đòi hỏi thể chất cực kỳ cao, tôi cho "
     "rằng phụ nữ nên đóng vai trò bình đẳng trong cảnh sát và "
     "quân đội, và mọi tiêu chuẩn loại trừ họ phải được biện "
     "minh bằng nhiệm vụ thực tế của vị trí.",
  idea="Lập trường A: vai trò bình đẳng là nguyên tắc, tiêu "
       "chuẩn loại trừ phải khớp nhiệm vụ thực tế",
  words=["play an equal role in the police and military",
         "justified by the actual duties of the post"],
  structure="Although some roles impose extreme physical "
            "[nội dung], I believe women should play an equal "
            "role in the police and military, and any standard "
            "that excludes them must be justified by the "
            "actual [nội dung] of the post.")
R("de31", "view_a_stronger", "conclusion", None, "conclusion",
  en="Equal role should be the governing principle: women "
     "belong in these forces on the same terms as men, and "
     "selection tests should measure the work itself rather "
     "than preserve inherited barriers.",
  vi="Vai trò bình đẳng nên là nguyên tắc chi phối: phụ nữ "
     "thuộc về các lực lượng này với điều kiện như nam giới, và "
     "bài kiểm tra tuyển chọn nên đo chính công việc thay vì "
     "giữ lại rào cản thừa hưởng từ trước.",
  idea="Khép lập luận A: bình đẳng là nguyên tắc chi phối, bài "
       "kiểm tra đo công việc chứ không giữ rào cản cũ",
  words=["Equal role should be the governing principle",
         "measure the work itself"],
  structure="Equal role should be the governing [nội dung]: "
            "women belong in these forces on the same terms "
            "as men, and selection tests should measure the "
            "work itself rather than preserve inherited "
            "[nội dung].")
R("de31", "integrated", "intro", None, "intro2",
  en="The answer splits by role: posts should be open to women "
     "who meet the full, unchanged job-specific standard, while "
     "a standard that genuinely predicts operational safety "
     "should not be lowered to produce equal numbers.",
  vi="Đáp án chia theo vai trò: vị trí nên mở cho phụ nữ đáp "
     "ứng đầy đủ tiêu chuẩn đặc thù công việc không thay đổi, "
     "trong khi tiêu chuẩn thực sự dự báo an toàn tác chiến "
     "không nên bị hạ thấp để tạo số lượng bình đẳng.",
  idea="Tích hợp: chia theo vai trò, mở khi đạt đủ tiêu chuẩn "
       "không đổi, không hạ chuẩn an toàn để cân số lượng",
  words=["answer splits by role",
         "full, unchanged job-specific standard"],
  structure="The answer splits by [nội dung]: posts should be "
            "open to women who meet the full, unchanged "
            "job-specific [nội dung], while a standard that "
            "genuinely predicts operational safety should not "
            "be lowered to produce equal numbers.")
R("de31", "integrated", "conclusion", None, "conclusion",
  en="Overall, equal opportunity and unlowered operational "
     "standards share the decision: individual capability "
     "against the real standard, not gender and not a quota, "
     "decides each appointment.",
  vi="Nhìn chung, cơ hội bình đẳng và tiêu chuẩn tác chiến "
     "không hạ thấp cùng chia sẻ quyết định: năng lực cá nhân "
     "so với tiêu chuẩn thực, không phải giới tính hay hạn "
     "ngạch, quyết định từng vị trí.",
  idea="Khép tích hợp: cơ hội bình đẳng và chuẩn không hạ thấp "
       "cùng quyết định, không theo giới hay hạn ngạch",
  words=["unlowered operational standards share the decision",
         "not gender and not a quota"],
  structure="Overall, equal opportunity and unlowered "
            "operational standards share the [nội dung]: "
            "individual capability against the real standard, "
            "not gender and not a [nội dung], decides each "
            "appointment.")
T("de31", "view_a_stronger", "body1", EALT, "b1s1",
  "Opponents point to extreme physical demands, but average "
  "differences cannot justify excluding women from an equal "
  "role in advance.",
  "Người phản đối nêu đòi hỏi thể chất cực kỳ cao, nhưng khác "
  "biệt trung bình không thể biện minh cho việc loại phụ nữ "
  "khỏi vai trò bình đẳng từ trước.",
  "Quan điểm B bị giới hạn: khác biệt trung bình không biện "
  "minh loại trừ từ trước",
  ["extreme physical demands",
   "cannot justify excluding women from an equal role in advance"],
  "Opponents point to extreme physical [nội dung], but average "
  "differences cannot justify excluding women from an equal "
  "[nội dung] in advance.")
T("de31", "view_a_stronger", "body2", EALT, "b2s1",
  "Women should have an equal role in police and military "
  "forces, with selection based on judgement, discipline, "
  "technical skill and the physical tasks the post actually "
  "requires.",
  "Phụ nữ nên có vai trò bình đẳng trong cảnh sát và quân đội, "
  "với tuyển chọn dựa trên phán đoán, kỷ luật, kỹ năng kỹ "
  "thuật và nhiệm vụ thể chất mà vị trí thực sự đòi hỏi.",
  "Luận điểm chính A: vai trò bình đẳng, tuyển chọn theo năng "
  "lực và nhiệm vụ thực tế",
  ["equal role in police and military forces",
   "physical tasks the post actually requires"],
  "Women should have an equal [nội dung] in police and "
  "military forces, with selection based on judgement, "
  "discipline, technical skill and the physical tasks the "
  "post actually [nội dung].")
T("de31", "integrated", "body1", EALT, "b1s1",
  "Equal opportunity requires that a woman who meets the full "
  "standard for a post is appointed on the same terms as a man.",
  "Cơ hội bình đẳng đòi hỏi phụ nữ đáp ứng đầy đủ tiêu chuẩn "
  "của một vị trí được bổ nhiệm với điều kiện như nam giới.",
  "Tích hợp phía A: đạt đủ tiêu chuẩn thì bổ nhiệm như nam giới",
  ["Equal opportunity requires", "meets the full standard for a post"],
  "Equal opportunity [nội dung] that a woman who meets the "
  "full standard for a [nội dung] is appointed on the same "
  "terms as a man.")
T("de31", "integrated", "body2", EALT, "b2s1",
  "Operational safety requires that the standard itself is not "
  "lowered, so some demanding roles may legitimately admit "
  "few applicants of either sex.",
  "An toàn tác chiến đòi hỏi bản thân tiêu chuẩn không bị hạ "
  "thấp, nên một số vai trò khắt khe có thể hợp lệ chỉ nhận ít "
  "ứng viên của cả hai giới.",
  "Tích hợp phía B: không hạ chuẩn, vai trò khắt khe có thể "
  "chỉ nhận ít ứng viên cả hai giới",
  ["standard itself is not lowered",
   "few applicants of either sex"],
  'Operational safety requires that the standard itself is not lowered, so some demanding roles may legitimately admit few [nội dung] of either sex.')

# ================================================================
# 1d. de37 view_b (individual + gov removes barriers) ==
#     integrated.  Stronger: diet is personal; state limited to
#     honest information and food safety.  Integrated: shared.
# ================================================================
R("de37", "view_b_stronger", "intro", None, "intro2",
  en="Although governments should ensure food is safe and "
     "honestly labelled, I believe a healthy diet is each "
     "individual's own responsibility, because only individuals "
     "make the daily choices that shape what they eat.",
  vi="Dù chính phủ nên bảo đảm thực phẩm an toàn và ghi nhãn "
     "trung thực, tôi cho rằng chế độ ăn lành mạnh là trách "
     "nhiệm của từng cá nhân, vì chỉ cá nhân mới đưa ra lựa "
     "chọn hằng ngày định hình những gì họ ăn.",
  idea="Lập trường B: ăn uống là trách nhiệm cá nhân, nhà nước "
       "chỉ lo an toàn và nhãn trung thực",
  words=["safe and honestly labelled",
         "each individual's own responsibility"],
  structure="Although governments should ensure food is safe and honestly labelled, I believe a healthy diet is each individual's own [nội dung], because only individuals make the daily choices that shape what they eat.")
R("de37", "view_b_stronger", "conclusion", None, "conclusion",
  en="On balance, the state should not take on a duty to "
     "ensure citizens' diets; beyond safety and honest "
     "information, what people eat is their own decision.",
  vi="Nhìn chung, nhà nước không nên nhận nghĩa vụ bảo đảm chế "
     "độ ăn của công dân; ngoài an toàn và thông tin trung "
     "thực, người dân ăn gì là quyết định của chính họ.",
  idea="Khép lập luận B: nhà nước không có nghĩa vụ bảo đảm "
       "chế độ ăn, ngoài an toàn/thông tin là quyết định cá nhân",
  words=["should not take on a duty to ensure citizens' diets",
         "what people eat is their own decision"],
  structure="On balance, the state should not take on a "
            "[nội dung] to ensure citizens' diets; beyond "
            "safety and honest information, what people eat is "
            "their own [nội dung].")
R("de37", "integrated", "intro", None, "intro2",
  en="Responsibility is genuinely shared: individuals manage "
     "their everyday diet, while governments actively make "
     "healthy choices affordable, accessible and easy to "
     "identify.",
  vi="Trách nhiệm được chia sẻ thực chất: cá nhân quản lý chế "
     "độ ăn hằng ngày, còn chính phủ chủ động làm cho lựa chọn "
     "lành mạnh có giá phải chăng, dễ tiếp cận và dễ nhận biết.",
  idea="Tích hợp: chia sẻ thực chất, cá nhân ăn hằng ngày, nhà "
       "nước chủ động tạo điều kiện giá/tiếp cận/nhận biết",
  words=["Responsibility is genuinely shared",
         "affordable, accessible and easy to identify"],
  structure='Responsibility is genuinely shared: individuals manage their everyday diet, while governments actively make healthy choices affordable, accessible and easy to [nội dung].')
R("de37", "integrated", "conclusion", None, "conclusion",
  en="Individual choices and public policy each carry a "
     "substantial share: people decide what they eat, and "
     "governments shape whether the healthy option is "
     "realistically available.",
  vi="Lựa chọn cá nhân và chính sách công mỗi bên gánh một "
     "phần đáng kể: người dân quyết định ăn gì, còn chính phủ "
     "định hình việc lựa chọn lành mạnh có thực sự sẵn có hay không.",
  idea="Khép tích hợp: mỗi bên một phần đáng kể, cá nhân quyết "
       "định, nhà nước định hình tính sẵn có thực tế",
  words=["each carry a substantial share",
         "whether the healthy option is realistically available"],
  structure="Individual choices and public policy each carry "
            "a substantial [nội dung]: people decide what they "
            "eat, and governments shape whether the healthy "
            "option is realistically [nội dung].")
T("de37", "view_b_stronger", "body1", ALT, "b1s1",
  "Governments have a limited role in diet: keeping food safe "
  "and information honest, rather than ensuring what citizens "
  "eat.",
  "Chính phủ có vai trò giới hạn trong ăn uống: giữ thực phẩm "
  "an toàn và thông tin trung thực, thay vì bảo đảm công dân "
  "ăn gì.",
  "Quan điểm A giới hạn: nhà nước chỉ lo an toàn và thông tin "
  "trung thực",
  ["limited role in diet", "rather than ensuring what citizens eat"],
  "Governments have a limited [nội dung] in diet: keeping "
  "food safe and information honest, rather than ensuring "
  "what citizens [nội dung].")
T("de37", "view_b_stronger", "body2", ALT, "b2s1",
  "I believe individuals bear the responsibility for their "
  "diet, because the daily food choices that shape it can only "
  "be made by the individuals themselves.",
  "Tôi cho rằng cá nhân gánh trách nhiệm về chế độ ăn của "
  "mình, vì lựa chọn thực phẩm hằng ngày định hình nó chỉ có "
  "thể do chính cá nhân đưa ra.",
  "Luận điểm chính B: cá nhân gánh trách nhiệm vì chỉ họ chọn "
  "thực phẩm hằng ngày",
  ["individuals bear the responsibility for their diet",
   "daily food choices that shape it"],
  "I believe individuals bear the [nội dung] for their diet, "
  "because the daily food choices that shape it can only be "
  "made by the individuals [nội dung].")
T("de37", "integrated", "body1", ALT, "b1s1",
  "Governments should carry a substantial share by using "
  "regulation and policy to make healthy food affordable and "
  "accessible.",
  "Chính phủ nên gánh một phần đáng kể bằng cách dùng quy định "
  "và chính sách để thực phẩm lành mạnh có giá phải chăng và "
  "dễ tiếp cận.",
  "Tích hợp phía A: nhà nước gánh phần đáng kể qua quy định/"
  "chính sách về giá và tiếp cận",
  ["carry a substantial share",
   "make healthy food affordable and accessible"],
  "Governments should carry a substantial [nội dung] by using "
  "regulation and policy to make healthy food affordable and "
  "[nội dung].")
T("de37", "integrated", "body2", ALT, "b2s1",
  "Individuals should likewise carry a substantial share, "
  "taking responsibility for the everyday food choices they "
  "control.",
  "Cá nhân cũng nên gánh một phần đáng kể, chịu trách nhiệm về "
  "lựa chọn thực phẩm hằng ngày mà họ kiểm soát.",
  "Tích hợp phía B: cá nhân gánh phần đáng kể với lựa chọn "
  "hằng ngày họ kiểm soát",
  ["likewise carry a substantial share",
   "everyday food choices they control"],
  "Individuals should likewise carry a substantial [nội dung], "
  "taking responsibility for the everyday food choices they "
  "[nội dung].")

# ================================================================
# 1e. de73 view_a (schools lead, families reinforce) ==
#     integrated.  Stronger: schools carry main teaching duty.
#     Integrated: co-equal partnership, neither leads overall.
# ================================================================
R("de73", "view_a_stronger", "intro", None, "intro2",
  en="Although parents model everyday waste habits, I believe "
     "schools should carry the main responsibility for teaching "
     "recycling and waste prevention, because only they can "
     "give every child the same principles to practise.",
  vi="Dù cha mẹ làm gương về thói quen rác hằng ngày, tôi cho "
     "rằng trường học nên gánh trách nhiệm chính dạy tái chế và "
     "phòng tránh lãng phí, vì chỉ trường mới cho mọi trẻ cùng "
     "nguyên tắc để thực hành.",
  idea="Lập trường A: trường gánh trách nhiệm chính, chỉ trường "
       "cho mọi trẻ cùng nguyên tắc",
  words=["carry the main responsibility for teaching recycling",
         "give every child the same principles to practise"],
  structure="Although parents model everyday waste [nội dung], "
            "I believe schools should carry the main "
            "responsibility for teaching recycling and waste "
            "prevention, because only they can give every "
            "child the same principles to [nội dung].")
R("de73", "view_a_stronger", "conclusion", None, "conclusion",
  en="On balance, schools should lead decisively: systematic "
     "teaching at school is the main route to correct "
     "recycling, and families play a supporting role at home.",
  vi="Nhìn chung, trường học nên dẫn dắt quyết định: dạy có hệ "
     "thống ở trường là con đường chính tới tái chế đúng, còn "
     "gia đình đóng vai trò hỗ trợ tại nhà.",
  idea="Khép lập luận A: trường dẫn dắt quyết định, gia đình hỗ trợ",
  words=["schools should lead decisively",
         "families play a supporting role at home"],
  structure="On balance, schools should lead [nội dung]: "
            "systematic teaching at school is the main route "
            "to correct recycling, and families play a "
            "supporting [nội dung] at home.")
R("de73", "integrated", "intro", None, "intro2",
  en="Schools and families should share the teaching as "
     "co-equal partners: schools provide common principles and "
     "routines, while families teach the same habits through "
     "daily decisions at home.",
  vi="Trường học và gia đình nên chia sẻ việc dạy như đối tác "
     "ngang hàng: trường cung cấp nguyên tắc và nếp sinh hoạt "
     "chung, còn gia đình dạy cùng thói quen qua quyết định "
     "hằng ngày tại nhà.",
  idea="Tích hợp: đối tác ngang hàng, trường lo nguyên tắc/nếp "
       "chung, gia đình dạy qua quyết định hằng ngày",
  words=["share the teaching as co-equal partners",
         "teach the same habits through daily decisions at home"],
  structure="Schools and families should share the teaching "
            "as co-equal [nội dung]: schools provide common "
            "principles and routines, while families teach "
            "the same habits through daily decisions at "
            "[nội dung].")
R("de73", "integrated", "conclusion", None, "conclusion",
  en="Neither setting leads overall: recycling habits form "
     "when school principles and family practice each do a "
     "substantial, distinct part of the teaching.",
  vi="Không môi trường nào dẫn dắt tổng thể: thói quen tái chế "
     "hình thành khi nguyên tắc ở trường và thực hành ở gia "
     "đình mỗi bên làm một phần dạy đáng kể, riêng biệt.",
  idea="Khép tích hợp: không bên nào dẫn dắt, mỗi bên một phần "
       "dạy đáng kể riêng biệt",
  words=["Neither setting leads overall",
         "substantial, distinct part of the teaching"],
  structure='Neither setting leads [nội dung]: recycling habits form when school principles and family practice each do a substantial, distinct part of the teaching.')
T("de73", "view_a_stronger", "body1", ALT, "b1s1",
  "Parents influence waste habits at home, but home teaching "
  "alone is too uneven to be the main route for every child.",
  "Cha mẹ ảnh hưởng thói quen rác tại nhà, nhưng dạy tại nhà "
  "một mình quá không đồng đều để là con đường chính cho mọi trẻ.",
  "Quan điểm B giới hạn: dạy tại nhà quá không đồng đều để là "
  "con đường chính",
  ["influence waste habits at home",
   "too uneven to be the main route for every child"],
  "Parents influence waste [nội dung] at home, but home "
  "teaching alone is too uneven to be the main route for "
  "every [nội dung].")
T("de73", "view_a_stronger", "body2", ALT, "b2s1",
  "I believe schools should carry the main teaching "
  "responsibility through organised lessons on sorting "
  "recyclable materials and producing less waste.",
  "Tôi cho rằng trường học nên gánh trách nhiệm dạy chính qua "
  "bài học có tổ chức về phân loại vật liệu tái chế và tạo ít "
  "rác hơn.",
  "Luận điểm chính A: trường gánh trách nhiệm dạy chính qua "
  "bài học có tổ chức",
  ["carry the main teaching responsibility",
   "organised lessons on sorting recyclable materials"],
  "I believe schools should carry the main teaching "
  "[nội dung] through organised lessons on sorting recyclable "
  "materials and producing less [nội dung].")
T("de73", "integrated", "body1", ALT, "b1s1",
  "Schools should do a substantial part of the teaching by "
  "giving children from varied backgrounds common recycling "
  "principles.",
  "Trường học nên làm một phần đáng kể việc dạy bằng cách cho "
  "trẻ từ nhiều hoàn cảnh khác nhau nguyên tắc tái chế chung.",
  "Tích hợp phía A: trường làm phần đáng kể, nguyên tắc chung "
  "cho trẻ nhiều hoàn cảnh",
  ["substantial part of the teaching",
   "common recycling principles"],
  'Schools should do a substantial part of the teaching by giving children from varied backgrounds common recycling [nội dung].')
T("de73", "integrated", "body2", ALT, "b2s1",
  "Families should do an equally substantial part by teaching "
  "sorting, reusing and avoiding waste in everyday decisions "
  "at home.",
  "Gia đình nên làm một phần đáng kể ngang bằng bằng cách dạy "
  "phân loại, tái sử dụng và tránh lãng phí trong quyết định "
  "hằng ngày tại nhà.",
  "Tích hợp phía B: gia đình làm phần đáng kể ngang bằng qua "
  "quyết định hằng ngày",
  ["equally substantial part",
   "sorting, reusing and avoiding waste in everyday decisions"],
  "Families should do an equally substantial [nội dung] by "
  "teaching sorting, reusing and avoiding waste in everyday "
  "decisions at [nội dung].")

# ================================================================
# 2. Corpus scan: all 39 integrated prompts, 77 stronger
#    comparisons hand-read (intro2+conclusion+identical body
#    topics).  True collapses beyond the named five (same
#    prescription/ranking+condition): de8A de35A de45B de50A/B
#    de62B de66B de81A de84A de86A de94B de125B de132B de146A
#    de151B (+ de24A/de144A in B minors below).  Near but
#    differentiated by explicit priority/default vs conditional
#    split, left unchanged: de19 de23 de29 de40 de58 de59 de72
#    de75 de96 de103 de104 de111 de118 de133 de137 de140 de142
#    de150 and the non-collapsing side of each prompt below.
# ================================================================
ILL = ["primary", "illustrate", "illustrate_and_evaluate"]

# de8: A satisfaction>security once basic covered == integrated.
R("de8", "view_a_stronger", "intro", None, "intro2",
  en="Although a secure income is valuable, I believe job "
     "satisfaction is more important than job security, because "
     "meaningful work sustains motivation and well-being over "
     "the long term.",
  vi="Dù thu nhập ổn định có giá trị, tôi cho rằng sự hài lòng "
     "trong công việc quan trọng hơn an ninh việc làm, vì công "
     "việc có ý nghĩa duy trì động lực và phúc lợi lâu dài.",
  idea="Lập trường A: hài lòng quan trọng hơn an ninh việc làm",
  words=["job satisfaction is more important than job security",
         "meaningful work sustains motivation and well-being"],
  structure='Although a secure income is valuable, I believe job satisfaction is more important than job [nội dung], because meaningful work sustains motivation and well-being over the [nội dung].')
R("de8", "view_a_stronger", "conclusion", None, "conclusion",
  en="Job satisfaction deserves greater weight than security: "
     "a permanent post that leaves work meaningless does not "
     "compensate for lost motivation.",
  vi="Sự hài lòng trong công việc xứng đáng được coi trọng hơn "
     "an ninh: một vị trí lâu dài khiến công việc vô nghĩa "
     "không bù được động lực đã mất.",
  idea="Khép lập luận A: hài lòng nặng hơn an ninh, vị trí lâu "
       "dài vô nghĩa không bù động lực",
  words=["deserves greater weight than security",
         "does not compensate for lost motivation"],
  structure="Job satisfaction deserves greater [nội dung] than "
            "security: a permanent post that leaves work "
            "meaningless does not compensate for lost "
            "[nội dung].")
R("de8", "integrated", "intro", None, "intro2",
  en="Neither factor wins for every worker: security matters "
     "most when income protects dependants, while satisfaction "
     "matters most once essential needs are safely covered.",
  vi="Không yếu tố nào thắng với mọi lao động: an ninh quan "
     "trọng nhất khi thu nhập bảo vệ người phụ thuộc, còn hài "
     "lòng quan trọng nhất khi nhu cầu thiết yếu đã được bảo đảm.",
  idea="Tích hợp: chia theo hoàn cảnh, an ninh khi nuôi người "
       "phụ thuộc, hài lòng khi thiết yếu đã bảo đảm",
  words=["Neither factor wins for every worker",
         "once essential needs are safely covered"],
  structure='Neither factor wins for every worker: security matters most when income protects [nội dung], while satisfaction matters most once essential needs are safely covered.')
R("de8", "integrated", "conclusion", None, "conclusion",
  en="Overall, the ranking reverses with circumstances, so "
     "security and satisfaction each take priority for "
     "different workers rather than one mattering more in "
     "general.",
  vi="Nhìn chung, thứ hạng đảo ngược theo hoàn cảnh, nên an "
     "ninh và hài lòng mỗi yếu tố ưu tiên với nhóm lao động "
     "khác nhau thay vì một yếu tố quan trọng hơn nói chung.",
  idea="Khép tích hợp: thứ hạng đảo theo hoàn cảnh, không yếu "
       "tố nào quan trọng hơn nói chung",
  words=["ranking reverses with circumstances",
         "each take priority for different workers"],
  structure="Overall, the ranking reverses with [nội dung], so "
            "security and satisfaction each take priority for "
            "different [nội dung] rather than one mattering "
            "more in general.")
T("de8", "view_a_stronger", "body2", ILL, "b2s1",
  "Job satisfaction is the more important factor because "
  "meaningful work sustains motivation over many years.",
  "Sự hài lòng trong công việc là yếu tố quan trọng hơn vì "
  "công việc có ý nghĩa duy trì động lực qua nhiều năm.",
  "Luận điểm chính A: hài lòng quan trọng hơn vì duy trì động lực",
  ["more important factor", "meaningful work sustains motivation"],
  "Job satisfaction is the more important [nội dung] because "
  "meaningful work sustains motivation over many [nội dung].")
T("de8", "integrated", "body1", ILL, "b1s1",
  "For workers whose essential needs are covered, job "
  "satisfaction can matter most because meaningful work "
  "sustains motivation.",
  "Với lao động mà nhu cầu thiết yếu đã được bảo đảm, hài lòng "
  "trong công việc có thể quan trọng nhất vì công việc có ý "
  "nghĩa duy trì động lực.",
  "Tích hợp phía A: hài lòng quan trọng nhất khi thiết yếu đã bảo đảm",
  ["essential needs are covered", "meaningful work sustains motivation"],
  'For workers whose essential needs are covered, job satisfaction can matter most because meaningful work sustains [nội dung].')

# de35: A pursue valued career, realism informs route == integrated.
R("de35", "view_a_stronger", "intro", None, "intro2",
  en="Although career plans need a feasible route, I believe "
     "young people should be free to pursue a career they "
     "genuinely value even when prospects are uncertain, "
     "because interest sustains the effort expertise requires.",
  vi="Dù kế hoạch nghề nghiệp cần một lộ trình khả thi, tôi cho "
     "rằng người trẻ nên tự do theo đuổi nghề họ thực sự coi "
     "trọng ngay cả khi triển vọng chưa chắc chắn, vì hứng thú "
     "duy trì nỗ lực mà chuyên môn đòi hỏi.",
  idea="Lập trường A: tự do theo đuổi nghề coi trọng ngay cả "
       "khi triển vọng chưa chắc",
  words=["free to pursue a career they genuinely value",
         "even when prospects are uncertain"],
  structure="Although career plans need a feasible [nội dung], "
            "I believe young people should be free to pursue "
            "a career they genuinely value even when prospects "
            "are [nội dung], because interest sustains the "
            "effort expertise requires.")
R("de35", "view_a_stronger", "conclusion", None, "conclusion",
  en="Interest should lead the choice: realism may shape the "
     "route and the timetable, but it should not veto a "
     "demanding ambition a young person genuinely values.",
  vi="Hứng thú nên dẫn dắt lựa chọn: tính thực tế có thể định "
     "hình lộ trình và thời gian, nhưng không nên phủ quyết "
     "tham vọng khắt khe mà người trẻ thực sự coi trọng.",
  idea="Khép lập luận A: hứng thú dẫn dắt, thực tế không phủ "
       "quyết tham vọng",
  words=["Interest should lead the choice",
         "should not veto a demanding ambition"],
  structure="Interest should lead the [nội dung]: realism may "
            "shape the route and the timetable, but it should "
            "not veto a demanding [nội dung] a young person "
            "genuinely values.")
R("de35", "integrated", "intro", None, "intro2",
  en="Ambition and realism should share the decision: young "
     "people should aim high, then keep, adjust or replace the "
     "goal according to evidence about aptitude, training and "
     "openings.",
  vi="Tham vọng và tính thực tế nên chia sẻ quyết định: người "
     "trẻ nên đặt mục tiêu cao, rồi giữ, điều chỉnh hoặc thay "
     "mục tiêu theo bằng chứng về năng khiếu, đào tạo và cơ hội việc làm.",
  idea="Tích hợp: tham vọng và thực tế chia sẻ quyết định theo "
       "bằng chứng năng khiếu/đào tạo/cơ hội",
  words=["Ambition and realism should share the decision",
         "keep, adjust or replace the goal according to evidence"],
  structure="Ambition and realism should share the [nội dung]: "
            "young people should aim high, then keep, adjust "
            "or replace the goal according to evidence about "
            "aptitude, training and [nội dung].")
R("de35", "integrated", "conclusion", None, "conclusion",
  en="Overall, neither free choice nor realism wins outright; "
     "a good career plan tests a valued ambition against "
     "evidence and revises it when the evidence requires.",
  vi="Nhìn chung, cả lựa chọn tự do lẫn tính thực tế đều không "
     "thắng tuyệt đối; kế hoạch nghề nghiệp tốt kiểm chứng tham "
     "vọng được coi trọng bằng bằng chứng và sửa nó khi bằng "
     "chứng đòi hỏi.",
  idea="Khép tích hợp: không phía nào thắng tuyệt đối, kiểm "
       "chứng và sửa tham vọng theo bằng chứng",
  words=["neither free choice nor realism wins outright",
         "tests a valued ambition against evidence"],
  structure="Overall, neither free choice nor realism wins "
            "[nội dung]; a good career plan tests a valued "
            "ambition against evidence and revises it when "
            "the evidence [nội dung].")
T("de35", "view_a_stronger", "body2", ILL, "b2s1",
  "Young people should be free to pursue careers they "
  "genuinely value, because personal interest sustains "
  "long-term effort.",
  "Người trẻ nên tự do theo đuổi nghề họ thực sự coi trọng, vì "
  "hứng thú cá nhân duy trì nỗ lực lâu dài.",
  "Luận điểm chính A: tự do theo đuổi nghề coi trọng vì hứng "
  "thú duy trì nỗ lực",
  ["free to pursue careers they genuinely value",
   "personal interest sustains long-term effort"],
  "Young people should be free to pursue [nội dung] they "
  "genuinely value, because personal interest sustains "
  "long-term [nội dung].")
T("de35", "integrated", "body1", ILL, "b1s1",
  "A valued ambition is worth testing, because personal "
  "interest can sustain the long-term effort expertise "
  "requires.",
  "Một tham vọng được coi trọng đáng để kiểm chứng, vì hứng "
  "thú cá nhân có thể duy trì nỗ lực lâu dài mà chuyên môn đòi hỏi.",
  "Tích hợp phía A: tham vọng đáng kiểm chứng vì hứng thú duy "
  "trì nỗ lực",
  ["valued ambition is worth testing",
   "sustain the long-term effort expertise requires"],
  'A valued ambition is worth testing, because personal interest can sustain the long-term effort expertise [nội dung].')

# de45: B no library every town, scale to demand == integrated.
R("de45", "view_b_stronger", "intro", None, "intro2",
  en="Although libraries offer valuable community services, I "
     "oppose a free library in every town as a general policy, "
     "because online information and shared facilities already "
     "meet many residents' needs.",
  vi="Dù thư viện cung cấp dịch vụ cộng đồng có giá trị, tôi "
     "phản đối thư viện miễn phí ở mọi thị trấn như chính sách "
     "chung, vì thông tin trực tuyến và cơ sở dùng chung đã đáp "
     "ứng nhu cầu của nhiều cư dân.",
  idea="Lập trường B: phản đối thư viện mọi thị trấn như chính "
       "sách chung",
  words=["oppose a free library in every town as a general policy",
         "online information and shared facilities"],
  structure="Although libraries offer valuable community "
            "[nội dung], I oppose a free library in every town "
            "as a general policy, because online information "
            "and shared [nội dung] already meet many "
            "residents' needs.")
R("de45", "view_b_stronger", "conclusion", None, "conclusion",
  en="On balance, governments should not fund a separate "
     "library in every town; digital access and nearby shared "
     "facilities are the better general provision.",
  vi="Nhìn chung, chính phủ không nên tài trợ thư viện riêng ở "
     "mọi thị trấn; tiếp cận số và cơ sở dùng chung gần đó là "
     "hình thức cung cấp chung tốt hơn.",
  idea="Khép lập luận B: không tài trợ thư viện riêng mọi thị "
       "trấn, số/dùng chung tốt hơn nói chung",
  words=["should not fund a separate library in every town",
         "better general provision"],
  structure="On balance, governments should not fund a "
            "separate [nội dung] in every town; digital access "
            "and nearby shared facilities are the better "
            "general [nội dung].")
R("de45", "integrated", "intro", None, "intro2",
  en="Provision should split by local need: towns with "
     "unmet demand for access, study space and community "
     "services merit a physical library, while well-served "
     "towns can rely more on digital and shared facilities.",
  vi="Cung cấp nên chia theo nhu cầu địa phương: thị trấn có "
     "nhu cầu chưa được đáp ứng về tiếp cận, chỗ học và dịch vụ "
     "cộng đồng xứng đáng có thư viện vật lý, còn thị trấn đã "
     "được phục vụ tốt có thể dựa nhiều hơn vào số và cơ sở dùng chung.",
  idea="Tích hợp: chia theo nhu cầu địa phương, nơi thiếu thì "
       "thư viện vật lý, nơi đủ thì số/dùng chung",
  words=["Provision should split by local need",
         "merit a physical library"],
  structure='Provision should split by local need: towns with unmet demand for access, study space and community services merit a physical [nội dung], while well-served towns can rely more on digital and shared facilities.')
R("de45", "integrated", "conclusion", None, "conclusion",
  en="Physical and digital provision each carry a substantial "
     "share, allocated town by town according to the access "
     "residents actually lack.",
  vi="Cung cấp vật lý và số mỗi bên gánh một phần đáng kể, "
     "phân bổ theo từng thị trấn dựa trên khả năng tiếp cận mà "
     "cư dân thực sự thiếu.",
  idea="Khép tích hợp: vật lý và số mỗi bên phần đáng kể, phân "
       "bổ theo thiếu hụt thực tế từng thị trấn",
  words=["each carry a substantial share",
         "allocated town by town"],
  structure="Physical and digital provision each carry a "
            "substantial [nội dung], allocated town by town "
            "according to the access residents actually "
            "[nội dung].")
T("de45", "view_b_stronger", "body2", ALT, "b2s1",
  "I believe a library in every town is generally wasteful "
  "where wider online access already reduces the need for "
  "separate buildings.",
  "Tôi cho rằng thư viện ở mọi thị trấn nói chung là lãng phí "
  "nơi tiếp cận trực tuyến rộng hơn đã giảm nhu cầu tòa nhà riêng.",
  "Luận điểm chính B: thư viện mọi thị trấn nói chung lãng phí "
  "khi trực tuyến đã giảm nhu cầu",
  ["library in every town is generally wasteful",
   "reduces the need for separate buildings"],
  "I believe a library in every [nội dung] is generally "
  "wasteful where wider online access already reduces the "
  "need for separate [nội dung].")
T("de45", "integrated", "body2", ALT, "b2s1",
  "Where residents already have reliable digital access, "
  "online provision can carry a substantial share and reduce "
  "the need for a separate building.",
  "Nơi cư dân đã có tiếp cận số đáng tin cậy, cung cấp trực "
  "tuyến có thể gánh một phần đáng kể và giảm nhu cầu tòa nhà riêng.",
  "Tích hợp phía B: trực tuyến gánh phần đáng kể nơi tiếp cận "
  "số đã đáng tin cậy",
  ["reliable digital access", "carry a substantial share"],
  'Where residents already have reliable digital [nội dung], online provision can carry a substantial share and reduce the need for a separate building.')

# de50: A ban-if-risk-persists and B allow-if-managed == integrated.
R("de50", "view_a_stronger", "intro", None, "intro2",
  en="Although adults should normally be free to choose risky "
     "sports, I favour banning dangerous or extreme sports as "
     "a class, because their severe accidents too often impose "
     "danger and costs on rescuers and others.",
  vi="Dù người lớn thường nên tự do chọn thể thao mạo hiểm, tôi "
     "ủng hộ cấm thể thao nguy hiểm hoặc cực hạn như một nhóm, "
     "vì tai nạn nghiêm trọng của chúng quá thường gây nguy "
     "hiểm và chi phí cho lực lượng cứu hộ và người khác.",
  idea="Lập trường A: cấm thể thao nguy hiểm/cực hạn như một nhóm",
  words=["banning dangerous or extreme sports as a class",
         "impose danger and costs on rescuers and others"],
  structure="Although adults should normally be free to choose "
            "risky [nội dung], I favour banning dangerous or "
            "extreme sports as a class, because their severe "
            "accidents too often impose danger and costs on "
            "rescuers and [nội dung].")
R("de50", "view_a_stronger", "conclusion", None, "conclusion",
  en="I favour prohibition as the general rule for dangerous "
     "or extreme sports; safeguards may reduce harm, but they "
     "do not remove the burden severe accidents place on "
     "others.",
  vi="Tôi ủng hộ cấm như quy tắc chung đối với thể thao nguy "
     "hiểm hoặc cực hạn; biện pháp an toàn có thể giảm hại, "
     "nhưng không loại bỏ gánh nặng tai nạn nghiêm trọng đặt "
     "lên người khác.",
  idea="Khép lập luận A: cấm là quy tắc chung, an toàn không "
       "loại bỏ gánh nặng lên người khác",
  words=["prohibition as the general rule",
         "do not remove the burden severe accidents place on others"],
  structure="I favour prohibition as the general [nội dung] "
            "for dangerous or extreme sports; safeguards may "
            "reduce harm, but they do not remove the burden "
            "severe accidents place on [nội dung].")
R("de50", "view_b_stronger", "intro", None, "intro2",
  en="Although some argue that dangerous or extreme sports "
     "should be banned, I believe adults should be free to "
     "choose them, because informed adults can judge risks "
     "that safety measures can reduce.",
  vi="Dù một số người cho rằng thể thao nguy hiểm hoặc cực hạn "
     "nên bị cấm, tôi cho rằng người lớn nên tự do chọn chúng, "
     "vì người lớn có thông tin có thể đánh giá rủi ro mà biện "
     "pháp an toàn có thể giảm.",
  idea="Lập trường B: người lớn tự do chọn, tự đánh giá rủi ro",
  words=["adults should be free to choose them",
         "informed adults can judge risks"],
  structure="Although some argue that dangerous or extreme "
            "[nội dung] should be banned, I believe adults "
            "should be free to choose them, because informed "
            "adults can judge risks that safety measures can "
            "[nội dung].")
R("de50", "view_b_stronger", "conclusion", None, "conclusion",
  en="I favour allowing informed adults to choose challenging "
     "sports as the general rule; targeted safety requirements, "
     "not prohibition, are the right response to risk.",
  vi="Tôi ủng hộ cho phép người lớn có thông tin chọn thể thao "
     "thử thách như quy tắc chung; yêu cầu an toàn có mục tiêu, "
     "không phải cấm, là đáp ứng đúng với rủi ro.",
  idea="Khép lập luận B: cho phép là quy tắc chung, yêu cầu an "
       "toàn thay vì cấm",
  words=["allowing informed adults to choose challenging sports",
         "targeted safety requirements, not prohibition"],
  structure="I favour allowing informed adults to choose "
            "challenging [nội dung] as the general rule; "
            "targeted safety requirements, not prohibition, "
            "are the right response to [nội dung].")
R("de50", "integrated", "intro", None, "intro2",
  en="The decision should split by residual risk: activities "
     "whose danger can be managed should remain a free choice, "
     "while those that still endanger others despite safeguards "
     "should be banned.",
  vi="Quyết định nên chia theo rủi ro còn lại: hoạt động mà "
     "nguy hiểm có thể quản lý nên vẫn là lựa chọn tự do, còn "
     "hoạt động vẫn gây nguy cho người khác dù có biện pháp an "
     "toàn nên bị cấm.",
  idea="Tích hợp: chia theo rủi ro còn lại, quản lý được thì tự "
       "do, vẫn nguy cho người khác thì cấm",
  words=["decision should split by residual risk",
         "still endanger others despite safeguards should be banned"],
  structure='The decision should split by residual [nội dung]: activities whose danger can be managed should remain a free choice, while those that still endanger others despite safeguards should be banned.')
R("de50", "integrated", "conclusion", None, "conclusion",
  en="Freedom and prohibition each govern a substantial set of "
     "cases, divided by whether safeguards can keep risk to "
     "others within defensible bounds.",
  vi="Tự do và cấm mỗi bên chi phối một tập hợp trường hợp "
     "đáng kể, phân chia theo việc biện pháp an toàn có giữ rủi "
     "ro cho người khác trong giới hạn bảo vệ được hay không.",
  idea="Khép tích hợp: tự do và cấm mỗi bên một tập hợp đáng "
       "kể, chia theo rủi ro cho người khác",
  words=["each govern a substantial set of cases",
         "keep risk to others within defensible bounds"],
  structure="Freedom and prohibition each govern a substantial "
            "set of [nội dung], divided by whether safeguards "
            "can keep risk to others within defensible "
            "[nội dung].")
T("de50", "view_a_stronger", "body2", EALT, "b2s1",
  "I favour banning dangerous or extreme sports because "
  "severe accidents impose costs and danger beyond the "
  "individual participant.",
  "Tôi ủng hộ cấm thể thao nguy hiểm hoặc cực hạn vì tai nạn "
  "nghiêm trọng gây chi phí và nguy hiểm vượt ngoài người tham gia.",
  "Luận điểm chính A: cấm vì tai nạn gây chi phí/nguy hiểm cho "
  "người khác",
  ["banning dangerous or extreme sports",
   "impose costs and danger beyond the individual participant"],
  "I favour banning dangerous or extreme [nội dung] because "
  "severe accidents impose costs and danger beyond the "
  "individual [nội dung].")
T("de50", "view_b_stronger", "body2", EALT, "b2s1",
  "Adults should be free to choose risky sports because "
  "informed people routinely accept risk in many areas of life.",
  "Người lớn nên tự do chọn thể thao mạo hiểm vì người có "
  "thông tin thường chấp nhận rủi ro trong nhiều lĩnh vực đời sống.",
  "Luận điểm chính B: tự do chọn vì người có thông tin chấp "
  "nhận rủi ro",
  ["free to choose risky sports",
   "informed people routinely accept risk"],
  "Adults should be free to choose risky [nội dung] because "
  "informed people routinely accept risk in many areas of "
  "[nội dung].")
T("de50", "integrated", "body1", EALT, "b1s1",
  "Activities that still impose serious danger on others "
  "despite safeguards form the substantial set that should be "
  "banned.",
  "Hoạt động vẫn gây nguy hiểm nghiêm trọng cho người khác dù "
  "có biện pháp an toàn tạo thành tập hợp đáng kể nên bị cấm.",
  "Tích hợp phía A: tập hợp đáng kể vẫn nguy cho người khác thì cấm",
  ["still impose serious danger on others despite safeguards",
   "substantial set that should be banned"],
  'Activities that still impose serious danger on others despite [nội dung] form the substantial set that should be banned.')
T("de50", "integrated", "body2", EALT, "b2s1",
  "Activities whose risks safeguards can manage form the "
  "substantial set that should remain a free adult choice.",
  "Hoạt động mà biện pháp an toàn quản lý được rủi ro tạo "
  "thành tập hợp đáng kể nên vẫn là lựa chọn tự do của người lớn.",
  "Tích hợp phía B: tập hợp đáng kể quản lý được thì tự do chọn",
  ["risks safeguards can manage",
   "remain a free adult choice"],
  "Activities whose risks safeguards can [nội dung] form the "
  "substantial set that should remain a free adult [nội dung].")

# de62: B pay part + public support == integrated shared costs.
R("de62", "view_b_stronger", "intro", None, "intro2",
  en="Although public funding should keep basic education "
     "free, I believe university students should pay for their "
     "own education, because much of the financial benefit of "
     "a degree goes to the graduate.",
  vi="Dù tài trợ công nên giữ giáo dục cơ bản miễn phí, tôi cho "
     "rằng sinh viên đại học nên trả cho việc học của mình, vì "
     "phần lớn lợi ích tài chính của bằng cấp thuộc về người tốt nghiệp.",
  idea="Lập trường B: sinh viên trả cho đại học vì lợi ích "
       "thuộc về người tốt nghiệp",
  words=["university students should pay for their own education",
         "financial benefit of a degree goes to the graduate"],
  structure="Although public funding should keep basic "
            "[nội dung] free, I believe university students "
            "should pay for their own education, because much "
            "of the financial benefit of a degree goes to the "
            "[nội dung].")
R("de62", "view_b_stronger", "conclusion", None, "conclusion",
  en="Students, not taxpayers generally, should carry the cost "
     "of university education, with loans rather than free "
     "tuition solving the problem of paying upfront.",
  vi="Sinh viên, không phải người nộp thuế nói chung, nên gánh "
     "chi phí đại học, với khoản vay thay vì học phí miễn phí "
     "giải quyết vấn đề trả trước.",
  idea="Khép lập luận B: sinh viên gánh chi phí, vay thay học "
       "phí miễn phí",
  words=["Students, not taxpayers generally, should carry the cost",
         "loans rather than free tuition"],
  structure="Students, not taxpayers generally, should carry "
            "the [nội dung] of university education, with loans "
            "rather than free tuition solving the problem of "
            "paying [nội dung].")
R("de62", "integrated", "intro", None, "intro2",
  en="University costs should be genuinely shared: public "
     "funding protects access and the wider benefits, while "
     "graduates contribute a substantial part through "
     "affordable, income-linked payments.",
  vi="Chi phí đại học nên được chia sẻ thực chất: tài trợ công "
     "bảo vệ khả năng tiếp cận và lợi ích rộng hơn, còn người "
     "tốt nghiệp đóng góp phần đáng kể qua khoản trả phải chăng "
     "gắn với thu nhập.",
  idea="Tích hợp: chia sẻ thực chất, công bảo vệ tiếp cận, "
       "người tốt nghiệp đóng phần đáng kể theo thu nhập",
  words=["genuinely shared", "contribute a substantial part through affordable, income-linked payments"],
  structure='University costs should be genuinely shared: public funding protects access and the wider benefits, while graduates contribute a substantial part through affordable, income-linked [nội dung].')
R("de62", "integrated", "conclusion", None, "conclusion",
  en="Neither full public funding nor full student payment "
     "fits: each side carries a substantial share, so cost "
     "does not block capable students and private benefit is "
     "still recognised.",
  vi="Cả tài trợ công toàn bộ lẫn sinh viên trả toàn bộ đều "
     "không phù hợp: mỗi bên gánh một phần đáng kể, để chi phí "
     "không cản sinh viên có năng lực và lợi ích cá nhân vẫn "
     "được ghi nhận.",
  idea="Khép tích hợp: mỗi bên phần đáng kể, không cản sinh "
       "viên giỏi, vẫn ghi nhận lợi ích cá nhân",
  words=["Neither full public funding nor full student payment fits",
         "each side carries a substantial share"],
  structure='Neither full public funding nor full student payment [nội dung]: each side carries a substantial share, so cost does not block capable students and private benefit is still recognised.')
T("de62", "view_b_stronger", "body2", EALT, "b2s1",
  "University students should pay for their education because "
  "higher education delivers substantial private financial "
  "benefits.",
  "Sinh viên đại học nên trả cho việc học vì giáo dục đại học "
  "mang lợi ích tài chính cá nhân đáng kể.",
  "Luận điểm chính B: sinh viên trả vì lợi ích tài chính cá nhân",
  ["students should pay for their education",
   "substantial private financial benefits"],
  "University students should pay for their [nội dung] because "
  "higher education delivers substantial private financial "
  "[nội dung].")
T("de62", "integrated", "body2", EALT, "b2s1",
  "Graduates should contribute a substantial share of "
  "university costs because higher education also delivers "
  "private financial benefits.",
  "Người tốt nghiệp nên đóng góp một phần đáng kể chi phí đại "
  "học vì giáo dục đại học cũng mang lợi ích tài chính cá nhân.",
  "Tích hợp phía B: người tốt nghiệp đóng phần đáng kể",
  ["contribute a substantial share of university costs",
   "private financial benefits"],
  "Graduates should contribute a substantial [nội dung] of "
  "university costs because higher education also delivers "
  "private financial [nội dung].")

# de66: B history essential context == integrated.
R("de66", "view_b_stronger", "intro", None, "intro2",
  en="Although historical examples cannot settle present-day "
     "decisions on their own, I believe studying history is "
     "essential, because present institutions and inequalities "
     "cannot be understood without knowing how they arose.",
  vi="Dù ví dụ lịch sử không tự nó quyết định được quyết định "
     "hiện tại, tôi cho rằng học lịch sử là thiết yếu, vì thể "
     "chế và bất bình đẳng hiện nay không thể hiểu nếu không "
     "biết chúng hình thành thế nào.",
  idea="Lập trường B: học lịch sử thiết yếu để hiểu hiện tại "
       "hình thành thế nào",
  words=["studying history is essential",
         "cannot be understood without knowing how they arose"],
  structure="Although historical examples cannot settle "
            "present-day [nội dung] on their own, I believe "
            "studying history is essential, because present "
            "institutions and inequalities cannot be "
            "understood without knowing how they [nội dung].")
R("de66", "view_b_stronger", "conclusion", None, "conclusion",
  en="Studying the past is indispensable for understanding the "
     "present: current evidence alone cannot explain why "
     "institutions and inequalities take their present form.",
  vi="Học quá khứ là không thể thiếu để hiểu hiện tại: bằng "
     "chứng hiện nay một mình không giải thích được vì sao thể "
     "chế và bất bình đẳng có hình thức hiện tại.",
  idea="Khép lập luận B: quá khứ không thể thiếu, bằng chứng "
       "hiện nay không đủ giải thích",
  words=["indispensable for understanding the present",
         "current evidence alone cannot explain"],
  structure="Studying the past is indispensable for "
            "understanding the [nội dung]: current evidence "
            "alone cannot explain why institutions and "
            "inequalities take their present [nội dung].")
R("de66", "integrated", "intro", None, "intro2",
  en="History and present evidence should share the work: the "
     "past explains how conditions arose and suggests "
     "comparisons, while current evidence decides what still "
     "holds today.",
  vi="Lịch sử và bằng chứng hiện tại nên chia sẻ công việc: "
     "quá khứ giải thích điều kiện hình thành thế nào và gợi ý "
     "so sánh, còn bằng chứng hiện nay quyết định điều gì vẫn "
     "đúng hôm nay.",
  idea="Tích hợp: lịch sử và bằng chứng hiện tại chia sẻ, quá "
       "khứ giải thích nguồn gốc, hiện nay quyết định còn đúng",
  words=["share the work", "current evidence decides what still holds today"],
  structure="History and present evidence should share the "
            "[nội dung]: the past explains how conditions "
            "arose and suggests comparisons, while current "
            "evidence decides what still holds [nội dung].")
R("de66", "integrated", "conclusion", None, "conclusion",
  en="Neither source is sufficient alone: historical context "
     "and present-day evidence each do a substantial, distinct "
     "part of understanding the present.",
  vi="Không nguồn nào đủ một mình: bối cảnh lịch sử và bằng "
     "chứng hiện tại mỗi bên làm một phần đáng kể, riêng biệt "
     "trong việc hiểu hiện tại.",
  idea="Khép tích hợp: không nguồn nào đủ một mình, mỗi bên một "
       "phần đáng kể riêng biệt",
  words=["Neither source is sufficient alone",
         "substantial, distinct part of understanding the present"],
  structure="Neither source is sufficient [nội dung]: "
            "historical context and present-day evidence each "
            "do a substantial, distinct part of understanding "
            "the [nội dung].")
T("de66", "view_b_stronger", "body2", EALT, "b2s1",
  "Studying history is essential because present institutions "
  "and conflicts are products of earlier decisions and "
  "relationships.",
  "Học lịch sử là thiết yếu vì thể chế và xung đột hiện nay là "
  "sản phẩm của quyết định và quan hệ trước đây.",
  "Luận điểm chính B: lịch sử thiết yếu vì hiện tại là sản "
  "phẩm của quá khứ",
  ["Studying history is essential",
   "products of earlier decisions and relationships"],
  "Studying history is [nội dung] because present institutions "
  "and conflicts are products of earlier decisions and "
  "[nội dung].")
T("de66", "integrated", "body2", EALT, "b2s1",
  "History does a substantial part of the work because present "
  "institutions and conflicts are products of earlier "
  "decisions.",
  "Lịch sử làm một phần đáng kể công việc vì thể chế và xung "
  "đột hiện nay là sản phẩm của quyết định trước đây.",
  "Tích hợp phía B: lịch sử làm phần đáng kể vì hiện tại là "
  "sản phẩm quyết định trước",
  ["substantial part of the work",
   "products of earlier decisions"],
  "History does a substantial part of the [nội dung] because "
  "present institutions and conflicts are products of earlier "
  "[nội dung].")

# de81: A hard work greater == integrated matters more sustained.
R("de81", "view_a_stronger", "intro", None, "intro2",
  en="Although money and appearance can influence who gets an "
     "opportunity, I believe hard work and determination are "
     "more important for success, because they improve "
     "capability and help people recover from setbacks.",
  vi="Dù tiền và ngoại hình có thể ảnh hưởng ai có cơ hội, tôi "
     "cho rằng chăm chỉ và quyết tâm quan trọng hơn cho thành "
     "công, vì chúng cải thiện năng lực và giúp con người phục "
     "hồi sau thất bại.",
  idea="Lập trường A: chăm chỉ/quyết tâm quan trọng hơn cho "
       "thành công",
  words=["hard work and determination are more important for success",
         "recover from setbacks"],
  structure="Although money and appearance can influence who "
            "gets an [nội dung], I believe hard work and "
            "determination are more important for success, "
            "because they improve capability and help people "
            "recover from [nội dung].")
R("de81", "view_a_stronger", "conclusion", None, "conclusion",
  en="Hard work and determination matter more overall: money "
     "and appearance may open a door, but sustained effort "
     "decides who succeeds once inside.",
  vi="Chăm chỉ và quyết tâm quan trọng hơn tổng thể: tiền và "
     "ngoại hình có thể mở cửa, nhưng nỗ lực bền bỉ quyết định "
     "ai thành công khi đã bước vào.",
  idea="Khép lập luận A: chăm chỉ quan trọng hơn tổng thể, nỗ "
       "lực quyết định sau cánh cửa",
  words=["matter more overall", "sustained effort decides who succeeds"],
  structure="Hard work and determination matter more "
            "[nội dung]: money and appearance may open a door, "
            "but sustained effort decides who succeeds once "
            "[nội dung].")
R("de81", "integrated", "intro", None, "intro2",
  en='Neither factor is more important in general: money and appearance often decide who gets the first opportunity, while hard work and determination decide who can use it.',
  vi='Không yếu tố nào quan trọng hơn nói chung: tiền và ngoại hình thường quyết định ai có cơ hội đầu tiên, còn chăm chỉ và quyết tâm quyết định ai dùng được cơ hội đó.',
  idea='Tích hợp: không yếu tố nào quan trọng hơn nói chung; tiền/ngoại hình quyết định cơ hội đầu, chăm chỉ quyết định dùng nó',
  words=['Neither factor is more important in general', 'decide who gets the first opportunity'],
  structure='Neither factor is more important in general: money and appearance often decide who gets the first [nội dung], while hard work and determination decide who can use it.')
R("de81", "integrated", "conclusion", None, "conclusion",
  en='Neither stage matters more in general: success reflects both the opportunity a person receives and the effort they then sustain, each in substantial measure.',
  vi='Không giai đoạn nào quan trọng hơn nói chung: thành công phản ánh cả cơ hội một người nhận được và nỗ lực họ duy trì sau đó, mỗi bên ở mức đáng kể.',
  idea='Khép tích hợp: không giai đoạn nào quan trọng hơn; cơ hội và nỗ lực đều đáng kể',
  words=['Neither stage matters more in general',
         'each in substantial measure'],
  structure='Neither stage matters more in general: success reflects both the [nội dung] a person receives and the effort they then sustain, each in substantial measure.')
T("de81", "view_a_stronger", "body2", EALT, "b2s1",
  "Hard work and determination are the more important drivers "
  "of success because they improve skills and increase the "
  "opportunities a person can take.",
  "Chăm chỉ và quyết tâm là động lực quan trọng hơn của thành "
  "công vì chúng cải thiện kỹ năng và tăng cơ hội một người "
  "có thể nắm lấy.",
  "Luận điểm chính A: chăm chỉ là động lực quan trọng hơn",
  ["more important drivers of success",
   "improve skills and increase the opportunities"],
  "Hard work and determination are the more important "
  "[nội dung] of success because they improve skills and "
  "increase the opportunities a person can [nội dung].")
T("de81", "integrated", "body1", EALT, "b1s1",
  "Once an opportunity exists, hard work and determination do "
  "a substantial part by improving skills and persistence.",
  "Khi cơ hội đã tồn tại, chăm chỉ và quyết tâm làm một phần "
  "đáng kể bằng cách cải thiện kỹ năng và sự bền bỉ.",
  "Tích hợp phía A: khi có cơ hội, chăm chỉ làm phần đáng kể",
  ["Once an opportunity exists", "do a substantial part"],
  "Once an opportunity [nội dung], hard work and determination "
  "do a substantial part by improving skills and [nội dung].")

# de84: A content greater == integrated content matters more.
R("de84", "view_a_stronger", "intro", None, "intro2",
  en="Although long viewing sessions can affect behaviour, I "
     "believe what children watch matters more than how long "
     "they watch, because programmes model specific actions "
     "and words children can copy.",
  vi="Dù xem lâu có thể ảnh hưởng hành vi, tôi cho rằng trẻ "
     "xem gì quan trọng hơn xem bao lâu, vì chương trình làm "
     "mẫu hành động và lời nói cụ thể trẻ có thể bắt chước.",
  idea="Lập trường A: xem gì quan trọng hơn xem bao lâu",
  words=["what children watch matters more than how long they watch",
         "model specific actions and words children can copy"],
  structure="Although long viewing sessions can affect "
            "[nội dung], I believe what children watch matters "
            "more than how long they watch, because programmes "
            "model specific actions and words children can "
            "[nội dung].")
R("de84", "view_a_stronger", "conclusion", None, "conclusion",
  en="Content is the more important influence overall, because "
     "it supplies the conduct children imitate; duration mainly "
     "changes how much of that content they absorb.",
  vi="Nội dung là ảnh hưởng quan trọng hơn tổng thể, vì nó cung "
     "cấp hành vi trẻ bắt chước; thời lượng chủ yếu thay đổi "
     "lượng nội dung đó trẻ hấp thụ.",
  idea="Khép lập luận A: nội dung quan trọng hơn tổng thể, thời "
       "lượng chỉ đổi lượng hấp thụ",
  words=["more important influence overall",
         "supplies the conduct children imitate"],
  structure="Content is the more important influence "
            "[nội dung], because it supplies the conduct "
            "children imitate; duration mainly changes how "
            "much of that content they [nội dung].")
R("de84", "integrated", "intro", None, "intro2",
  en='Neither content nor duration matters more in general: programmes determine which conduct a child learns, while viewing time determines exposure and what sleep or social practice is displaced.',
  vi='Cả nội dung lẫn thời lượng đều không quan trọng hơn nói chung: chương trình quyết định trẻ học hành vi nào, còn thời gian xem quyết định mức tiếp xúc và giấc ngủ hay luyện tập xã hội nào bị thay thế.',
  idea='Tích hợp: không bên nào quan trọng hơn; nội dung quyết định học gì, thời lượng quyết định tiếp xúc và thứ bị thay thế',
  words=['Neither content nor duration matters more in general',
         "viewing time determines exposure"],
  structure='Neither content nor duration matters more in general: programmes determine which conduct a child learns, while viewing time determines [nội dung] and what sleep or social practice is displaced.')
R("de84", "integrated", "conclusion", None, "conclusion",
  en='Neither factor matters more in general: content and duration each do a substantial, distinct part, one supplying examples to copy and the other setting exposure and displacement.',
  vi='Không yếu tố nào quan trọng hơn nói chung: nội dung và thời lượng mỗi bên làm một phần đáng kể, riêng biệt, một bên cung cấp ví dụ để bắt chước và bên kia định mức tiếp xúc và sự thay thế.',
  idea='Khép tích hợp: không yếu tố nào quan trọng hơn, mỗi bên một phần đáng kể riêng biệt',
  words=['Neither factor matters more in general',
         "substantial, distinct part"],
  structure='Neither factor matters more in general: content and duration each do a substantial, distinct part, one supplying examples to copy and the other setting [nội dung] and displacement.')
T("de84", "view_a_stronger", "body2", ALT, "b2s1",
  "What children watch is the more important influence "
  "because programmes model how to respond to other people.",
  "Trẻ xem gì là ảnh hưởng quan trọng hơn vì chương trình làm "
  "mẫu cách ứng xử với người khác.",
  "Luận điểm chính A: xem gì quan trọng hơn vì làm mẫu ứng xử",
  ["more important influence", "model how to respond to other people"],
  "What children watch is the more important [nội dung] "
  "because programmes model how to respond to other "
  "[nội dung].")
T("de84", "integrated", "body1", ALT, "b1s1",
  "Programme content does a substantial part of the influence "
  "by showing children examples of how to act towards others.",
  "Nội dung chương trình làm một phần đáng kể của ảnh hưởng "
  "bằng cách cho trẻ ví dụ cách hành xử với người khác.",
  "Tích hợp phía A: nội dung làm phần đáng kể qua ví dụ hành xử",
  ["substantial part of the influence",
   "examples of how to act towards others"],
  "Programme content does a substantial part of the "
  "[nội dung] by showing children examples of how to act "
  "towards [nội dung].")

# de86: A risks greater overall == integrated net risk.
R("de86", "view_a_stronger", "intro", None, "intro2",
  en="Although adaptation and energy efficiency can create new "
     "markets, I believe climate change is mainly negative for "
     "business, because disruption can reach even firms with "
     "undamaged premises through their suppliers.",
  vi="Dù thích ứng và hiệu quả năng lượng có thể tạo thị trường "
     "mới, tôi cho rằng biến đổi khí hậu chủ yếu tiêu cực cho "
     "doanh nghiệp, vì gián đoạn có thể chạm tới cả doanh "
     "nghiệp không hư hại cơ sở qua nhà cung cấp.",
  idea="Lập trường A: biến đổi khí hậu chủ yếu tiêu cực cho "
       "doanh nghiệp",
  words=["mainly negative for business",
         "disruption can reach even firms with undamaged premises"],
  structure="Although adaptation and energy efficiency can "
            "create new [nội dung], I believe climate change "
            "is mainly negative for business, because "
            "disruption can reach even firms with undamaged "
            "premises through their [nội dung].")
R("de86", "view_a_stronger", "conclusion", None, "conclusion",
  en="The risks to business are more substantial overall than "
     "the opportunities, because interruptions affect many "
     "firms that cannot profit from the change.",
  vi="Rủi ro cho doanh nghiệp đáng kể hơn tổng thể so với cơ "
     "hội, vì gián đoạn ảnh hưởng nhiều doanh nghiệp không thể "
     "kiếm lợi từ thay đổi.",
  idea="Khép lập luận A: rủi ro đáng kể hơn cơ hội tổng thể",
  words=["risks to business are more substantial overall",
         "many firms that cannot profit from the change"],
  structure="The risks to business are more substantial "
            "[nội dung] than the opportunities, because "
            "interruptions affect many firms that cannot "
            "profit from the [nội dung].")
R("de86", "integrated", "intro", None, "intro2",
  en="The effect splits by sector: climate change is a broad "
     "risk for exposed firms, while firms selling risk "
     "reduction or adaptation can gain substantial new demand.",
  vi="Ảnh hưởng chia theo ngành: biến đổi khí hậu là rủi ro "
     "rộng cho doanh nghiệp dễ tổn thương, còn doanh nghiệp bán "
     "giải pháp giảm rủi ro hay thích ứng có thể có nhu cầu mới "
     "đáng kể.",
  idea="Tích hợp: chia theo ngành, rủi ro rộng cho bên dễ tổn "
       "thương, nhu cầu mới cho bên bán thích ứng",
  words=["effect splits by sector", "gain substantial new demand"],
  structure="The effect splits by [nội dung]: climate change "
            "is a broad risk for exposed firms, while firms "
            "selling risk reduction or adaptation can gain "
            "substantial new [nội dung].")
R("de86", "integrated", "conclusion", None, "conclusion",
  en="Risk and opportunity are both substantial, but for "
     "different firms: broad economic risk coexists with "
     "strong demand for products that reduce that risk.",
  vi="Rủi ro và cơ hội đều đáng kể, nhưng với doanh nghiệp "
     "khác nhau: rủi ro kinh tế rộng tồn tại cùng nhu cầu mạnh "
     "về sản phẩm giảm rủi ro đó.",
  idea="Khép tích hợp: rủi ro và cơ hội đều đáng kể với doanh "
       "nghiệp khác nhau",
  words=["both substantial, but for different firms",
         "strong demand for products that reduce that risk"],
  structure="Risk and opportunity are both substantial, but "
            "for different [nội dung]: broad economic risk "
            "coexists with strong demand for products that "
            "reduce that [nội dung].")
T("de86", "view_a_stronger", "body2", EALT, "b2s1",
  "Climate change is mainly a business risk because extreme "
  "weather can disrupt assets, supply chains and labour "
  "productivity.",
  "Biến đổi khí hậu chủ yếu là rủi ro doanh nghiệp vì thời "
  "tiết cực đoan có thể gián đoạn tài sản, chuỗi cung ứng và "
  "năng suất lao động.",
  "Luận điểm chính A: chủ yếu là rủi ro doanh nghiệp",
  ["mainly a business risk",
   "disrupt assets, supply chains and labour productivity"],
  "Climate change is mainly a business [nội dung] because "
  "extreme weather can disrupt assets, supply chains and "
  "labour [nội dung].")
T("de86", "integrated", "body1", EALT, "b1s1",
  "For exposed firms, climate change creates substantial "
  "risks by disrupting assets, supply chains and labour "
  "productivity.",
  "Với doanh nghiệp dễ tổn thương, biến đổi khí hậu tạo rủi ro "
  "đáng kể bằng cách gián đoạn tài sản, chuỗi cung ứng và "
  "năng suất lao động.",
  "Tích hợp phía A: rủi ro đáng kể cho doanh nghiệp dễ tổn thương",
  ["For exposed firms", "creates substantial risks"],
  "For exposed [nội dung], climate change creates substantial "
  "risks by disrupting assets, supply chains and labour "
  "[nội dung].")

# de94: B education primary + engaging == integrated.
R("de94", "view_b_stronger", "intro", None, "intro2",
  en="Although visits should be engaging, I believe the "
     "primary purpose of museums is to educate, because they "
     "preserve and transmit cultural heritage across "
     "generations.",
  vi="Dù chuyến thăm nên hấp dẫn, tôi cho rằng mục đích chính "
     "của bảo tàng là giáo dục, vì chúng bảo tồn và truyền đạt "
     "di sản văn hóa qua các thế hệ.",
  idea="Lập trường B: mục đích chính của bảo tàng là giáo dục",
  words=["primary purpose of museums is to educate",
         "preserve and transmit cultural heritage across generations"],
  structure="Although visits should be engaging, I believe the "
            "primary purpose of museums is to [nội dung], "
            "because they preserve and transmit cultural "
            "heritage across [nội dung].")
R("de94", "view_b_stronger", "conclusion", None, "conclusion",
  en="Museums should remain primarily educational: "
     "entertainment is only a means of attracting visitors to "
     "the heritage and knowledge museums exist to transmit.",
  vi="Bảo tàng nên vẫn chủ yếu mang tính giáo dục: giải trí chỉ "
     "là phương tiện thu hút khách tới di sản và tri thức mà "
     "bảo tàng tồn tại để truyền đạt.",
  idea="Khép lập luận B: chủ yếu giáo dục, giải trí chỉ là "
       "phương tiện thu hút",
  words=["remain primarily educational",
         "entertainment is only a means of attracting visitors"],
  structure="Museums should remain primarily [nội dung]: "
            "entertainment is only a means of attracting "
            "visitors to the heritage and knowledge museums "
            "exist to [nội dung].")
R("de94", "integrated", "intro", None, "intro2",
  en="Education and enjoyment should share the purpose of a "
     "visit: museums teach through their collections, and "
     "engaging presentation is itself part of what makes "
     "visitors come, stay and return.",
  vi="Giáo dục và thưởng thức nên chia sẻ mục đích chuyến "
     "thăm: bảo tàng dạy qua bộ sưu tập, và trình bày hấp dẫn "
     "tự nó là một phần khiến khách đến, ở lại và quay lại.",
  idea="Tích hợp: giáo dục và thưởng thức chia sẻ mục đích, hấp "
       "dẫn tự nó là một phần giá trị",
  words=["share the purpose of a visit",
         "engaging presentation is itself part of what makes visitors come"],
  structure="Education and enjoyment should share the "
            "[nội dung] of a visit: museums teach through "
            "their collections, and engaging presentation is "
            "itself part of what makes visitors come, stay and "
            "[nội dung].")
R("de94", "integrated", "conclusion", None, "conclusion",
  en="Neither aim should swallow the other: a good museum "
     "gives learning and an enjoyable visit each a substantial "
     "share of its purpose.",
  vi="Không mục tiêu nào nên nuốt mục tiêu kia: bảo tàng tốt "
     "dành cho học tập và chuyến thăm thú vị mỗi bên một phần "
     "đáng kể trong mục đích của nó.",
  idea="Khép tích hợp: học tập và thú vị mỗi bên một phần đáng kể",
  words=["Neither aim should swallow the other",
         "each a substantial share of its purpose"],
  structure="Neither aim should swallow the [nội dung]: a good "
            "museum gives learning and an enjoyable visit each "
            "a substantial share of its [nội dung].")
T("de94", "view_b_stronger", "body2", ALT, "b2s1",
  "The primary purpose of museums should be educational, as "
  "they preserve and transmit cultural heritage across "
  "generations.",
  "Mục đích chính của bảo tàng nên là giáo dục, vì chúng bảo "
  "tồn và truyền đạt di sản văn hóa qua các thế hệ.",
  "Luận điểm chính B: mục đích chính là giáo dục",
  ["primary purpose of museums should be educational",
   "preserve and transmit cultural heritage"],
  "The primary purpose of museums should be [nội dung], as "
  "they preserve and transmit cultural heritage across "
  "[nội dung].")
T("de94", "integrated", "body2", ALT, "b2s1",
  "Education should carry a substantial share of a museum's "
  "purpose, as collections preserve and transmit cultural "
  "heritage.",
  "Giáo dục nên gánh một phần đáng kể mục đích của bảo tàng, "
  "vì bộ sưu tập bảo tồn và truyền đạt di sản văn hóa.",
  "Tích hợp phía B: giáo dục gánh phần đáng kể mục đích",
  ["carry a substantial share of a museum's purpose",
   "preserve and transmit cultural heritage"],
  "Education should carry a substantial [nội dung] of a "
  "museum's purpose, as collections preserve and transmit "
  "cultural [nội dung].")

# de125: B better life today == integrated not entirely bad.
R("de125", "view_b_stronger", "intro", None, "intro2",
  en="Although ageing can bring real difficulties, I believe "
     "older people today have a better life than in the past, "
     "because practical services and modern communication "
     "preserve independence and family contact.",
  vi="Dù lão hóa có thể mang khó khăn thực sự, tôi cho rằng "
     "người cao tuổi ngày nay có cuộc sống tốt hơn trước đây, "
     "vì dịch vụ thiết thực và giao tiếp hiện đại giữ độc lập "
     "và liên lạc gia đình.",
  idea="Lập trường B: người cao tuổi ngày nay sống tốt hơn trước đây",
  words=["older people today have a better life than in the past",
         "preserve independence and family contact"],
  structure="Although ageing can bring real [nội dung], I "
            "believe older people today have a better life "
            "than in the past, because practical services and "
            "modern communication preserve independence and "
            "family [nội dung].")
R("de125", "view_b_stronger", "conclusion", None, "conclusion",
  en="The comparison with earlier generations is decisive: "
     "support and connectivity make later life better today "
     "than it was in the past.",
  vi="So sánh với thế hệ trước là quyết định: hỗ trợ và kết nối "
     "khiến tuổi già ngày nay tốt hơn trước đây.",
  idea="Khép lập luận B: so sánh thế hệ trước quyết định, tuổi "
       "già nay tốt hơn",
  words=["comparison with earlier generations is decisive",
         "make later life better today than it was in the past"],
  structure="The comparison with earlier [nội dung] is "
            "decisive: support and connectivity make later "
            "life better today than it was in the [nội dung].")
R("de125", "integrated", "intro", None, "intro2",
  en="Later life splits by circumstance: ageing still brings "
     "real losses of mobility and independence, while modern "
     "support and communication soften those losses for many "
     "older people.",
  vi="Tuổi già chia theo hoàn cảnh: lão hóa vẫn mang mất mát "
     "thực sự về vận động và độc lập, còn hỗ trợ và giao tiếp "
     "hiện đại làm nhẹ những mất mát đó cho nhiều người cao tuổi.",
  idea="Tích hợp: chia theo hoàn cảnh, mất mát thật vẫn còn, hỗ "
       "trợ hiện đại làm nhẹ cho nhiều người",
  words=["Later life splits by circumstance",
         "soften those losses for many older people"],
  structure="Later life splits by [nội dung]: ageing still "
            "brings real losses of mobility and independence, "
            "while modern support and communication soften "
            "those losses for many older [nội dung].")
R("de125", "integrated", "conclusion", None, "conclusion",
  en="Neither picture is complete alone: real decline and "
     "better support each shape a substantial part of later "
     "life today.",
  vi="Không bức tranh nào đầy đủ một mình: suy giảm thực sự và "
     "hỗ trợ tốt hơn mỗi bên định hình một phần đáng kể của "
     "tuổi già ngày nay.",
  idea="Khép tích hợp: suy giảm thật và hỗ trợ tốt hơn mỗi bên "
       "một phần đáng kể",
  words=["Neither picture is complete alone",
         "each shape a substantial part of later life today"],
  structure="Neither picture is complete [nội dung]: real "
            "decline and better support each shape a "
            "substantial part of later life [nội dung].")
T("de125", "view_b_stronger", "body2", EALT, "b2s1",
  "Older people today have a better life than earlier "
  "generations because practical services support independence "
  "and modern communication keeps them connected.",
  "Người cao tuổi ngày nay có cuộc sống tốt hơn thế hệ trước "
  "vì dịch vụ thiết thực hỗ trợ độc lập và giao tiếp hiện đại "
  "giữ họ kết nối.",
  "Luận điểm chính B: sống tốt hơn thế hệ trước nhờ dịch vụ và "
  "giao tiếp",
  ["better life than earlier generations",
   "modern communication keeps them connected"],
  'Older people today have a better [nội dung] than earlier generations because practical services support independence and modern communication keeps them connected.')
T("de125", "integrated", "body2", EALT, "b2s1",
  "For many older people, practical help and communication "
  "options soften decline and preserve independence and "
  "family contact.",
  "Với nhiều người cao tuổi, trợ giúp thiết thực và lựa chọn "
  "giao tiếp làm nhẹ suy giảm và giữ độc lập cùng liên lạc "
  "gia đình.",
  "Tích hợp phía B: với nhiều người, trợ giúp/giao tiếp làm nhẹ "
  "suy giảm",
  ["soften decline", "preserve independence and family contact"],
  "For many older [nội dung], practical help and communication "
  "options soften decline and preserve independence and "
  "family [nội dung].")

# de132: B stop destructive growth + other routes == integrated.
R("de132", "view_b_stronger", "intro", None, "intro2",
  en="Although poor societies need productive investment, I "
     "believe environmentally destructive growth should be "
     "stopped, because it undermines the health, farming and "
     "livelihoods poverty policy is meant to protect.",
  vi="Dù xã hội nghèo cần đầu tư sản xuất, tôi cho rằng tăng "
     "trưởng phá hoại môi trường nên bị dừng, vì nó phá hoại "
     "sức khỏe, nông nghiệp và sinh kế mà chính sách nghèo đói "
     "cần bảo vệ.",
  idea="Lập trường B: dừng tăng trưởng phá hoại môi trường",
  words=["environmentally destructive growth should be stopped",
         "undermines the health, farming and livelihoods"],
  structure="Although poor societies need productive "
            "[nội dung], I believe environmentally destructive "
            "growth should be stopped, because it undermines "
            "the health, farming and livelihoods poverty "
            "policy is meant to [nội dung].")
R("de132", "view_b_stronger", "conclusion", None, "conclusion",
  en="Stopping destructive growth takes priority: "
     "redistribution, public services and protecting land and "
     "water can reduce poverty without destroying livelihoods.",
  vi="Dừng tăng trưởng phá hoại được ưu tiên: phân phối lại, "
     "dịch vụ công và bảo vệ đất, nước có thể giảm nghèo mà "
     "không phá hoại sinh kế.",
  idea="Khép lập luận B: dừng tăng trưởng phá hoại ưu tiên, "
       "giảm nghèo bằng phân phối/dịch vụ/bảo vệ đất nước",
  words=["Stopping destructive growth takes priority",
         "reduce poverty without destroying livelihoods"],
  structure="Stopping destructive growth takes [nội dung]: "
            "redistribution, public services and protecting "
            "land and water can reduce poverty without "
            "destroying [nội dung].")
R("de132", "integrated", "intro", None, "intro2",
  en="Growth and environmental protection should share the "
     "strategy: cleaner productive growth can fund services "
     "and jobs, while destructive projects and unmet needs "
     "are addressed directly.",
  vi="Tăng trưởng và bảo vệ môi trường nên chia sẻ chiến lược: "
     "tăng trưởng sản xuất sạch hơn có thể tài trợ dịch vụ và "
     "việc làm, còn dự án phá hoại và nhu cầu chưa đáp ứng được "
     "xử lý trực tiếp.",
  idea="Tích hợp: tăng trưởng sạch và bảo vệ môi trường chia sẻ "
       "chiến lược",
  words=["share the strategy", "cleaner productive growth can fund services and jobs"],
  structure="Growth and environmental protection should share "
            "the [nội dung]: cleaner productive growth can "
            "fund services and jobs, while destructive "
            "projects and unmet needs are addressed "
            "[nội dung].")
R("de132", "integrated", "conclusion", None, "conclusion",
  en="Neither growth alone nor stopping growth alone ends "
     "poverty: productive expansion and environmental limits "
     "each carry a substantial part of a workable strategy.",
  vi="Cả tăng trưởng một mình lẫn dừng tăng trưởng một mình đều "
     "không chấm dứt nghèo đói: mở rộng sản xuất và giới hạn "
     "môi trường mỗi bên gánh một phần đáng kể của chiến lược "
     "khả thi.",
  idea="Khép tích hợp: không bên nào một mình chấm dứt nghèo, "
       "mỗi bên một phần đáng kể",
  words=["Neither growth alone nor stopping growth alone ends poverty",
         "each carry a substantial part of a workable strategy"],
  structure="Neither growth alone nor stopping growth alone "
            "ends [nội dung]: productive expansion and "
            "environmental limits each carry a substantial "
            "part of a workable [nội dung].")
T("de132", "view_b_stronger", "body2", EALT, "b2s1",
  "Growth that damages the environment should be stopped "
  "because higher output bought with fossil fuels, extraction "
  "and land conversion destroys livelihoods.",
  "Tăng trưởng gây hại môi trường nên bị dừng vì sản lượng cao "
  "hơn mua bằng nhiên liệu hóa thạch, khai thác và chuyển đổi "
  "đất phá hoại sinh kế.",
  "Luận điểm chính B: dừng tăng trưởng hại môi trường vì phá "
  "hoại sinh kế",
  ["Growth that damages the environment should be stopped",
   "land conversion destroys livelihoods"],
  'Growth that damages the environment should be stopped because higher output bought with fossil fuels, extraction and land conversion destroys [nội dung].')
T("de132", "integrated", "body2", EALT, "b2s1",
  "Environmental limits should carry a substantial share, "
  "stopping projects whose fossil-fuel use, extraction and "
  "land conversion destroy livelihoods.",
  "Giới hạn môi trường nên gánh một phần đáng kể, dừng dự án "
  "mà dùng nhiên liệu hóa thạch, khai thác và chuyển đổi đất "
  "phá hoại sinh kế.",
  "Tích hợp phía B: giới hạn môi trường gánh phần đáng kể, "
  "dừng dự án phá hoại",
  ["carry a substantial share",
   "land conversion destroy livelihoods"],
  "Environmental limits should carry a substantial [nội dung], "
  "stopping projects whose fossil-fuel use, extraction and "
  "land conversion destroy [nội dung].")

# de146: A protected limited funding == integrated modest search.
R("de146", "view_a_stronger", "intro", None, "intro2",
  en="Although urgent needs on Earth deserve priority in "
     "general public spending, I believe searching for life "
     "beyond Earth deserves protected funding, because only "
     "such missions can produce the relevant scientific "
     "evidence.",
  vi="Dù nhu cầu cấp thiết trên Trái Đất xứng đáng ưu tiên "
     "trong chi tiêu công chung, tôi cho rằng tìm kiếm sự sống "
     "ngoài Trái Đất xứng đáng được tài trợ bảo vệ, vì chỉ sứ "
     "mệnh như vậy mới tạo bằng chứng khoa học liên quan.",
  idea="Lập trường A: tìm sự sống xứng đáng tài trợ bảo vệ",
  words=["deserves protected funding",
         "only such missions can produce the relevant scientific evidence"],
  structure='Although urgent needs on Earth deserve priority in general public spending, I believe searching for life beyond Earth deserves protected funding, because only such missions can produce the relevant scientific [nội dung].')
R("de146", "view_a_stronger", "conclusion", None, "conclusion",
  en="Governments should fund the search for life beyond Earth "
     "as a standing scientific commitment, reviewed for "
     "evidence produced rather than treated as a luxury to "
     "cut first.",
  vi="Chính phủ nên tài trợ tìm kiếm sự sống ngoài Trái Đất như "
     "cam kết khoa học thường trực, rà soát theo bằng chứng tạo "
     "ra thay vì coi là xa xỉ cắt đầu tiên.",
  idea="Khép lập luận A: tài trợ như cam kết khoa học thường "
       "trực, không cắt đầu tiên",
  words=["standing scientific commitment",
         "rather than treated as a luxury to cut first"],
  structure="Governments should fund the search for life "
            "beyond Earth as a standing scientific "
            "[nội dung], reviewed for evidence produced rather "
            "than treated as a luxury to cut [nội dung].")
R("de146", "integrated", "intro", None, "intro2",
  en="Spending should split by urgency: essential Earth-based "
     "services take the first claim, while a modest search for "
     "life beyond Earth continues only where it does not delay "
     "them.",
  vi="Chi tiêu nên chia theo mức cấp thiết: dịch vụ thiết yếu "
     "trên Trái Đất có quyền ưu tiên đầu tiên, còn tìm kiếm sự "
     "sống ngoài Trái Đất ở mức khiêm tốn chỉ tiếp tục nơi nó "
     "không làm chậm dịch vụ đó.",
  idea="Tích hợp: chia theo cấp thiết, Trái Đất ưu tiên đầu, "
       "tìm kiếm khiêm tốn không làm chậm",
  words=["Spending should split by urgency",
         "modest search for life beyond Earth"],
  structure="Spending should split by [nội dung]: essential "
            "Earth-based services take the first claim, while "
            "a modest search for life beyond Earth continues "
            "only where it does not delay [nội dung].")
R("de146", "integrated", "conclusion", None, "conclusion",
  en="Earth-based needs and the search each receive a share, "
     "but the shares are unequal by design: urgent protection "
     "first, limited exploration second.",
  vi="Nhu cầu trên Trái Đất và tìm kiếm mỗi bên nhận một phần, "
     "nhưng phần chia không bằng nhau theo thiết kế: bảo vệ cấp "
     "thiết trước, khám phá giới hạn sau.",
  idea="Khép tích hợp: mỗi bên một phần nhưng không bằng nhau, "
       "cấp thiết trước, khám phá giới hạn sau",
  words=["shares are unequal by design",
         "urgent protection first, limited exploration second"],
  structure="Earth-based needs and the search each receive a "
            "[nội dung], but the shares are unequal by design: "
            "urgent protection first, limited exploration "
            "[nội dung].")
T("de146", "view_a_stronger", "body2", EALT, "b2s1",
  "Searching for life beyond Earth deserves protected public "
  "funding because it addresses fundamental scientific "
  "questions no Earth-based project can answer.",
  "Tìm kiếm sự sống ngoài Trái Đất xứng đáng tài trợ công bảo "
  "vệ vì nó xử lý câu hỏi khoa học cơ bản mà dự án trên Trái "
  "Đất không trả lời được.",
  "Luận điểm chính A: xứng đáng tài trợ bảo vệ cho câu hỏi cơ bản",
  ["deserves protected public funding",
   "fundamental scientific questions no Earth-based project can answer"],
  'Searching for life beyond Earth deserves protected public funding because it addresses fundamental scientific questions no Earth-based project can [nội dung].')
T("de146", "integrated", "body1", EALT, "b1s1",
  "A modest search can carry a limited share of spending "
  "because it addresses fundamental scientific questions and "
  "advances useful technology.",
  "Một tìm kiếm khiêm tốn có thể gánh phần chi tiêu giới hạn "
  "vì nó xử lý câu hỏi khoa học cơ bản và thúc đẩy công nghệ "
  "hữu ích.",
  "Tích hợp phía A: tìm kiếm khiêm tốn gánh phần chi giới hạn",
  ["modest search can carry a limited share of spending",
   "advances useful technology"],
  "A modest search can carry a limited [nội dung] of spending "
  "because it addresses fundamental scientific questions and "
  "advances useful [nội dung].")

# de151: B alternatives for less serious == integrated split.
R("de151", "view_b_stronger", "intro", None, "intro2",
  en="Although prison protects society from serious offenders, "
     "I believe alternative punishments should be the normal "
     "response to less serious crimes, because supervised "
     "community sentences address causes while holding "
     "offenders accountable.",
  vi="Dù tù bảo vệ xã hội khỏi tội phạm nghiêm trọng, tôi cho "
     "rằng hình phạt thay thế nên là đáp ứng thông thường với "
     "tội ít nghiêm trọng, vì án cộng đồng có giám sát xử lý "
     "nguyên nhân đồng thời buộc người phạm tội chịu trách nhiệm.",
  idea="Lập trường B: hình phạt thay thế là đáp ứng thông "
       "thường với tội ít nghiêm trọng",
  words=["alternative punishments should be the normal response",
         "supervised community sentences address causes"],
  structure="Although prison protects society from serious "
            "[nội dung], I believe alternative punishments "
            "should be the normal response to less serious "
            "crimes, because supervised community sentences "
            "address causes while holding offenders "
            "[nội dung].")
R("de151", "view_b_stronger", "conclusion", None, "conclusion",
  en="For less serious offences, alternatives should replace "
     "prison as the default: custody adds disruption without "
     "addressing why the offence happened.",
  vi="Với tội ít nghiêm trọng, hình phạt thay thế nên thay tù "
     "như mặc định: giam giữ thêm gián đoạn mà không xử lý vì "
     "sao tội xảy ra.",
  idea="Khép lập luận B: thay thế thay tù như mặc định cho tội "
       "ít nghiêm trọng",
  words=["alternatives should replace prison as the default",
         "custody adds disruption without addressing why the offence happened"],
  structure='For less serious [nội dung], alternatives should replace prison as the default: custody adds disruption without addressing why the offence happened.')
R("de151", "integrated", "intro", None, "intro2",
  en="Sentencing should split by seriousness and risk: "
     "imprisonment for serious or dangerous crimes, and "
     "community service or rehabilitation for less serious "
     "offences where supervision is enough.",
  vi="Kết án nên chia theo mức nghiêm trọng và rủi ro: tù cho "
     "tội nghiêm trọng hoặc nguy hiểm, và lao động công ích hay "
     "phục hồi cho tội ít nghiêm trọng nơi giám sát là đủ.",
  idea="Tích hợp: chia theo nghiêm trọng/rủi ro, tù cho nguy "
       "hiểm, cộng đồng/phục hồi khi giám sát đủ",
  words=["Sentencing should split by seriousness and risk",
         "where supervision is enough"],
  structure="Sentencing should split by seriousness and "
            "[nội dung]: imprisonment for serious or dangerous "
            "crimes, and community service or rehabilitation "
            "for less serious offences where supervision is "
            "[nội dung].")
R("de151", "integrated", "conclusion", None, "conclusion",
  en="Prison and alternatives each govern a substantial set of "
     "cases, divided by the seriousness of the crime and the "
     "risk the offender poses.",
  vi="Tù và hình phạt thay thế mỗi bên chi phối một tập hợp "
     "trường hợp đáng kể, phân chia theo mức nghiêm trọng của "
     "tội và rủi ro người phạm tội gây ra.",
  idea="Khép tích hợp: tù và thay thế mỗi bên một tập hợp đáng "
       "kể, chia theo nghiêm trọng/rủi ro",
  words=["each govern a substantial set of cases",
         "divided by the seriousness of the crime"],
  structure="Prison and alternatives each govern a substantial "
            "set of [nội dung], divided by the seriousness of "
            "the crime and the risk the offender [nội dung].")
T("de151", "view_b_stronger", "body2", ALT, "b2s1",
  "Alternative punishments should be the default for less "
  "serious crimes because they address the root causes of "
  "criminal behaviour.",
  "Hình phạt thay thế nên là mặc định cho tội ít nghiêm trọng "
  "vì chúng xử lý nguyên nhân gốc rễ của hành vi phạm tội.",
  "Luận điểm chính B: thay thế là mặc định vì xử lý nguyên nhân gốc",
  ["default for less serious crimes",
   "address the root causes of criminal behaviour"],
  "Alternative punishments should be the [nội dung] for less "
  "serious crimes because they address the root causes of "
  "criminal [nội dung].")
T("de151", "integrated", "body2", ALT, "b2s1",
  "For less serious offences where supervision is enough, "
  "alternative punishments can address the root causes of "
  "offending.",
  "Với tội ít nghiêm trọng nơi giám sát là đủ, hình phạt thay "
  "thế có thể xử lý nguyên nhân gốc rễ của việc phạm tội.",
  "Tích hợp phía B: thay thế khi giám sát đủ, xử lý nguyên nhân gốc",
  ["where supervision is enough",
   "address the root causes of offending"],
  'For less serious offences where supervision is [nội dung], alternative punishments can address the root causes of offending.')

# ================================================================
# 3. B minors.
# ================================================================
# de144: integrated alt showed a cap working (contradicts its
# no-rigid-ceiling position); view_a close to integrated.
# Stronger A: allow, no government review/tax duty.  Integrated:
# binding independent review + progressive tax, no ceiling.
R("de144", "view_a_stronger", "intro", None, "intro2",
  en="Although governments may wish to limit extreme pay, I "
     "believe very high salaries should be allowed, because "
     "they attract scarce talent whose decisions create "
     "exceptional value.",
  vi="Dù chính phủ có thể muốn giới hạn lương cực cao, tôi cho "
     "rằng lương rất cao nên được phép, vì chúng thu hút nhân "
     "tài khan hiếm mà quyết định của họ tạo giá trị đặc biệt.",
  idea="Lập trường A: cho phép lương rất cao vì thu hút nhân "
       "tài khan hiếm",
  words=["very high salaries should be allowed",
         "attract scarce talent whose decisions create exceptional value"],
  structure="Although governments may wish to limit extreme "
            "[nội dung], I believe very high salaries should "
            "be allowed, because they attract scarce talent "
            "whose decisions create exceptional [nội dung].")
R("de144", "view_a_stronger", "conclusion", None, "conclusion",
  en="Exceptional salaries should be left to employers and "
     "shareholders to judge; a government cap, review or "
     "special tax would punish defensible rewards together "
     "with unjustified ones.",
  vi="Lương đặc biệt nên để người sử dụng lao động và cổ đông "
     "đánh giá; trần, rà soát hay thuế đặc biệt của chính phủ "
     "sẽ phạt cả khoản thưởng bảo vệ được lẫn khoản thiếu căn cứ.",
  idea="Khép lập luận A: để doanh nghiệp/cổ đông đánh giá, "
       "không trần/rà soát/thuế đặc biệt",
  words=["left to employers and shareholders to judge",
         "punish defensible rewards together with unjustified ones"],
  structure="Exceptional salaries should be left to employers "
            "and shareholders to [nội dung]; a government cap, "
            "review or special tax would punish defensible "
            "rewards together with unjustified [nội dung].")
R("de144", "integrated", "intro", None, "intro2",
  en="Exceptional salaries can reward scarce expertise, but "
     "governments should constrain unjustified extremes "
     "through binding independent review and progressive "
     "taxation rather than a rigid ceiling.",
  vi="Lương đặc biệt cao có thể ghi nhận chuyên môn khan hiếm, "
     "nhưng chính phủ nên ràng buộc mức cực đoan thiếu căn cứ "
     "bằng rà soát độc lập có tính ràng buộc và thuế lũy tiến "
     "thay vì trần cứng.",
  idea="Tích hợp: rà soát độc lập ràng buộc và thuế lũy tiến "
       "thay trần cứng",
  words=["constrain unjustified extremes",
         "binding independent review and progressive taxation"],
  structure='Exceptional salaries can reward scarce [nội dung], but governments should constrain unjustified extremes through binding independent review and progressive taxation rather than a rigid ceiling.')
R("de144", "integrated", "conclusion", None, "conclusion",
  en="High pay for exceptional contribution can stand, while "
     "binding review and progressive taxation give government "
     "a real, continuing check on extremes without a salary "
     "ceiling.",
  vi="Lương cao cho đóng góp đặc biệt có thể đứng vững, còn rà "
     "soát ràng buộc và thuế lũy tiến cho chính phủ kiểm soát "
     "thực chất, liên tục với mức cực đoan mà không cần trần lương.",
  idea="Khép tích hợp: lương đặc biệt đứng vững, rà soát/thuế "
       "kiểm soát liên tục không cần trần",
  words=["binding review and progressive taxation",
         "real, continuing check on extremes without a salary ceiling"],
  structure='High pay for exceptional contribution can [nội dung], while binding review and progressive taxation give government a real, continuing check on extremes without a salary ceiling.')
T("de144", "view_a_stronger", "body2", EALT, "b2s1",
  "Very high salaries should be allowed because they help "
  "organisations attract and retain people whose decisions "
  "create exceptional value.",
  "Lương rất cao nên được phép vì giúp tổ chức thu hút và giữ "
  "người có quyết định tạo giá trị đặc biệt.",
  "Luận điểm chính A: cho phép lương rất cao để thu hút/giữ nhân tài",
  ["Very high salaries should be allowed",
   "attract and retain people whose decisions create exceptional value"],
  'Very high salaries should be allowed because they help organisations attract and retain people whose decisions create exceptional [nội dung].')
T("de144", "integrated", "body2", EALT, "b2s1",
  "Unjustified extremes need a government check because very "
  "large income gaps can weaken perceptions of fairness and "
  "social cohesion.",
  "Mức cực đoan thiếu căn cứ cần kiểm soát của chính phủ vì "
  "chênh lệch thu nhập rất lớn có thể làm yếu cảm nhận công "
  "bằng và gắn kết xã hội.",
  "Tích hợp phía B: cực đoan thiếu căn cứ cần kiểm soát chính phủ",
  ["Unjustified extremes need a government check",
   "weaken perceptions of fairness and social cohesion"],
  "Unjustified extremes need a government [nội dung] because "
  "very large income gaps can weaken perceptions of fairness "
  "and social [nội dung].")
# Integrated alt route: review/tax mechanism, not a working cap.
R("de144", "integrated", "body2", "editorial_2026_alternative",
  "b2_six_a_branch",
  en="An independent review can examine total remuneration, "
     "including salary, bonuses and shares, and require a "
     "public justification for rewards far above performance.",
  vi="Một rà soát độc lập có thể xem xét tổng thù lao, gồm "
     "lương, thưởng và cổ phần, và yêu cầu giải trình công khai "
     "cho khoản thưởng cao xa trên hiệu suất.",
  idea="Cơ chế: rà soát độc lập tổng thù lao, yêu cầu giải "
       "trình công khai khi vượt xa hiệu suất",
  words=["independent review can examine total remuneration",
         "require a public justification for rewards far above performance"],
  structure="An independent review can examine total "
            "[nội dung], including salary, bonuses and shares, "
            "and require a public justification for rewards "
            "far above [nội dung].")
R("de144", "integrated", "body2", "editorial_2026_alternative",
  "b2_six_a_detail",
  en="Progressive taxation then reduces the net gain from an "
     "extreme package without fixing a single ceiling for "
     "every organisation.",
  vi="Thuế lũy tiến sau đó giảm lợi ích ròng từ gói đãi ngộ "
     "cực cao mà không ấn định một trần duy nhất cho mọi tổ chức.",
  idea="Cụ thể hóa: thuế lũy tiến giảm lợi ích ròng, không ấn "
       "định trần duy nhất",
  words=["Progressive taxation then reduces the net gain",
         "without fixing a single ceiling"],
  structure="Progressive taxation then reduces the net "
            "[nội dung] from an extreme package without fixing "
            "a single ceiling for every [nội dung].")
R("de144", "integrated", "body2", "editorial_2026_alternative",
  "b2partialfix_de144_integrated_body2_editorial_2026_alternative_ill1",
  en="For instance, a chief executive whose total package "
     "rose while long-term performance fell could face a "
     "published adverse review and a higher tax charge on the "
     "excess.",
  vi="Ví dụ, một giám đốc điều hành có tổng gói đãi ngộ tăng "
     "trong khi hiệu suất dài hạn giảm có thể đối mặt rà soát "
     "bất lợi được công bố và thuế cao hơn trên phần vượt.",
  idea="Minh họa: gói tăng khi hiệu suất giảm thì rà soát bất "
       "lợi công bố và thuế cao hơn phần vượt",
  words=["total package rose while long-term performance fell",
         "published adverse review and a higher tax charge"],
  structure="For instance, a chief executive whose total "
            "[nội dung] rose while long-term performance fell "
            "could face a published adverse review and a "
            "higher tax charge on the [nội dung].")
R("de144", "integrated", "body2", "editorial_2026_alternative",
  "b2_six_a_result",
  en="Extreme rewards therefore face a continuing public "
     "check, while genuinely exceptional contribution can "
     "still be rewarded above any fixed limit.",
  vi="Khoản thưởng cực cao vì vậy đối mặt kiểm soát công khai "
     "liên tục, còn đóng góp thực sự đặc biệt vẫn có thể được "
     "thưởng trên mọi giới hạn cố định.",
  idea="Hệ quả: thưởng cực cao bị kiểm soát liên tục, đóng góp "
       "đặc biệt vẫn thưởng trên giới hạn cố định",
  words=["continuing public check",
         "rewarded above any fixed limit"],
  structure="Extreme rewards therefore face a continuing "
            "public [nội dung], while genuinely exceptional "
            "contribution can still be rewarded above any "
            "fixed [nội dung].")
L("de144", "integrated", "body2", "editorial_2026_alternative",
  "Thay thế — rà soát độc lập tổng thù lao và thuế lũy tiến "
  "kiểm soát mức cực đoan thiếu căn cứ, không dùng trần cứng")

# de70: largely_disagree alt concession endorsed a formal
# entitlement.  Rewrite that copy only: employer-agreed leave.
R("de70", "largely_disagree", "body1", "editorial_2026_alternative",
  "b1_six_a_branch",
  en="Many fathers can still be at home after the birth "
     "through leave agreed in advance with their employer, "
     "timed around the team's capacity.",
  vi="Nhiều người cha vẫn có thể ở nhà sau khi con chào đời qua "
     "kỳ nghỉ thỏa thuận trước với người sử dụng lao động, sắp "
     "xếp theo khả năng của đội.",
  idea="Cơ chế: nghỉ thỏa thuận trước với doanh nghiệp theo khả "
       "năng của đội",
  words=["leave agreed in advance with their employer",
         "timed around the team's capacity"],
  structure="Many fathers can still be at home after the "
            "[nội dung] through leave agreed in advance with "
            "their employer, timed around the team's "
            "[nội dung].")
R("de70", "largely_disagree", "body1", "editorial_2026_alternative",
  "b1_six_a_detail",
  en="Agreeing dates early lets the father share night care "
     "and medical visits while the employer arranges cover "
     "without a universal rule.",
  vi="Thỏa thuận ngày sớm giúp người cha chia sẻ chăm sóc ban "
     "đêm và khám bệnh trong khi doanh nghiệp sắp xếp người "
     "thay mà không cần quy tắc chung cho mọi nơi.",
  idea="Cụ thể hóa: thỏa thuận sớm, cha chia sẻ chăm sóc, doanh "
       "nghiệp xếp thay không cần quy tắc chung",
  words=["Agreeing dates early", "without a universal rule"],
  structure="Agreeing dates [nội dung] lets the father share "
            "night care and medical visits while the employer "
            "arranges cover without a universal [nội dung].")
R("de70", "largely_disagree", "body1", "editorial_2026_alternative",
  "b1_six_a_result",
  en="Such arrangements meet many families' needs case by "
     "case, which is why a guaranteed entitlement for every "
     "father is not necessary.",
  vi="Thu xếp như vậy đáp ứng nhu cầu của nhiều gia đình theo "
     "từng trường hợp, đó là lý do quyền nghỉ bảo đảm cho mọi "
     "người cha là không cần thiết.",
  idea="Hệ quả: thu xếp từng trường hợp đáp ứng nhiều gia đình, "
       "không cần quyền bảo đảm cho mọi cha",
  words=["meet many families' needs case by case",
         "guaranteed entitlement for every father is not necessary"],
  structure="Such arrangements meet many families' needs case "
            "by [nội dung], which is why a guaranteed "
            "entitlement for every father is not [nội dung].")
L("de70", "largely_disagree", "body1", "editorial_2026_alternative",
  "Thay thế — nghỉ thỏa thuận trước với doanh nghiệp theo khả "
  "năng của đội đáp ứng nhiều gia đình theo từng trường hợp")

# de108: largely_disagree alt made deterrence merely conditional
# on detection.  Rewrite that copy: certainty + sentence deter.
R("de108", "largely_disagree", "body2", "alternative",
  "b2_six_a_branch",
  en="Deterrence works through both detection and sentence: a "
     "credible likelihood of being caught makes the prison "
     "term a real cost in the decision to offend.",
  vi="Răn đe hoạt động qua cả phát hiện và án phạt: khả năng bị "
     "bắt có cơ sở khiến án tù là chi phí thực trong quyết định "
     "phạm tội.",
  idea="Lý do bổ sung: răn đe qua cả phát hiện và án tù như chi "
       "phí thực",
  words=["Deterrence works through both detection and sentence",
         "makes the prison term a real cost"],
  structure="Deterrence works through both detection and "
            "[nội dung]: a credible likelihood of being caught "
            "makes the prison term a real cost in the "
            "decision to [nội dung].")
R("de108", "largely_disagree", "body2", "alternative",
  "b2_six_a_detail",
  en="Where policing identifies offenders reliably, a serious "
     "sentence therefore gives potential offenders a clear "
     "reason not to act.",
  vi="Nơi công tác cảnh sát nhận diện người phạm tội đáng tin "
     "cậy, án phạt nghiêm trọng vì vậy cho người có thể phạm "
     "tội lý do rõ ràng để không hành động.",
  idea="Cụ thể hóa: nhận diện đáng tin cậy cộng án nghiêm trọng "
       "cho lý do rõ để không phạm tội",
  words=["policing identifies offenders reliably",
         "clear reason not to act"],
  structure="Where policing identifies offenders [nội dung], a "
            "serious sentence therefore gives potential "
            "offenders a clear reason not to [nội dung].")
R("de108", "largely_disagree", "body2", "alternative",
  "b2_six_a_result",
  en="Imprisonment thus deters as part of a credible system, "
     "in addition to protecting society and delivering "
     "justice.",
  vi="Tù giam vì vậy răn đe như một phần của hệ thống đáng tin "
     "cậy, ngoài việc bảo vệ xã hội và mang lại công lý.",
  idea="Hệ quả: tù răn đe trong hệ thống đáng tin cậy, ngoài "
       "bảo vệ xã hội và công lý",
  words=["deters as part of a credible system",
         "protecting society and delivering justice"],
  structure="Imprisonment thus deters as part of a credible "
            "[nội dung], in addition to protecting society and "
            "delivering [nội dung].")
L("de108", "largely_disagree", "body2", "alternative",
  "Thay thế — phát hiện đáng tin cậy cùng án tù nghiêm trọng "
  "răn đe, ngoài bảo vệ xã hội và công lý")

# de74: largely_agree alt brief check diluted the annual full
# test.  Rewrite that copy: full annual test mechanism.
R("de74", "largely_agree", "body2", "editorial_2026_alternative",
  "b2_six_a_branch",
  en="A full driving test every year can check how a licence "
     "holder responds to a recently introduced road layout or "
     "rule under real conditions.",
  vi="Một bài sát hạch lái xe đầy đủ hằng năm có thể kiểm tra "
     "người có bằng xử lý bố trí đường hoặc quy tắc mới trong "
     "điều kiện thực tế như thế nào.",
  idea="Cơ chế: sát hạch đầy đủ hằng năm kiểm tra xử lý bố trí/"
       "quy tắc mới trong điều kiện thực",
  words=["full driving test every year",
         "under real conditions"],
  structure="A full driving test every [nội dung] can check "
            "how a licence holder responds to a recently "
            "introduced road layout or rule under real "
            "[nội dung].")
R("de74", "largely_agree", "body2", "editorial_2026_alternative",
  "b2_six_a_detail",
  en="The examiner assesses the whole drive, not a brief "
     "sample, so deteriorating eyesight, knowledge or "
     "practical skill is less likely to be missed.",
  vi="Giám khảo đánh giá toàn bộ chuyến lái, không phải mẫu "
     "ngắn, nên suy giảm thị lực, kiến thức hay kỹ năng thực "
     "hành ít bị bỏ sót hơn.",
  idea="Cụ thể hóa: đánh giá toàn bộ chuyến lái, ít bỏ sót suy "
       "giảm thị lực/kiến thức/kỹ năng",
  words=["assesses the whole drive, not a brief sample",
         "less likely to be missed"],
  structure='The examiner assesses the whole [nội dung], not a brief sample, so deteriorating eyesight, knowledge or practical skill is less likely to be missed.')
R("de74", "largely_agree", "body2", "editorial_2026_alternative",
  "b2_six_a_result",
  en="Requiring every driver to pass that full test annually "
     "is precisely what makes the measure the best safeguard "
     "against unnoticed deterioration.",
  vi="Yêu cầu mọi tài xế đạt bài sát hạch đầy đủ đó hằng năm "
     "chính là điều khiến biện pháp này là bảo vệ tốt nhất "
     "trước suy giảm không được nhận ra.",
  idea="Hệ quả: mọi tài xế đạt sát hạch đầy đủ hằng năm là bảo "
       "vệ tốt nhất trước suy giảm ẩn",
  words=["pass that full test annually",
         "best safeguard against unnoticed deterioration"],
  structure="Requiring every driver to pass that full test "
            "[nội dung] is precisely what makes the measure "
            "the best safeguard against unnoticed "
            "[nội dung].")
L("de74", "largely_agree", "body2", "editorial_2026_alternative",
  "Thay thế — sát hạch lái xe đầy đủ hằng năm đánh giá toàn bộ "
  "chuyến lái, không phải kiểm tra ngắn")

# de24 near-collapse: view_a commits to hosting generally;
# integrated only when verifiable gains justify cost.
R("de24", "view_a_stronger", "intro", None, "intro2",
  en="Although hosting major sporting events is expensive, I "
     "believe hosting is generally good for a country, because "
     "useful infrastructure and additional tourism usually "
     "follow.",
  vi="Dù đăng cai sự kiện thể thao lớn tốn kém, tôi cho rằng "
     "đăng cai nói chung tốt cho một quốc gia, vì cơ sở hạ tầng "
     "hữu ích và du lịch tăng thêm thường theo sau.",
  idea="Lập trường A: đăng cai nói chung tốt cho quốc gia",
  words=["hosting is generally good for a country",
         "useful infrastructure and additional tourism usually follow"],
  structure="Although hosting major sporting events is "
            "[nội dung], I believe hosting is generally good "
            "for a country, because useful infrastructure and "
            "additional tourism usually [nội dung].")
R("de24", "view_a_stronger", "conclusion", None, "conclusion",
  en="On balance, countries should host major sporting "
     "events: the infrastructure and tourism gains make "
     "hosting worthwhile as a general policy.",
  vi="Nhìn chung, các quốc gia nên đăng cai sự kiện thể thao "
     "lớn: lợi ích cơ sở hạ tầng và du lịch khiến đăng cai đáng "
     "giá như chính sách chung.",
  idea="Khép lập luận A: nên đăng cai như chính sách chung",
  words=["countries should host major sporting events",
         "worthwhile as a general policy"],
  structure="On balance, countries should host major sporting "
            "[nội dung]: the infrastructure and tourism gains "
            "make hosting worthwhile as a general [nội dung].")
T("de24", "view_a_stronger", "body2", ALT, "b2s1",
  "I believe hosting a major sporting event generally "
  "benefits the host through useful infrastructure and "
  "additional tourism.",
  "Tôi cho rằng đăng cai sự kiện thể thao lớn nói chung có lợi "
  "cho nước chủ nhà qua cơ sở hạ tầng hữu ích và du lịch tăng thêm.",
  "Luận điểm chính A: đăng cai nói chung có lợi qua hạ tầng/du lịch",
  ["generally benefits the host",
   "useful infrastructure and additional tourism"],
  "I believe hosting a major sporting event generally "
  "benefits the [nội dung] through useful infrastructure and "
  "additional [nội dung].")
T("de24", "integrated", "body1", ALT, "b1s1",
  "Hosting can benefit a country where a realistic budget "
  "delivers infrastructure residents use or tourism beyond "
  "the event itself.",
  "Đăng cai có thể có lợi cho một quốc gia nơi ngân sách thực "
  "tế mang lại cơ sở hạ tầng cư dân dùng hoặc du lịch vượt "
  "ngoài chính sự kiện.",
  "Tích hợp phía A: có lợi khi ngân sách thực tế mang hạ tầng/"
  "du lịch vượt sự kiện",
  ["where a realistic budget delivers infrastructure residents use",
   "tourism beyond the event itself"],
  "Hosting can benefit a country where a realistic [nội dung] "
  "delivers infrastructure residents use or tourism beyond "
  "the event [nội dung].")

# de131 degree thin: largely_agree = greater share of additional
# money, treatment baseline protected; completely_agree =
# prevention first claim incl. reallocation.  Sharpen both.
R("de131", "largely_agree", "intro", None, "intro2",
  en="Although treating existing illness remains essential, I "
     "largely agree that most additional public money should "
     "promote healthy lifestyles, because prevention can "
     "reduce avoidable disease and future demand for care.",
  vi="Dù điều trị bệnh hiện có vẫn thiết yếu, tôi phần lớn đồng "
     "ý rằng phần lớn tiền công tăng thêm nên thúc đẩy lối "
     "sống lành mạnh, vì phòng ngừa có thể giảm bệnh tránh được "
     "và nhu cầu chăm sóc tương lai.",
  idea="Lập trường phần lớn đồng ý: phần lớn tiền tăng thêm cho "
       "phòng ngừa, điều trị vẫn thiết yếu",
  words=["most additional public money should promote healthy lifestyles",
         "reduce avoidable disease and future demand for care"],
  structure="Although treating existing illness remains "
            "[nội dung], I largely agree that most additional "
            "public money should promote healthy lifestyles, "
            "because prevention can reduce avoidable disease "
            "and future demand for [nội dung].")
R("de131", "largely_agree", "conclusion", None, "conclusion",
  en="I largely favour directing additional investment to "
     "healthy-lifestyle promotion while protecting the "
     "existing treatment baseline for people already ill.",
  vi="Tôi phần lớn ủng hộ hướng đầu tư tăng thêm vào thúc đẩy "
     "lối sống lành mạnh đồng thời bảo vệ mức điều trị hiện có "
     "cho người đã mắc bệnh.",
  idea="Khép phần lớn đồng ý: đầu tư tăng thêm cho phòng ngừa, "
       "bảo vệ mức điều trị hiện có",
  words=["directing additional investment to healthy-lifestyle promotion",
         "protecting the existing treatment baseline"],
  structure="I largely favour directing additional "
            "[nội dung] to healthy-lifestyle promotion while "
            "protecting the existing treatment baseline for "
            "people already [nội dung].")
R("de131", "completely_agree", "intro", None, "intro2",
  en="I completely agree that promoting healthy lifestyles "
     "should take priority over treatment in public spending, "
     "including reallocating money where prevention prevents "
     "more illness than the treatment it replaces.",
  vi="Tôi hoàn toàn đồng ý rằng thúc đẩy lối sống lành mạnh nên "
     "ưu tiên hơn điều trị trong chi tiêu công, kể cả phân bổ "
     "lại tiền nơi phòng ngừa ngăn nhiều bệnh hơn điều trị mà "
     "nó thay thế.",
  idea="Lập trường hoàn toàn đồng ý: phòng ngừa ưu tiên hơn "
       "điều trị, kể cả phân bổ lại",
  words=["take priority over treatment in public spending",
         "including reallocating money"],
  structure='I completely agree that promoting healthy lifestyles should take priority over treatment in public spending, including reallocating money where prevention prevents more illness than the treatment it [nội dung].')
R("de131", "completely_agree", "conclusion", None, "conclusion",
  en='I completely agree that prevention should have the first claim on public money: effective programmes deserve priority even when that means shifting funds away from treatment of avoidable illness.',
  vi='Tôi hoàn toàn đồng ý rằng phòng ngừa nên có quyền ưu tiên đầu tiên với tiền công: chương trình hiệu quả xứng đáng ưu tiên ngay cả khi điều đó nghĩa là chuyển tiền khỏi điều trị bệnh tránh được.',
  idea="Khép hoàn toàn đồng ý: phòng ngừa ưu tiên đầu tiên, kể "
       "cả chuyển tiền khỏi điều trị bệnh tránh được",
  words=['completely agree that prevention should have the first claim',
         "shifting funds away from treatment of avoidable illness"],
  structure='I completely agree that prevention should have the first [nội dung] on public money: effective programmes deserve priority even when that means shifting funds away from treatment of avoidable [nội dung].')

# ================================================================
# 4. E blocking cues + E minors 2026 (all copies) + corpus
#    cue object-drop scan hand-reviewed true positives.
#    False positives left: noun uses (support/use/help),
#    intransitive improve/develop, complete objects before
#    even/before/rather, optional adjuncts.
# ================================================================
# E #20 de19 ditransitive + weak cues.
CALL("de19", "gave the local product",
     "gave the local product its distinctive character")
CALL("de19", "distinctive character",
     "apprentices lose a place to learn")
CALL("de19", "consumer culture", "dominate local markets")
CALL("de19", "International competition",
     "International competition can also reduce demand")
CALL("de19", "reduce demand for goods",
     "goods made by local craftspeople")
CALL("de19", "actively protecting local languages, traditions "
     "and cultural institutions",
     "actively protecting local languages, traditions and "
     "cultural institutions from avoidable erosion")
CALL("de19", "protect local languages, traditions and "
     "cultural institutions",
     "protect local languages, traditions and cultural "
     "institutions from avoidable loss")
# E #24 de84 spend-time V-ing + mid-list + weak.
CALL("de84", "spends most afternoons",
     "spends most afternoons watching television")
CALL("de84", "practise sharing",
     "practise sharing and resolving disagreements")
CALL("de84", "everyday behaviour",
     "matters more for everyday behaviour")
# E #17 de117.
CALL("de117", "passing any minimum age",
     "passing any minimum age for a licence")
CALL("de117", "cause accidents",
     "cause accidents across all age groups")
CALL("de117", "Regular enforcement",
     "Regular enforcement on roads with frequent violations")
CALL("de117", "expect a consequence",
     "more likely to expect a consequence")
# E #18 de133.
CALL("de133", "experience to a different project",
     "bring that experience to a different project")
CALL("de133", "a series", "When a series ends")
CALL("de133", "help preserve local language",
     "help preserve local language, stories and perspectives")
CALL("de133", "commercially powerful foreign cultures",
     "occupy most screen time")
# E #19 de140.
CALL("de140", "choose a direction",
     "choose a direction that better reflects strengths")
CALL("de140", "reflects strengths",
     "strengths they could not have identified earlier")
CALL("de140", "an optional workshop",
     "discover a talent for explaining technical ideas")
# E #21 de95.
CALL("de95", "informs consumers about products",
     "informs consumers about products, prices and new entrants")
CALL("de95", "basic coverage available to readers",
     "keep basic coverage available to readers who cannot "
     "afford another subscription")
CALL("de95", "another subscription", "With that income")
CALL("de95", "afford another subscription", "With that income")
CALL("de95", "local news website",
     "sell clearly marked advertisements")
CALL("de95", "marked advertisements",
     "pay part of the cost of reporting and editing")
CALL("de95", "cost of reporting", "A local news website")
CALL("de95", "fewer stories", "fewer stories about the community")
for st, sec, slot in [("largely_agree", "body1", "b1_six_a_detail"),
                      ("largely_disagree", "body2", "b2_six_a_detail")]:
    R("de95", st, sec, "editorial_2026_alternative", slot,
      vi="Với thu nhập đó, trang tin có thể giữ nội dung cơ bản "
         "cho độc giả không đủ khả năng trả thêm thuê bao.",
      idea="Cụ thể hóa: thu nhập quảng cáo giữ nội dung cơ bản "
           "cho độc giả không trả thêm thuê bao được")
# E #22 de20.
CALL("de20", "visible to consumers",
     "makes where it was produced visible to consumers")
CALL("de20", "to consumers",
     "makes where it was produced visible to consumers")
CALL("de20", "restricting imports",
     "rather than simply restricting imports")
CALL("de20", "moment of purchase",
     "identify local food at the moment of purchase")
CALL("de20", "identify local food", "Clear origin labels")
CALL("de20", "similar products", "comparing two similar products")
# E #23 de107.
CALL("de107", "reduces spontaneous conversation",
     "reduces spontaneous conversation, shared physical "
     "activity and subtle cues")
CALL("de107", "physically present together",
     "people are physically present together")
CALL("de107", "exchanges of this kind",
     "Repeated exchanges of this kind")
CALL("de107", "small misunderstanding",
     "small misunderstanding may last for hours")
CALL("de107", "reply immediately",
     "neither person can reply immediately")
# Corpus cue scan: ditransitive / spend+V-ing / transitive-end /
# verb+prep complement / adj-before-head / non-verbatim case.
CALL("de36", "Young adults who spend",
     "Young adults who spend long periods outside work")
CALL("de16", "kind of adjustment gives",
     "kind of adjustment gives children a reason")
CALL("de115", "likely total makes",
     "likely total makes it easier to choose")
CALL("de46", "remaining employed protects",
     "remaining employed protects their income")
CALL("de54", "shares the harvest includes",
     "shares the harvest includes nearby households")
CALL("de8", "make little use", "make little use of those abilities")
CALL("de8", "spend time", "spend time improving how a lesson is taught")
CALL("de8", "spend months", "spend months finding a similar position")
CALL("de9", "spend uninterrupted time",
     "spend uninterrupted time with family")
CALL("de26", "restrict opportunities to spend time",
     "restrict opportunities to spend time with other people")
CALL("de132", "plan how much they can spend",
     "plan how much they can spend on food")
CALL("de105", "spend large amounts",
     "spend large amounts on their complexion")
CALL("de30", "families establish important early",
     "families establish important early values")
for st in ("largely_agree", "largely_disagree"):
    C("de7", st, "body2", "primary", "b2s1",
      "on the same measures of what people buy",
      "On the same measures of what people buy")
for rt in ("primary", "editorial_2026_alternative"):
    C("de69", "largely_disagree", "body2", rt, "b2s1",
      "very large salary gaps", "Very large salary gaps")
CALL("de153", "adjust the meeting time",
     "adjust the meeting time to suit the end of the session")
CALL("de11", "adjusts the explanation",
     "adjusts the explanation to that child's mistake")
CALL("de10", "apply the idea", "apply the idea to a different problem")
CALL("de109", "contributed nothing", "contributed nothing to the study")
CALL("de24", "introduce a host city",
     "introduce a host city to people who had not previously "
     "considered visiting it")
CALL("de25", "use beans", "use beans as its main ingredient")
CALL("de99", "use other buyers", "use other buyers as examples")

# Guided handwriting weak/fragment/duplicate cues (E guided).
HC("positive", "intro2", "saves time",
   "saves time in study, administration and teamwork")
HC("positive", "conclusion", "saves time",
   "saves time across study, administration and teamwork")
HC("positive", "b1s1", "digital devices",
   "digital devices are faster for communication")
HC("positive", "b1s1", "routine paperwork",
   "study and routine paperwork")
HC("positive", "b1s2", "Messages, forms and documents",
   "can now be typed, edited")
HC("positive", "b1_six_p_branch", "paper permission slips",
   "replaces paper permission slips with an online portal")
HC("positive", "b1_six_p_branch", "routine use of handwriting",
   "routine use of handwriting can disappear")
HC("positive", "b1_six_p_detail", "stacks of paper",
   "sorting through stacks of paper")
HC("positive", "b2s2", "corrected, searched and sent",
   "corrected, searched and sent to many people at once")
HC("positive", "b2s2", "written out repeatedly",
   "does not have to be written out repeatedly")
HC("positive", "b2s3", "shared document",
   "updates one shared document")
HC("positive", "b2s4", "personal touch", "add a personal touch")
HC("positive", "b2s4", "everyday study or administration",
   "matters mainly in personal messages")
HW("positive", "b1_six_p_result",
   structure="Once the [nội dung] stores its records in the "
             "portal, it can send the next round of forms "
             "through the same [nội dung] with little "
             "additional work.")
HC("negative", "intro2", "forming letters",
   "forming letters and organising ideas")
HC("negative", "b1s1", "digital devices",
   "digital devices are faster for communication")
HC("negative", "b1s1", "routine paperwork",
   "study and routine paperwork")
HC("negative", "b1s2", "Messages, forms and documents",
   "can now be typed, edited")
HC("negative", "b1_six_a_branch", "Shared digital documents",
   "Shared digital documents make typing especially practical")
HC("negative", "b1_six_a_result", "before the final document is ready",
   "begin typing well before the final document is ready")
HC("negative", "b1_six_a_implication", "collaborative writing",
   "fewer stages of collaborative writing")
HC("negative", "b1_six_a_implication", "take place on paper",
   "As this way of working becomes routine")
HC("negative", "b2s1", "decline is mainly negative",
   "handwriting still supports fine motor skills")
HC("negative", "b2s1", "fine motor skills",
   "some forms of learning")
HC("negative", "b2s2", "controlled movements",
   "controlled movements needed to form letters")
HC("negative", "b2_six_a_branch", "movement of the pen",
   "control over the movement of the pen")
HC("negative", "b2_six_a_implication", "educational cost",
   "educational cost is therefore clearest in the early years")
HC("negative", "conclusion", "decline is mainly negative",
   "removes useful opportunities to practise writing")
HW("negative", "b1_six_a_result",
   structure="Because each [nội dung] works from the current "
             "[nội dung], the [nội dung] has a [nội dung] to "
             "begin typing well before the final document is "
             "ready.")
# 5. Structure particle/list-boundary slots (hand-reviewed
#    scan: slot over back/away particle, or one slot
#    swallowing a list comma).  Exact old->new per path;
#    particle restored / list boundary split.
def S(path, old, new):
    rec = H[path[1]][path[2]] if path[0] == "HW" else D[path[0]]
    if path[0] != "HW":
        for k in path[1:]:
            rec = rec[k]
    if rec.get("structure") == old:
        _set("/".join(path), rec, "structure", new)
    elif rec.get("structure") != new:
        missing.append('structure ' + '/'.join(path))
    touched.append(("/".join(path), rec))

S(('de9', 'stances', 'largely_agree', 'body1', 'editorial_2026_alternative', 'b1_six_a_result'),
  'The [nội dung] takes time [nội dung] from [nội dung] or relationships even though conditions inside the [nội dung] have improved.',
  'The [nội dung] takes time away from [nội dung] or relationships even though conditions inside the [nội dung] have improved.')
S(('de9', 'stances', 'largely_disagree', 'body2', 'editorial_2026_alternative', 'b2_six_a_result'),
  'The [nội dung] takes time [nội dung] from [nội dung] or relationships even though conditions inside the [nội dung] have improved.',
  'The [nội dung] takes time away from [nội dung] or relationships even though conditions inside the [nội dung] have improved.')
S(('de30', 'stances', 'largely_disagree', 'body2', 'primary', 'b2s2'),
  'Parents determine many of the environments children enter, including [nội dung], routines and [nội dung] to media, and provide emotional [nội dung] over many years.',
  'Parents determine many of the environments children enter, including [nội dung], [nội dung], routines and [nội dung] to media, and provide emotional [nội dung] over many years.')
S(('de30', 'stances', 'largely_disagree', 'body2', 'editorial_2026_alternative', 'b2s2'),
  'Parents determine many of the environments children enter, including [nội dung], routines and [nội dung] to media, and provide emotional [nội dung] over many years.',
  'Parents determine many of the environments children enter, including [nội dung], [nội dung], routines and [nội dung] to media, and provide emotional [nội dung] over many years.')
S(('de30', 'stances', 'largely_agree', 'body1', 'primary', 'b1s2'),
  'Parents determine many of the environments children enter, including [nội dung], routines and [nội dung] to media, and provide emotional [nội dung] over many years.',
  'Parents determine many of the environments children enter, including [nội dung], [nội dung], routines and [nội dung] to media, and provide emotional [nội dung] over many years.')
S(('de30', 'stances', 'largely_agree', 'body1', 'editorial_2026_alternative', 'b1s2'),
  'Parents determine many of the environments children enter, including [nội dung], routines and [nội dung] to media, and provide emotional [nội dung] over many years.',
  'Parents determine many of the environments children enter, including [nội dung], [nội dung], routines and [nội dung] to media, and provide emotional [nội dung] over many years.')
S(('de31', 'stances', 'integrated', 'body1', 'editorial_2026_alternative', 'b1partialfix_de31_integrated_body1_editorial_2026_alternative_ill1'),
  'For example, a [nội dung] trained to operate [nội dung] drones might be turned [nội dung] from a signals post before any test of the [nội dung] judgement and technical [nội dung] the [nội dung] actually requires.',
  'For example, a [nội dung] trained to operate [nội dung] drones might be turned away from a signals post before any test of the [nội dung] judgement and technical [nội dung] the [nội dung] actually requires.')
S(('de31', 'stances', 'view_a_stronger', 'body2', 'editorial_2026_alternative', 'b2partialfix_de31_view_a_stronger_body2_editorial_2026_alternative_ill1'),
  'For example, a [nội dung] trained to operate [nội dung] drones might be turned [nội dung] from a signals post before any test of the [nội dung] judgement and technical [nội dung] the [nội dung] actually requires.',
  'For example, a [nội dung] trained to operate [nội dung] drones might be turned away from a signals post before any test of the [nội dung] judgement and technical [nội dung] the [nội dung] actually requires.')
S(('de31', 'stances', 'view_b_stronger', 'body1', 'editorial_2026_alternative', 'b1partialfix_de31_view_b_stronger_body1_editorial_2026_alternative_ill1'),
  'For example, a [nội dung] trained to operate [nội dung] drones might be turned [nội dung] from a signals post before any test of the [nội dung] judgement and technical [nội dung] the [nội dung] actually requires.',
  'For example, a [nội dung] trained to operate [nội dung] drones might be turned away from a signals post before any test of the [nội dung] judgement and technical [nội dung] the [nội dung] actually requires.')
S(('de33', 'stances', 'negative', 'conclusion', 'conclusion'),
  'I regard the split as mainly negative because it harms both groups: serious players face [nội dung] and may feel unable to step [nội dung], while recreational players lose [nội dung], facilities and regular opportunities to play. Structured practice can develop [nội dung], but that benefit does not justify a [nội dung] that squeezes out informal play.',
  'I regard the split as mainly negative because it harms both groups: serious players face [nội dung] and may feel unable to step back, while recreational players lose [nội dung], facilities and regular opportunities to play. Structured practice can develop [nội dung], but that benefit does not justify a [nội dung] that squeezes out informal play.')
S(('de37', 'stances', 'view_b_stronger', 'body1', 'primary', 'b1s2'),
  'Many citizens lack the [nội dung], or resources to make [nội dung] choices, especially those from disadvantaged backgrounds.',
  'Many citizens lack the [nội dung], [nội dung], or resources to make [nội dung] choices, especially those from disadvantaged backgrounds.')
S(('de37', 'stances', 'view_b_stronger', 'body1', 'alternative', 'b1s2'),
  'Many citizens lack the [nội dung], or resources to make [nội dung] choices, especially those from disadvantaged backgrounds.',
  'Many citizens lack the [nội dung], [nội dung], or resources to make [nội dung] choices, especially those from disadvantaged backgrounds.')
S(('de37', 'stances', 'view_a_stronger', 'body2', 'primary', 'b2s2'),
  'Many citizens lack the [nội dung], or resources to make [nội dung] choices, especially those from disadvantaged backgrounds.',
  'Many citizens lack the [nội dung], [nội dung], or resources to make [nội dung] choices, especially those from disadvantaged backgrounds.')
S(('de37', 'stances', 'view_a_stronger', 'body2', 'alternative', 'b2s2'),
  'Many citizens lack the [nội dung], or resources to make [nội dung] choices, especially those from disadvantaged backgrounds.',
  'Many citizens lack the [nội dung], [nội dung], or resources to make [nội dung] choices, especially those from disadvantaged backgrounds.')
S(('de37', 'stances', 'integrated', 'body1', 'primary', 'b1s2'),
  'Many citizens lack the [nội dung], or resources to make [nội dung] choices, especially those from disadvantaged backgrounds.',
  'Many citizens lack the [nội dung], [nội dung], or resources to make [nội dung] choices, especially those from disadvantaged backgrounds.')
S(('de37', 'stances', 'integrated', 'body1', 'alternative', 'b1s2'),
  'Many citizens lack the [nội dung], or resources to make [nội dung] choices, especially those from disadvantaged backgrounds.',
  'Many citizens lack the [nội dung], [nội dung], or resources to make [nội dung] choices, especially those from disadvantaged backgrounds.')
S(('de46', 'stances', 'largely_disagree', 'body2', 'primary', 'b2s1'),
  'However, I largely disagree that unemployment is preferable, as employment provides essential financial [nội dung], and [nội dung] prospects that unemployment cannot offer.',
  'However, I largely disagree that unemployment is preferable, as employment provides essential financial [nội dung], [nội dung], and [nội dung] prospects that unemployment cannot offer.')
S(('de46', 'stances', 'largely_disagree', 'body2', 'alternative', 'b2s1'),
  'However, I largely disagree that unemployment is preferable, as employment provides essential financial [nội dung], and [nội dung] prospects that unemployment cannot offer.',
  'However, I largely disagree that unemployment is preferable, as employment provides essential financial [nội dung], [nội dung], and [nội dung] prospects that unemployment cannot offer.')
S(('de56', 'stances', 'completely_agree', 'body1', 'alternative', 'b1_six_a_branch'),
  'A sustained [nội dung] of technicians can hold [nội dung] industries even when they have the equipment to expand.',
  'A sustained [nội dung] of technicians can hold back industries even when they have the equipment to expand.')
S(('de60', 'stances', 'largely_disagree', 'body2', 'primary', 'b2s2'),
  '[nội dung], overharvesting and introduced species can remove populations faster than ecosystems can adapt.',
  '[nội dung], [nội dung], overharvesting and introduced species can remove populations faster than ecosystems can adapt.')
S(('de60', 'stances', 'largely_disagree', 'body2', 'editorial_2026_alternative', 'b2s2'),
  '[nội dung], overharvesting and introduced species can remove populations faster than ecosystems can adapt.',
  '[nội dung], [nội dung], overharvesting and introduced species can remove populations faster than ecosystems can adapt.')
S(('de61', 'stances', 'largely_disagree', 'body1', 'primary', 'b1s2'),
  'Evidence-based parenting courses can update parents on [nội dung], digital use and [nội dung] expectations, especially for [nội dung] parents.',
  'Evidence-based parenting courses can update parents on [nội dung], [nội dung], digital use and [nội dung] expectations, especially for [nội dung] parents.')
S(('de61', 'stances', 'largely_disagree', 'body1', 'editorial_2026_alternative', 'b1s2'),
  'Evidence-based parenting courses can update parents on [nội dung], digital use and [nội dung] expectations, especially for [nội dung] parents.',
  'Evidence-based parenting courses can update parents on [nội dung], [nội dung], digital use and [nội dung] expectations, especially for [nội dung] parents.')
S(('de61', 'stances', 'largely_agree', 'body2', 'primary', 'b2s2'),
  'Evidence-based parenting courses can update parents on [nội dung], digital use and [nội dung] expectations, especially for [nội dung] parents.',
  'Evidence-based parenting courses can update parents on [nội dung], [nội dung], digital use and [nội dung] expectations, especially for [nội dung] parents.')
S(('de61', 'stances', 'largely_agree', 'body2', 'editorial_2026_alternative', 'b2s2'),
  'Evidence-based parenting courses can update parents on [nội dung], digital use and [nội dung] expectations, especially for [nội dung] parents.',
  'Evidence-based parenting courses can update parents on [nội dung], [nội dung], digital use and [nội dung] expectations, especially for [nội dung] parents.')
S(('de65', 'stances', 'largely_agree', 'body2', 'primary', 'b2_six_p_detail'),
  'The goods are then imported [nội dung], so [nội dung] continues while the emissions are simply recorded in the [nội dung].',
  'The goods are then imported back, so [nội dung] continues while the emissions are simply recorded in the [nội dung].')
S(('de65', 'stances', 'largely_disagree', 'body1', 'primary', 'b1_six_p_detail'),
  'The goods are then imported [nội dung], so [nội dung] continues while the emissions are simply recorded in the [nội dung].',
  'The goods are then imported back, so [nội dung] continues while the emissions are simply recorded in the [nội dung].')
S(('de68', 'stances', 'default', 'body1', 'primary', 'b1s1'),
  '[tính từ bổ nghĩa] recycling rates often reflect the fact that throwing things [nội dung] is easier than reaching a [nội dung] point or working out what the recycling [nội dung] accepts.',
  '[tính từ bổ nghĩa] recycling rates often reflect the fact that throwing things away is easier than reaching a [nội dung] point or working out what the recycling [nội dung] accepts.')
S(('de68', 'stances', 'default', 'body1', 'editorial_2026_alternative', 'b1s1'),
  '[tính từ bổ nghĩa] recycling rates often reflect the fact that throwing things [nội dung] is easier than reaching a [nội dung] point or working out what the recycling [nội dung] accepts.',
  '[tính từ bổ nghĩa] recycling rates often reflect the fact that throwing things away is easier than reaching a [nội dung] point or working out what the recycling [nội dung] accepts.')
S(('de68', 'stances', 'default', 'body2', 'editorial_2026_alternative', 'b2_six_a_detail'),
  'If shops accept the containers, customers can bring them [nội dung] on their [nội dung] shopping [nội dung] and receive the refund at once.',
  'If shops accept the containers, customers can bring them back on their [nội dung] shopping [nội dung] and receive the refund at once.')
S(('de68', 'stances', 'default', 'body2', 'editorial_2026_alternative', 'b2_six_a_result'),
  'Throwing [nội dung] a [nội dung] means giving up [nội dung] that could have been recovered with [nội dung].',
  'Throwing away a [nội dung] means giving up [nội dung] that could have been recovered with [nội dung].')
S(('de70', 'stances', 'largely_agree', 'body1', 'primary', 'b1_six_p_detail'),
  'The [nội dung] may need to pay for temporary cover or turn [nội dung] orders if no qualified replacement is available.',
  'The [nội dung] may need to pay for temporary cover or turn away orders if no qualified replacement is available.')
S(('de70', 'stances', 'largely_disagree', 'body2', 'primary', 'b2_six_p_detail'),
  'The [nội dung] may need to pay for temporary cover or turn [nội dung] orders if no qualified replacement is available.',
  'The [nội dung] may need to pay for temporary cover or turn away orders if no qualified replacement is available.')
S(('de72', 'stances', 'integrated', 'intro', 'intro1'),
  'Work, some say, gives [nội dung] a [nội dung] of friends as well as a [nội dung], whereas others prefer to build their social lives [nội dung] from colleagues.',
  'Work, some say, gives [nội dung] a [nội dung] of friends as well as a [nội dung], whereas others prefer to build their social lives away from colleagues.')
S(('de72', 'stances', 'view_a_stronger', 'intro', 'intro1'),
  'Work, some say, gives [nội dung] a [nội dung] of friends as well as a [nội dung], whereas others prefer to build their social lives [nội dung] from colleagues.',
  'Work, some say, gives [nội dung] a [nội dung] of friends as well as a [nội dung], whereas others prefer to build their social lives away from colleagues.')
S(('de72', 'stances', 'view_b_stronger', 'intro', 'intro1'),
  'Work, some say, gives [nội dung] a [nội dung] of friends as well as a [nội dung], whereas others prefer to build their social lives [nội dung] from colleagues.',
  'Work, some say, gives [nội dung] a [nội dung] of friends as well as a [nội dung], whereas others prefer to build their social lives away from colleagues.')
S(('de73', 'stances', 'view_a_stronger', 'body2', 'alternative', 'b2_six_a_detail'),
  'Weighing the leftovers again shows whether that change reduced the amount of [nội dung] thrown [nội dung].',
  'Weighing the leftovers again shows whether that change reduced the amount of [nội dung] thrown away.')
S(('de73', 'stances', 'view_b_stronger', 'body1', 'alternative', 'b1_six_a_detail'),
  'Weighing the leftovers again shows whether that change reduced the amount of [nội dung] thrown [nội dung].',
  'Weighing the leftovers again shows whether that change reduced the amount of [nội dung] thrown away.')
S(('de73', 'stances', 'integrated', 'body1', 'alternative', 'b1_six_a_detail'),
  'Weighing the leftovers again shows whether that change reduced the amount of [nội dung] thrown [nội dung].',
  'Weighing the leftovers again shows whether that change reduced the amount of [nội dung] thrown away.')
S(('de76', 'stances', 'largely_agree', 'body2', 'primary', 'b2s1'),
  'A widely shared international [nội dung] reduces communication costs in [nội dung], travel and [nội dung].',
  'A widely shared international [nội dung] reduces communication costs in [nội dung], [nội dung], travel and [nội dung].')
S(('de76', 'stances', 'largely_agree', 'body2', 'editorial_2026_alternative', 'b2s1'),
  'A widely shared international [nội dung] reduces communication costs in [nội dung], travel and [nội dung].',
  'A widely shared international [nội dung] reduces communication costs in [nội dung], [nội dung], travel and [nội dung].')
S(('de76', 'stances', 'largely_disagree', 'body1', 'primary', 'b1s1'),
  'Admittedly, a widely shared international [nội dung] reduces communication costs in [nội dung], travel and [nội dung].',
  'Admittedly, a widely shared international [nội dung] reduces communication costs in [nội dung], [nội dung], travel and [nội dung].')
S(('de76', 'stances', 'largely_disagree', 'body1', 'editorial_2026_alternative', 'b1s1'),
  'Admittedly, a widely shared international [nội dung] reduces communication costs in [nội dung], travel and [nội dung].',
  'Admittedly, a widely shared international [nội dung] reduces communication costs in [nội dung], [nội dung], travel and [nội dung].')
S(('de78', 'stances', 'disagree', 'body1', 'primary', 'b1s2'),
  'Students who struggle with [nội dung], and vocabulary may feel discouraged and develop negative attitudes towards learning.',
  'Students who struggle with [nội dung], [nội dung], and vocabulary may feel discouraged and develop negative attitudes towards learning.')
S(('de78', 'stances', 'disagree', 'body1', 'alternative', 'b1s2'),
  'Students who struggle with [nội dung], and vocabulary may feel discouraged and develop negative attitudes towards learning.',
  'Students who struggle with [nội dung], [nội dung], and vocabulary may feel discouraged and develop negative attitudes towards learning.')
S(('de96', 'stances', 'integrated', 'body1', 'editorial_2026_alternative', 'b1_six_a_detail'),
  'Cleaning up the [nội dung] later might help other organisms, but it cannot bring [nội dung] a species that no longer exists.',
  'Cleaning up the [nội dung] later might help other organisms, but it cannot bring back a species that no longer exists.')
S(('de96', 'stances', 'view_a_stronger', 'body2', 'editorial_2026_alternative', 'b2_six_a_detail'),
  'Cleaning up the [nội dung] later might help other organisms, but it cannot bring [nội dung] a species that no longer exists.',
  'Cleaning up the [nội dung] later might help other organisms, but it cannot bring back a species that no longer exists.')
S(('de96', 'stances', 'view_b_stronger', 'body1', 'editorial_2026_alternative', 'b1_six_a_detail'),
  'Cleaning up the [nội dung] later might help other organisms, but it cannot bring [nội dung] a species that no longer exists.',
  'Cleaning up the [nội dung] later might help other organisms, but it cannot bring back a species that no longer exists.')
S(('de97', 'stances', 'largely_agree', 'body1', 'primary', 'b1s2'),
  'A portable [nội dung] lets people respond while [nội dung] from a fixed [nội dung], which matters when a [nội dung] depends on reaching [nội dung] in [nội dung].',
  'A portable [nội dung] lets people respond while away from a fixed [nội dung], which matters when a [nội dung] depends on reaching [nội dung] in [nội dung].')
S(('de97', 'stances', 'largely_agree', 'body1', 'alternative', 'b1s2'),
  'A portable [nội dung] lets people respond while [nội dung] from a fixed [nội dung], which matters when a [nội dung] depends on reaching [nội dung] in [nội dung].',
  'A portable [nội dung] lets people respond while away from a fixed [nội dung], which matters when a [nội dung] depends on reaching [nội dung] in [nội dung].')
S(('de97', 'stances', 'largely_disagree', 'body2', 'primary', 'b2s2'),
  'A portable [nội dung] lets people respond while [nội dung] from a fixed [nội dung], which matters when a [nội dung] depends on reaching [nội dung] in [nội dung].',
  'A portable [nội dung] lets people respond while away from a fixed [nội dung], which matters when a [nội dung] depends on reaching [nội dung] in [nội dung].')
S(('de97', 'stances', 'largely_disagree', 'body2', 'alternative', 'b2s2'),
  'A portable [nội dung] lets people respond while [nội dung] from a fixed [nội dung], which matters when a [nội dung] depends on reaching [nội dung] in [nội dung].',
  'A portable [nội dung] lets people respond while away from a fixed [nội dung], which matters when a [nội dung] depends on reaching [nội dung] in [nội dung].')
S(('de97', 'stances', 'largely_disagree', 'intro', 'intro2'),
  'Although [nội dung] devices can interrupt [nội dung], I largely disagree that the disadvantages of [nội dung] outweigh its advantages, because timely updates help people coordinate plans and stay close to people who live far [nội dung].',
  'Although [nội dung] devices can interrupt [nội dung], I largely disagree that the disadvantages of [nội dung] outweigh its advantages, because timely updates help people coordinate plans and stay close to people who live far away.')
S(('de97', 'stances', 'completely_disagree', 'body1', 'primary', 'b1s2'),
  'A portable [nội dung] lets people respond while [nội dung] from a fixed [nội dung], which matters when a [nội dung] depends on reaching [nội dung] in [nội dung].',
  'A portable [nội dung] lets people respond while away from a fixed [nội dung], which matters when a [nội dung] depends on reaching [nội dung] in [nội dung].')
S(('de97', 'stances', 'completely_disagree', 'body1', 'alternative', 'b1s2'),
  'A portable [nội dung] lets people respond while [nội dung] from a fixed [nội dung], which matters when a [nội dung] depends on reaching [nội dung] in [nội dung].',
  'A portable [nội dung] lets people respond while away from a fixed [nội dung], which matters when a [nội dung] depends on reaching [nội dung] in [nội dung].')
S(('de106', 'stances', 'largely_agree', 'intro', 'intro1'),
  'Historical objects, it is argued, should be sent [nội dung] to their [nội dung] of [nội dung].',
  'Historical objects, it is argued, should be sent back to their [nội dung] of [nội dung].')
S(('de106', 'stances', 'largely_disagree', 'intro', 'intro1'),
  'Historical objects, it is argued, should be sent [nội dung] to their [nội dung] of [nội dung].',
  'Historical objects, it is argued, should be sent back to their [nội dung] of [nội dung].')
S(('de106', 'stances', 'largely_disagree', 'conclusion', 'conclusion'),
  'In conclusion, I largely disagree with return based on [nội dung]: objects proven to have been taken without consent should go [nội dung], but documented transfers and objects significant to several communities should normally remain where they are or be shared by agreement.',
  'In conclusion, I largely disagree with return based on [nội dung]: objects proven to have been taken without consent should go back, but documented transfers and objects significant to several communities should normally remain where they are or be shared by agreement.')
S(('de112', 'stances', 'default', 'body2', 'primary', 'b2_six_p_branch'),
  'Throwing [nội dung] a [nội dung] because [nội dung] control has failed also discards the working [nội dung], metal [nội dung] and other usable components.',
  'Throwing away a [nội dung] because [nội dung] control has failed also discards the working [nội dung], metal [nội dung] and other usable components.')
S(('de112', 'stances', 'default', 'intro', 'intro1'),
  'Rather than repairing and reusing broken items, people are increasingly throwing them [nội dung] and buying replacements.',
  # Integrator: verbatim structure masked at content nouns.
  'Rather than repairing and reusing broken [nội dung], people are increasingly throwing them away and buying [nội dung].')
S(('de112', 'stances', 'default', 'conclusion', 'conclusion'),
  'In conclusion, [nội dung] and convenient replacements and difficult repairs explain the shift [nội dung] from fixing broken goods, and the result is unnecessary use of resources and repeated [nội dung].',
  'In conclusion, [nội dung] and convenient replacements and difficult repairs explain the shift away from fixing broken goods, and the result is unnecessary use of resources and repeated [nội dung].')
S(('de116', 'stances', 'largely_disagree', 'body2', 'primary', 'b2_six_p_result'),
  'Giving [nội dung] a [nội dung] share of the [nội dung] could leave the family with fewer options precisely when its obligations increase.',
  'Giving away a [nội dung] share of the [nội dung] could leave the family with fewer options precisely when its obligations increase.')
S(('de116', 'stances', 'largely_disagree', 'body2', 'editorial_2026_alternative', 'b2_six_a_result'),
  'The [nội dung] can have lasting value even when the [nội dung] is never given [nội dung].',
  'The [nội dung] can have lasting value even when the [nội dung] is never given away.')
S(('de116', 'stances', 'largely_agree', 'body1', 'primary', 'b1_six_p_result'),
  'Giving [nội dung] a [nội dung] share of the [nội dung] could leave the family with fewer options precisely when its obligations increase.',
  'Giving away a [nội dung] share of the [nội dung] could leave the family with fewer options precisely when its obligations increase.')
S(('de116', 'stances', 'largely_agree', 'body1', 'editorial_2026_alternative', 'b1_six_a_result'),
  'The [nội dung] can have lasting value even when the [nội dung] is never given [nội dung].',
  'The [nội dung] can have lasting value even when the [nội dung] is never given away.')
S(('de119', 'stances', 'negative', 'body2', 'primary', 'b2_six_p_detail'),
  'Renting farther [nội dung] can reduce the monthly [nội dung] but may add several hours of travel to the working [nội dung].',
  'Renting farther away can reduce the monthly [nội dung] but may add several hours of travel to the working [nội dung].')
S(('de119', 'stances', 'positive', 'body1', 'primary', 'b1_six_p_detail'),
  'Renting farther [nội dung] can reduce the monthly [nội dung] but may add several hours of travel to the working [nội dung].',
  'Renting farther away can reduce the monthly [nội dung] but may add several hours of travel to the working [nội dung].')
S(('de123', 'stances', 'advantages_outweigh', 'body1', 'primary', 'b1s2'),
  'If [nội dung] is increasingly measured by [nội dung] and [nội dung], local traditions and communal obligations may receive less [nội dung] and [nội dung].',
  'If [nội dung] is increasingly measured by [nội dung] and [nội dung], [nội dung], local traditions and communal obligations may receive less [nội dung] and [nội dung].')
S(('de123', 'stances', 'advantages_outweigh', 'body1', 'editorial_2026_alternative', 'b1s2'),
  'If [nội dung] is increasingly measured by [nội dung] and [nội dung], local traditions and communal obligations may receive less [nội dung] and [nội dung].',
  'If [nội dung] is increasingly measured by [nội dung] and [nội dung], [nội dung], local traditions and communal obligations may receive less [nội dung] and [nội dung].')
S(('de123', 'stances', 'disadvantages_outweigh', 'body2', 'primary', 'b2s2'),
  'If [nội dung] is increasingly measured by [nội dung] and [nội dung], local traditions and communal obligations may receive less [nội dung] and [nội dung].',
  'If [nội dung] is increasingly measured by [nội dung] and [nội dung], [nội dung], local traditions and communal obligations may receive less [nội dung] and [nội dung].')
S(('de123', 'stances', 'disadvantages_outweigh', 'body2', 'editorial_2026_alternative', 'b2s2'),
  'If [nội dung] is increasingly measured by [nội dung] and [nội dung], local traditions and communal obligations may receive less [nội dung] and [nội dung].',
  'If [nội dung] is increasingly measured by [nội dung] and [nội dung], [nội dung], local traditions and communal obligations may receive less [nội dung] and [nội dung].')
S(('de125', 'stances', 'integrated', 'body2', 'editorial_2026_alternative', 'b2_six_a_branch'),
  'An older [nội dung] whose family lives far [nội dung] may arrange a regular [nội dung] call between visits.',
  'An older [nội dung] whose family lives far away may arrange a regular [nội dung] call between visits.')
S(('de125', 'stances', 'view_b_stronger', 'body2', 'editorial_2026_alternative', 'b2_six_a_branch'),
  'An older [nội dung] whose family lives far [nội dung] may arrange a regular [nội dung] call between visits.',
  'An older [nội dung] whose family lives far away may arrange a regular [nội dung] call between visits.')
S(('de142', 'stances', 'view_b_stronger', 'body1', 'primary', 'b1s2'),
  'Domestic charities may know disadvantaged communities better and can report [nội dung] to donors more easily than organisations working through [nội dung] overseas partners.',
  'Domestic charities may know disadvantaged communities better and can report back to donors more easily than organisations working through [nội dung] overseas partners.')
S(('de142', 'stances', 'view_b_stronger', 'body1', 'alternative', 'b1s2'),
  'Domestic charities may know disadvantaged communities better and can report [nội dung] to donors more easily than organisations working through [nội dung] overseas partners.',
  'Domestic charities may know disadvantaged communities better and can report back to donors more easily than organisations working through [nội dung] overseas partners.')
S(('de145', 'stances', 'default', 'body1', 'primary', 'b1_six_p_detail'),
  'Moving farther [nội dung] can reduce housing costs while increasing the [nội dung] and [nội dung] spent getting to work.',
  'Moving farther away can reduce housing costs while increasing the [nội dung] and [nội dung] spent getting to work.')
S(('de154', 'stances', 'disadvantages_outweigh', 'body2', 'editorial_2026_alternative', 'b2partialfix_de154_disadvantages_outweigh_body2_editorial_2026_alternative_ill1'),
  'For example, a family may throw [nội dung] a [nội dung] that still keeps food [nội dung] simply because [nội dung] has broken and cannot be replaced, so the whole [nội dung] must be collected and processed as waste.',
  'For example, a family may throw away a [nội dung] that still keeps food [nội dung] simply because [nội dung] has broken and cannot be replaced, so the whole [nội dung] must be collected and processed as waste.')
S(('de154', 'stances', 'advantages_outweigh', 'body1', 'editorial_2026_alternative', 'b1partialfix_de154_advantages_outweigh_body1_editorial_2026_alternative_ill1'),
  'For example, a family may throw [nội dung] a [nội dung] that still keeps food [nội dung] simply because [nội dung] has broken and cannot be replaced, so the whole [nội dung] must be collected and processed as waste.',
  'For example, a family may throw away a [nội dung] that still keeps food [nội dung] simply because [nội dung] has broken and cannot be replaced, so the whole [nội dung] must be collected and processed as waste.')

# Route details that contradicted the strengthened stance.
R("de138", "view_b_stronger", "body2", "alternative",
  "b2_six_a_branch",
  en="Even an embedded weekly news slot must be taken from "
     "an existing lesson, so core material is shortened or "
     "dropped to make room.",
  vi="Ngay cả khoảng tin tức lồng ghép hằng tuần cũng phải lấy "
     "từ tiết học hiện có, nên nội dung cốt lõi bị rút ngắn "
     "hoặc bỏ để có chỗ.",
  idea="Cơ chế: giờ tin lồng ghép vẫn lấy từ tiết hiện có, nội "
       "dung cốt lõi bị rút/bỏ",
  words=["embedded weekly news slot",
         "core material is shortened or dropped to make room"],
  structure="Even an embedded weekly news [nội dung] must be "
            "taken from an existing lesson, so core material "
            "is shortened or dropped to make [nội dung].")
R("de138", "view_b_stronger", "body2", "alternative",
  "b2_six_a_detail",
  en="A geography class that stops its water-supply unit for "
     "a current drought report loses time for the concepts "
     "the unit exists to teach.",
  vi="Lớp địa lý dừng bài cấp nước cho bản tin hạn hán hiện tại "
     "mất thời gian cho khái niệm mà bài học tồn tại để dạy.",
  idea="Cụ thể hóa: dừng bài cấp nước cho tin hạn hán mất thời "
       "gian khái niệm cốt lõi",
  words=["stops its water-supply unit for a current drought report",
         "loses time for the concepts the unit exists to teach"],
  structure="A geography class that stops its water-supply "
            "[nội dung] for a current drought report loses "
            "time for the concepts the unit exists to "
            "[nội dung].")
R("de138", "view_b_stronger", "body2", "alternative",
  "b2_six_a_result",
  en="Embedding therefore does not remove the cost; it only "
     "hides which core learning was displaced.",
  vi="Lồng ghép vì vậy không loại bỏ chi phí; nó chỉ che giấu "
     "học cốt lõi nào đã bị chiếm chỗ.",
  idea="Hệ quả: lồng ghép không loại bỏ chi phí, chỉ che học "
       "cốt lõi bị chiếm chỗ",
  words=["Embedding therefore does not remove the cost",
         "hides which core learning was displaced"],
  structure='Embedding therefore does not remove the [nội dung]; it only hides which core learning was displaced.')
R("de37", "view_b_stronger", "body1", "primary", "b1_six_p_branch",
  en='The state can meet its limited role by enforcing food safety rules that stop unsafe products reaching shops.',
  vi='Nhà nước có thể thực hiện vai trò giới hạn của mình bằng cách thực thi quy tắc an toàn thực phẩm ngăn sản phẩm không an toàn tới cửa hàng.',
  idea="Cơ chế: nhà nước thực thi an toàn thực phẩm, ngăn sản "
       "phẩm không an toàn tới cửa hàng",
  words=["enforcing food safety rules",
         "stop unsafe products reaching shops"],
  structure='The state can meet its limited [nội dung] by enforcing food safety rules that stop unsafe products reaching [nội dung].')
R("de37", "view_b_stronger", "body1", "primary", "b1_six_p_detail",
  en="Honest, comparable labels then let each shopper judge "
     "contents and price without the state directing the "
     "choice.",
  vi="Nhãn trung thực, so sánh được sau đó giúp mỗi người mua "
     "đánh giá thành phần và giá mà nhà nước không chỉ đạo lựa chọn.",
  idea="Cụ thể hóa: nhãn trung thực/so sánh được, nhà nước "
       "không chỉ đạo lựa chọn",
  words=["Honest, comparable labels",
         "without the state directing the choice"],
  structure="Honest, comparable [nội dung] then let each "
            "shopper judge contents and price without the "
            "state directing the [nội dung].")
R("de37", "view_b_stronger", "body1", "primary", "b1_six_p_result",
  en="Safety and information are therefore protected while "
     "responsibility for the diet itself remains with the "
     "individual.",
  vi="An toàn và thông tin vì vậy được bảo vệ trong khi trách "
     "nhiệm về chính chế độ ăn vẫn thuộc về cá nhân.",
  idea="Hệ quả: an toàn/thông tin được bảo vệ, trách nhiệm chế "
       "độ ăn thuộc cá nhân",
  words=["Safety and information are therefore protected",
         "responsibility for the diet itself remains with the individual"],
  structure='Safety and information are therefore protected while responsibility for the diet itself remains with the [nội dung].')
R("de62", "view_b_stronger", "body2", "editorial_2026_alternative",
  "b2_six_a_detail",
  en="A loan repaid from later earnings lets a student meet "
     "the full cost without paying it upfront.",
  vi="Khoản vay trả từ thu nhập sau này giúp sinh viên đáp ứng "
     "toàn bộ chi phí mà không trả trước.",
  idea="Cụ thể hóa: vay trả từ thu nhập sau, đáp ứng toàn bộ "
       "chi phí không trả trước",
  words=["loan repaid from later earnings",
         "meet the full cost without paying it upfront"],
  structure="A loan repaid from later [nội dung] lets a "
            "student meet the full cost without paying it "
            "[nội dung].")
R("de62", "view_b_stronger", "body2", "editorial_2026_alternative",
  "b2_six_a_result",
  en="The graduate who receives the private benefit therefore "
     "carries the cost, rather than taxpayers who may never "
     "attend university.",
  vi="Người tốt nghiệp nhận lợi ích cá nhân vì vậy gánh chi "
     "phí, thay vì người nộp thuế có thể không bao giờ học đại học.",
  idea="Hệ quả: người tốt nghiệp nhận lợi ích gánh chi phí thay "
       "người nộp thuế",
  words=["graduate who receives the private benefit therefore carries the cost",
         "taxpayers who may never attend university"],
  structure="The graduate who receives the private "
            "[nội dung] therefore carries the cost, rather "
            "than taxpayers who may never attend "
            "[nội dung].")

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
    print("round35_hand2026: FAILED checks")
    for b in bad + missing:
        print(" ", b)
    sys.exit(1)
for fn in FILES:
    if not DRY:
        (ROOT / fn).write_text(
            json.dumps(DATA[fn], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")
print(f"round35_hand2026: {len(changes)} field changes"
      + (" (dry-run)" if DRY else ""))
for c in changes:
    print(" ", c)
