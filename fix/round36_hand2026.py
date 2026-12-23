#!/usr/bin/env python3
"""Round-36 HAND-EDIT fixes, source-2026 + handwriting only.

Owner order: rules scan for candidates only; final content is
hand-written per record.  No generation logic: every replacement
below is an exact hand-written value for named record paths.
Owns ONLY 2026.json + handwriting.json (+ this script).
No overlay/2025/JS/docs, no commit/push.  Idempotent.
Every cue asserted verbatim (word-boundary) in its EN.

Scope (reports .r30b/.r30e, base a546f47): (1) de84 integrated
body2 result ranking removed, both routes neither-general;
de81 integrated bodies checked clean (position is overlay-owned,
noted for overlay worker, not edited here); (2) E blocking
de136 in-order-to complement, de29 help+object+bare-infinitive
complement, guided handwriting shared list cues completed in
both guided sides (+ de1 source copies); (3) B minors de138
route_label cost + own-voice concession hedge, de12/de153
route_labels, de29/de140 integrated topic/detail own-voice
enacting gate/split; de50/de138 labels overlay-owned (noted);
(4) E minors 2026 list cues (de142/de24/de8/de46/de103/de66);
(5) corpus scans, hand-read: cue list-suffix deletion
(99 candidates, true partial lists completed below; clause/
appositive commas rejected), help+object+bare-infinitive
complement (de28/de41/de59/de88/de140), in-order-to complement
(only de136 in corpus), integrated label/position vs intro
(39 integrated hand-read; de8/de81/de84 overlay contradictions
noted for overlay worker, source bodies clean/conditional).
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


ALT = ["primary", "alternative"]
EALT = ["primary", "editorial_2026_alternative"]
ILL = ["primary", "illustrate", "illustrate_and_evaluate"]

# ================================================================
# 1. de84 integrated body2 result: remove content-stronger
#    ranking; both routes consistent with neither-general.
#    (label/position are overlay-owned: see report notes.)
# ================================================================
R("de84", "integrated", "body2", "primary", "b2_six_p_result",
  en="Teachers may therefore see more impatience even when the "
     "programme itself contained nothing aggressive; duration "
     "can thus worsen behaviour without supplying any specific "
     "conduct to copy, so neither content nor duration matters "
     "more in general.",
  vi="Giáo viên vì vậy có thể thấy trẻ mất kiên nhẫn hơn ngay "
     "cả khi chương trình không chứa gì hung hăng; thời lượng "
     "do đó có thể làm hành vi xấu đi mà không cung cấp hành "
     "vi cụ thể nào để bắt chước, nên cả nội dung lẫn thời "
     "lượng đều không quan trọng hơn nói chung.",
  idea="Hệ quả: thời lượng làm trẻ mất kiên nhẫn nhưng không "
       "cho hành vi để bắt chước; không bên nào quan trọng hơn "
       "nói chung",
  words=["neither content nor duration matters more in general",
         "without supplying any specific conduct to copy"],
  structure="Teachers may therefore see more [nội dung] even "
            "when the [nội dung] contained nothing aggressive; "
            "[nội dung] can thus worsen [nội dung] without "
            "supplying any specific conduct to copy, so neither "
            "content nor duration matters more in general.")
R("de84", "integrated", "body2", "alternative", "b2_six_a_result",
  en="Losing regular opportunities to practise these skills "
     "can leave the child less prepared to manage "
     "disagreements elsewhere, which is a cost of duration "
     "rather than evidence that either factor matters more "
     "in general.",
  vi="Mất cơ hội luyện thường xuyên các kỹ năng này có thể "
     "khiến trẻ kém sẵn sàng xử lý bất đồng ở nơi khác, và đó "
     "là chi phí của thời lượng chứ không phải bằng chứng rằng "
     "yếu tố nào quan trọng hơn nói chung.",
  idea="Hệ quả: mất luyện kỹ năng là chi phí của thời lượng, "
       "không phải bằng chứng bên nào quan trọng hơn nói chung",
  words=["less prepared to manage disagreements elsewhere",
         "rather than evidence that either factor matters more "
         "in general"],
  structure="Losing regular opportunities to practise these "
            "skills can leave the [nội dung] less prepared to "
            "manage disagreements elsewhere, which is a cost "
            "of duration rather than evidence that either "
            "factor matters more in general.")

# ================================================================
# 2. E blocking cue complements + guided shared list cues.
# ================================================================
CALL("de136", "follow the report in order",
     "follow the report in order to understand a discussion "
     "already taking place in their social circle")
CALL("de29", "include information intended to help a distant "
             "recipient",
     "include information intended to help a distant recipient "
     "identify where the signal came from")
for _side in ("positive", "negative"):
    HW(_side, "b1s1", words=[
        "digital devices are faster for communication, study "
        "and routine paperwork"])
    HW(_side, "b1s2", words=[
        "can now be typed, edited, copied and shared instantly"])
# de1 source copies of the same shared sentences
R("de1", "default", "body1", "primary", "b1s1", words=[
    "digital devices are faster for communication, study and "
    "routine paperwork"])
R("de1", "positive", "body1", "primary", "b1s1", words=[
    "digital devices are faster for communication, study and "
    "routine paperwork"])
R("de1", "positive", "body1", "editorial_2026_alternative",
  "b1s1", words=[
    "faster for communication, study and routine paperwork"])
R("de1", "positive", "body1", "primary", "b1s2", words=[
    "can now be typed, edited, copied and shared instantly",
    "harder to search or store"])
R("de1", "positive", "body1", "editorial_2026_alternative",
  "b1s2", words=[
    "can now be typed, edited, copied and shared instantly",
    "slower and harder to search"])
CALL("de1", "copied and shared instantly",
     "can now be typed, edited, copied and shared instantly")

# ================================================================
# 3. B minors: route_labels + de138 concession hedge.
# ================================================================
L("de138", "view_b_stronger", "body2", "alternative",
  "Thay thế — giờ tin lồng ghép trong bài địa lý về nguồn "
  "nước vẫn chiếm thời gian của khái niệm cốt lõi")
L("de12", "completely_disagree", "body2", "alternative",
  "Thay thế — dữ liệu quan sát công khai của nhiệm vụ cho "
  "học sinh một bộ dữ liệu để phân tích lâu sau khi sự kiện "
  "kết thúc")
L("de153", "view_a_stronger", "body2", "primary",
  "Chính — gia đình cách trường vài km, không có ô tô hay "
  "xe buýt đến trước giờ học")
T("de138", "view_b_stronger", "body1", ALT, "b1s2",
  "Supporters point to a highly connected world in which "
  "global events can affect local life, but that connection "
  "alone does not justify a regular claim on lesson time.",
  "Người ủng hộ chỉ ra một thế giới kết nối cao, nơi sự "
  "kiện toàn cầu có thể ảnh hưởng đời sống địa phương, nhưng "
  "sự kết nối đó tự nó không biện minh cho việc thường "
  "xuyên chiếm giờ học.",
  "Nhượng bộ có giới hạn: thế giới kết nối chưa đủ biện "
  "minh chiếm giờ học thường xuyên",
  ["highly connected world",
   "does not justify a regular claim on lesson time"],
  "Supporters point to a highly connected [nội dung] in "
  "which global events can affect local [nội dung], but "
  "that connection alone does not justify a regular claim "
  "on lesson time.")

# ================================================================
# 4. de29 integrated: topic/detail own voice enacting the
#    agreement gate (all three routes, both bodies).
# ================================================================
T("de29", "integrated", "body1", ILL, "b1s1",
  "Listening should continue, and a deliberate transmission "
  "should be allowed only after broad international "
  "agreement and a rigorous risk assessment, because a "
  "verified reply could produce major scientific benefits.",
  "Việc lắng nghe nên tiếp tục, và chỉ nên cho phép chủ "
  "động phát thông điệp sau khi có đồng thuận quốc tế rộng "
  "rãi và đánh giá rủi ro nghiêm ngặt, vì hồi đáp được xác "
  "minh có thể mang lại lợi ích khoa học lớn.",
  "Cổng tích hợp: tiếp tục lắng nghe; phát tín hiệu chỉ "
  "sau đồng thuận quốc tế và đánh giá rủi ro",
  ["only after broad international agreement and a rigorous "
   "risk assessment",
   "produce major scientific benefits"],
  "Listening should continue, and a deliberate [nội dung] "
  "should be allowed only after broad international "
  "agreement and a rigorous risk assessment, because a "
  "verified reply could produce major scientific benefits.")
T("de29", "integrated", "body1", ILL, "b1s2",
  "That gate keeps the scientific opportunity open: "
  "confirmed contact would transform knowledge about life, "
  "intelligence and the place of humanity in the universe.",
  "Cổng đó giữ cơ hội khoa học mở: liên lạc được xác nhận "
  "sẽ làm thay đổi hiểu biết về sự sống, trí tuệ và vị trí "
  "của loài người trong vũ trụ.",
  "Cổng giữ cơ hội: liên lạc xác nhận đổi hiểu biết về sự "
  "sống, trí tuệ, vị trí loài người",
  ["That gate keeps the scientific opportunity open",
   "transform knowledge about life, intelligence and the "
   "place of humanity in the universe"],
  "That gate keeps the scientific [nội dung] open: "
  "confirmed contact would transform knowledge about life, "
  "intelligence and the place of humanity in the universe.")
T("de29", "integrated", "body2", ILL, "b2s1",
  "Until that agreement and assessment exist, actively "
  "announcing Earth's presence would create an unknown "
  "security risk because the intentions and capabilities of "
  "extraterrestrial life cannot be assessed.",
  "Cho đến khi có đồng thuận và đánh giá đó, chủ động công "
  "bố sự hiện diện của Trái Đất sẽ tạo rủi ro an ninh chưa "
  "biết vì không thể đánh giá ý định và năng lực của sự "
  "sống ngoài hành tinh.",
  "Chưa qua cổng thì không phát: rủi ro an ninh chưa biết, "
  "không đánh giá được ý định/năng lực ngoài hành tinh",
  ["Until that agreement and assessment exist",
   "intentions and capabilities of extraterrestrial life "
   "cannot be assessed"],
  "Until that agreement and assessment exist, actively "
  "announcing Earth's [nội dung] would create an unknown "
  "security risk because the intentions and capabilities "
  "of extraterrestrial [nội dung] cannot be assessed.")
T("de29", "integrated", "body2", ILL, "b2s2",
  "A transmitted signal could reveal information about our "
  "location without any guarantee that a recipient would be "
  "peaceful or technologically comparable, and it could "
  "not be withdrawn once sent.",
  "Tín hiệu phát đi có thể tiết lộ vị trí của chúng ta mà "
  "không có gì bảo đảm bên nhận có ý định hòa bình hoặc có "
  "trình độ công nghệ tương đương, và không thể thu hồi "
  "một khi đã phát.",
  "Tín hiệu tiết lộ vị trí, không bảo đảm bên nhận hòa "
  "bình/tương đương, không thu hồi được",
  ["reveal information about our location",
   "could not be withdrawn once sent"],
  "A transmitted signal could reveal [nội dung] about our "
  "[nội dung] without any guarantee that a recipient would "
  "be peaceful or technologically comparable, and it could "
  "not be withdrawn once sent.")

# ================================================================
# 5. de140 integrated: topic/detail own voice enacting the
#    common-foundation / substantial-room split.
# ================================================================
T("de140", "integrated", "body1", EALT, "b1s1",
  "The common part of education should build civic and "
  "practical foundations that every learner needs, whatever "
  "ambition they later pursue.",
  "Phần chung của giáo dục nên xây nền tảng công dân và "
  "thực tiễn mà mọi người học đều cần, bất kể tham vọng họ "
  "theo đuổi sau này.",
  "Tích hợp phía chung: nền tảng công dân/thực tiễn cho "
  "mọi người học",
  ["common part of education",
   "civic and practical foundations that every learner needs"],
  "The common part of [nội dung] should build civic and "
  "practical foundations that every [nội dung] needs, "
  "whatever ambition they later pursue.")
T("de140", "integrated", "body1", EALT, "b1s2",
  "Literacy, numeracy, civic understanding and cooperation "
  "belong in that shared foundation because they let people "
  "work, judge public claims and take part in community life.",
  "Đọc viết, tính toán, hiểu biết công dân và hợp tác thuộc "
  "nền tảng chung đó vì chúng giúp con người làm việc, đánh "
  "giá tuyên bố công cộng và tham gia đời sống cộng đồng.",
  "Nền chung gồm đọc viết, tính toán, hiểu biết công dân, "
  "hợp tác",
  ["Literacy, numeracy, civic understanding and cooperation",
   "take part in community life"],
  "Literacy, numeracy, civic understanding and cooperation "
  "belong in that shared [nội dung] because they let people "
  "work, judge public claims and take part in community "
  "[nội dung].")
T("de140", "integrated", "body2", EALT, "b2s1",
  "Beyond that foundation, education should leave "
  "substantial room for personal ambition, since learners "
  "differ in strengths, interests and definitions of a "
  "worthwhile life.",
  "Ngoài nền tảng đó, giáo dục nên để lại không gian đáng "
  "kể cho tham vọng cá nhân, vì người học khác nhau về thế "
  "mạnh, sở thích và quan niệm về cuộc sống đáng giá.",
  "Tích hợp phía riêng: ngoài nền chung, không gian đáng "
  "kể cho tham vọng cá nhân",
  ["leave substantial room for personal ambition",
   "differ in strengths, interests and definitions of a "
   "worthwhile life"],
  "Beyond that [nội dung], education should leave "
  "substantial room for personal ambition, since learners "
  "differ in strengths, interests and definitions of a "
  "worthwhile [nội dung].")
T("de140", "integrated", "body2", EALT, "b2s2",
  "Choice within that room can increase motivation and let "
  "people develop specialised talents that central planners "
  "could not predict, without removing the shared core.",
  "Lựa chọn trong không gian đó có thể tăng động lực và "
  "giúp con người phát triển tài năng chuyên biệt mà nhà "
  "hoạch định trung tâm không thể dự đoán, mà không loại bỏ "
  "phần cốt lõi chung.",
  "Lựa chọn tăng động lực/tài năng chuyên biệt, không bỏ "
  "cốt lõi chung",
  ["develop specialised talents that central planners could "
   "not predict",
   "without removing the shared core"],
  "Choice within that [nội dung] can increase [nội dung] "
  "and let people develop specialised talents that central "
  "planners could not predict, without removing the shared "
  "core.")

# ================================================================
# 6. E minors 2026: list cues completed (all identical copies).
# ================================================================
R("de142", "view_a_stronger", "body1", "primary", "b1s2",
  words=["People in war zones, regions facing famine, and "
         "disaster areas",
         "far more severe suffering than those in developed "
         "countries"])
R("de142", "view_a_stronger", "body1", "alternative", "b1s2",
  words=["People in war zones, regions facing famine, and "
         "disaster areas",
         "far more severe suffering than those in developed "
         "countries"])
CALL("de8", "savings without constantly fearing sudden "
            "unemployment",
     "plan housing, family expenses and savings without "
     "constantly fearing sudden unemployment")
CALL("de46", "give people routines",
     "give people routines and roles that are often lost "
     "during unemployment")
CALL("de46", "colleagues give people routines",
     "colleagues give people routines and roles that are "
     "often lost during unemployment")
CALL("de103", "reduce barriers",
     "reduce barriers and uncertainty in cross-border trade")
CALL("de103", "allow firms to invest",
     "allow firms to invest and exchange goods across larger "
     "markets with lower transaction costs")
CALL("de66", "Understanding how policies",
     "Understanding how policies, borders and social "
     "attitudes developed")
CALL("de66", "differ across societies",
     "helps people explain why current conditions differ "
     "across societies")

# ================================================================
# 7. Scan: help + object + bare-infinitive complement.
# ================================================================
CALL("de28", "education must help young people function",
     "education must help young people function in the "
     "labour market")
CALL("de28", "must help young people function",
     "must help young people function in the labour market")
CALL("de41", "Temperature-controlled storage and transport "
             "help keep it",
     "Temperature-controlled storage and transport help keep "
     "it saleable until it reaches the shop")
CALL("de59", "help displaced workers move",
     "help displaced workers move into new roles")
CALL("de88", "helps people understand risks",
     "helps people understand risks and participate in "
     "civic decisions")
CALL("de140", "helping individuals pursue",
     "helping individuals pursue personal ambitions")
CALL("de140", "should give priority to helping individuals",
     "should give priority to helping individuals pursue "
     "personal ambitions")

# ================================================================
# 8. Scan: cue list-suffix deletion, hand-read true partial
#    lists completed to the full list (exact values below).
# ================================================================
CALL('de1', 'faster for communication', 'faster for communication, study and routine paperwork')  # de1/default/body1/editorial_2026_alternative/b1s1
CALL('de1', 'widens access to education', 'widens access to education, administration and public services')  # de1/positive/body2/primary/b2s1
CALL('de2', 'adolescent development by building visual communication', 'adolescent development by building visual communication, observation and creative problem-solving skills')  # de2/largely_agree/body2/primary/b2s1
CALL('de22', 'smaller households can give adults greater independence', 'smaller households can give adults greater independence, privacy and freedom to move for education or work')  # de22/negative/body1/primary/b1s1
CALL('de22', 'give adults greater independence', 'give adults greater independence, privacy and freedom to move for education or work')  # de22/negative/body1/editorial_2026_alternative/b1s1
CALL('de22', 'Smaller households can give adults greater independence', 'Smaller households can give adults greater independence, privacy and freedom to move for education or work')  # de22/positive/body2/primary/b2s1
CALL('de24', 'find attractive local activities', 'find attractive local activities, accommodation and transport')  # de24/view_a_stronger/body2/alternative/b2_six_a_detail
CALL('de31', 'check equipment', 'check equipment, distinguish urgent messages and relay instructions accurately under pressure')  # de31/integrated/body1/primary/b1_six_p_detail
CALL('de33', 'serious training can create adult-level pressure', 'serious training can create adult-level pressure, injury risk and a loss of enjoyment for some children')  # de33/positive/body1/primary/b1s1
CALL('de33', 'can create adult-level pressure', 'can create adult-level pressure, injury risk and a loss of enjoyment for some children')  # de33/positive/body1/editorial_2026_alternative/b1s1
CALL('de33', 'recreational players lose status', 'recreational players lose status, facilities and regular opportunities to play')  # de33/negative/conclusion/conclusion
CALL('de34', 'variable and require investment in grids', 'variable and require investment in grids, storage and backup capacity')  # de34/positive/body1/primary/b1s1
CALL('de34', 'requires investment in grids', 'requires investment in grids, storage and backup capacity')  # de34/negative/body2/primary/b2s1
CALL('de42', 'birth records', 'birth records, military records and local newspapers')  # de42/default/body1/editorial_2026_alternative/b1_six_a_detail
CALL('de44', 'rely more on need', 'rely more on need, price and past experience than on advertising')  # de44/largely_agree/body2/primary/b2s1
CALL('de46', 'also provide daily structure', 'also provide daily structure, social contact and a sense of purpose')  # de46/completely_disagree/body2/primary/b2s1
CALL('de46', 'can also provide daily structure', 'can also provide daily structure, social contact and a sense of purpose')  # de46/completely_disagree/body2/alternative/b2s1
CALL('de56', 'services depend on communication', 'services depend on communication, interpretation and understanding human behaviour')  # de56/completely_disagree/body2/primary/b2s2
CALL('de56', 'depend on communication', 'depend on communication, interpretation and understanding human behaviour')  # de56/completely_disagree/body2/alternative/b2s2
CALL('de58', 'stored electronically offers greater accessibility', 'stored electronically offers greater accessibility, portability and lower distribution costs')  # de58/view_a_stronger/conclusion/conclusion
CALL('de64', 'children differ in workload', 'children differ in workload, health and educational needs')  # de64/largely_agree/body1/primary/b1s1
CALL('de64', 'differ in workload', 'differ in workload, health and educational needs')  # de64/largely_agree/body1/editorial_2026_alternative/b1s1
CALL('de64', 'exercise supports health', 'exercise supports health, concentration and emotional regulation')  # de64/largely_agree/body2/primary/b2s1
CALL('de64', 'supports health', 'supports health, concentration and emotional regulation')  # de64/largely_agree/body2/editorial_2026_alternative/b2s1
CALL('de69', 'affect large budgets', 'affect large budgets, many employees and the survival of an organisation')  # de69/largely_agree/body2/primary/b2s1
CALL('de72', 'Regular collaboration creates repeated opportunities for trust', 'Regular collaboration creates repeated opportunities for trust, friendship and mutual support to develop naturally')  # de72/integrated/body1/primary/b1s2
CALL('de72', 'creates repeated opportunities for trust', 'creates repeated opportunities for trust, friendship and mutual support to develop naturally')  # de72/integrated/body1/editorial_2026_alternative/b1s2
CALL('de74', 'identify drivers whose knowledge', 'identify drivers whose knowledge, eyesight or practical skills have deteriorated')  # de74/largely_disagree/body1/primary/b1s1
CALL('de75', 'unpick the seam', 'unpick the seam, check the measurements and try again on the same garment')  # de75/integrated/body1/primary/b1_six_p_detail
CALL('de79', 'fatigue damages health', 'fatigue damages health, family life and safety')  # de79/default/body1/primary/b1s2
CALL('de92', 'fewer chances to notice how evidence', 'fewer chances to notice how evidence, objections and conclusions relate within one text')  # de92/largely_agree/body2/primary/b2_six_p_detail
CALL('de92', 'reward speed', 'reward speed, abbreviation and fragmented attention')  # de92/largely_agree/body2/editorial_2026_alternative/b2s1
CALL('de93', 'digital storage makes services faster', 'digital storage makes services faster, easier to verify and better able to correct errors')  # de93/advantages_outweigh/intro/intro2
CALL('de94', 'engaging presentation is itself part of what makes visitors come', 'engaging presentation is itself part of what makes visitors come, stay and return')  # de94/integrated/intro/intro2
CALL('de102', 'free to play', 'free to play, train and stay active')  # de102/largely_agree/body2/primary/b2_six_p_result
CALL('de106', 'restore access', 'restore access, support local scholarship and acknowledge historical injustice')  # de106/largely_agree/body2/primary/b2s2
CALL('de111', 'demand for travel', 'demand for travel, goods and rapid delivery')  # de111/view_b_stronger/intro/intro2
CALL('de114', 'clear rules', 'clear rules, equal access to essential services and strong public oversight')  # de114/default/body2/primary/b2s1
CALL('de115', 'compare flights', 'compare flights, local transport and accommodation before making any bookings')  # de115/default/body1/primary/b1_six_p_branch
CALL('de115', 'locally owned accommodation', 'locally owned accommodation, meals and transport')  # de115/default/body2/primary/b2_six_p_branch
CALL('de116', 'legitimate needs for financial security', 'legitimate needs for financial security, personal freedom and support for dependants')  # de116/largely_agree/body1/primary/b1s1
CALL('de119', 'specialised services', 'specialised services, universities and large consumer markets')  # de119/negative/body1/primary/b1s1
CALL('de121', 'sustained reading develops comprehension', 'sustained reading develops comprehension, vocabulary and the ability to follow complex arguments')  # de121/largely_disagree/body2/primary/b2s1
CALL('de121', 'mark the earlier claim', 'mark the earlier claim, reread the examples and check what the author concludes at the end')  # de121/largely_disagree/body2/primary/b2_six_p_detail
CALL('de121', 'develops comprehension', 'develops comprehension, vocabulary and the ability to follow complex arguments')  # de121/largely_disagree/body2/editorial_2026_alternative/b2s1
CALL('de122', 'encourages firms to improve reusability', 'encourages firms to improve reusability, safety and cost efficiency')  # de122/negative/body1/primary/b1s2
CALL('de129', 'spread the same products', 'spread the same products, architecture and consumer habits')  # de129/default/body1/primary/b1s1
CALL('de130', 'communicate emotions', 'communicate emotions, values and cultural meaning in different ways')  # de130/default/intro/intro2
CALL('de132', 'drives fossil-fuel use', 'drives fossil-fuel use, extraction and land conversion')  # de132/view_a_stronger/body1/primary/b1s1
CALL('de133', 'expose audiences to different societies', 'expose audiences to different societies, ideas and production styles')  # de133/integrated/body1/primary/b1s1
CALL('de133', 'still necessary to preserve local representation', 'still necessary to preserve local representation, skills and cultural continuity')  # de133/integrated/conclusion/conclusion
CALL('de140', 'allocate tasks', 'allocate tasks, explain disagreements and deliver work that the whole group can use')  # de140/integrated/body1/primary/b1_six_p_branch
CALL('de143', 'inadequate supply raises rents', 'inadequate supply raises rents, overcrowding and homelessness')  # de143/largely_agree/body1/primary/b1s1
CALL('de145', 'immediate pressure on housing', 'immediate pressure on housing, transport and essential public services')  # de145/default/body1/primary/b1s1
CALL('de148', 'informs consumers', 'informs consumers, supports competition and promotes genuinely useful products')  # de148/largely_disagree/body2/primary/b2s1
CALL('de149', 'creates congestion', 'creates congestion, air pollution and large demands for road and parking space')  # de149/default/body1/editorial_2026_alternative/b1s1
C("de58", "integrated", "conclusion", None, "conclusion",
  "sustained reading",
  "sustained reading, preservation and some readers' needs")
C("de151", "view_a_stronger", "body2", "alternative", "b2s2",
  "including minor offenders",
  "prevents further crimes during the sentence and provides "
  "justice to victims")
CALL("de29", "Confirmed contact would transform knowledge "
             "about life",
     "Confirmed contact would transform knowledge about life, "
     "intelligence and the place of humanity in the universe")
CALL("de29", "would transform knowledge about life",
     "would transform knowledge about life, intelligence and "
     "the place of humanity in the universe")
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
    print("round36_hand2026: FAILED checks")
    for b in bad + missing:
        print(" ", b)
    sys.exit(1)
for fn in FILES:
    if not DRY:
        (ROOT / fn).write_text(
            json.dumps(DATA[fn], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")
print(f"round36_hand2026: {len(changes)} field changes"
      + (" (dry-run)" if DRY else ""))
for c in changes:
    print(" ", c)
