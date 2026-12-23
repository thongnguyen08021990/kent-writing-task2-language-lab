#!/usr/bin/env python3
"""Round-34 HAND-EDIT fixes, source-2026 + handwriting only.

Owner order (2026-12-21/22): rules scan for candidates only; final
content is hand-written per record.  This script contains NO
generation/regeneration logic: every replacement below is an exact,
hand-written value for one named record path, applied verbatim.
Owns ONLY 2026.json + handwriting.json (+ this script).  No overlay
(academic-v2.json), 2025.json, JS, check.js, docs, commit/push:
the integrator syncs overlay slots from the paths printed here.
IDs/slot names preserved.  Idempotent: set-by-slot / exact cue
replacement; run twice, second run 0 changes.  Every replacement
cue is a verbatim word-boundary subspan of its own (possibly
hand-rewritten) sentence; asserted at the end for changed records.

Scope (round28 B/E + corpus candidate scan, hand-reviewed):
1. Blocking de16 So-sanh title/idea (no comparison) -> Co che,
   plus its subjectless/mid-list cues and slash VI (all copies).
2. Blocking de98 adapt-global-dishes cue drops to-local-tastes,
   plus fragment/relative-clause cues (all copies).
3. Corpus scan candidates (make NP more/less ADJ and make NP ADJ,
   adapt/combine/draw and obligatory verb+prep complements, cue
   ending in a modifier before its head noun, wrong-function
   titles): hand-reviewed; true positives hand-fixed below,
   false positives (complete NP cues, noun uses of the verb,
   optional adjuncts, implicit-contrast So sanh) left unchanged.
4. B minors: de40 three-stance priority differentiation,
   de87 binding-withholding vs standards-disclosure, de99
   unhedged concession opener, de11/de64 route labels.
5. E minors 2026 #17/#18/#20/#22/#23/#24 (all copies of each
   defective cue) and guided handwriting weak/duplicate cues.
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
changes = []
missing = []
touched = []  # (path, record) for verbatim cue assertion
DRY = "--dry-run" in sys.argv


def _set(path, rec, field, new):
    if rec.get(field) != new:
        rec[field] = new
        changes.append(f"{path} [{field}]")


def _rec(de, st, sec, rt, slot):
    sv = D[de]["stances"][st]
    if rt is None:
        return (f"2026.json/{de}/stances/{st}/{sec}/{slot}",
                sv[sec][slot])
    return (f"2026.json/{de}/stances/{st}/{sec}/{rt}/{slot}",
            sv[sec][rt][slot])


def R(de, st, sec, rt, slot, **fields):
    """Hand-written field values for one exact record."""
    path, r = _rec(de, st, sec, rt, slot)
    for f, v in fields.items():
        _set(path, r, f, list(v) if f == "words" else v)
    touched.append((path, r))


def C(de, st, sec, rt, slot, old, new):
    """One hand-written cue replacement at one exact path."""
    path, r = _rec(de, st, sec, rt, slot)
    words = list(r["words"])
    if old in words:
        words[words.index(old)] = new
        _set(path, r, "words", words)
    elif new not in words:
        # Final integrator: an intermediate cue from an earlier
        # integrator iteration (a word-boundary prefix of the
        # final hand cue) is replaced by the final cue, so cue
        # revisions stay idempotent on the synced tree.
        interim = [w for w in words
                   if new.startswith(w + " ")]
        if len(interim) == 1:
            words[words.index(interim[0])] = new
            _set(path, r, "words", words)
        else:
            missing.append(f"{path} cue {old!r} -> {new!r}")
    touched.append((path, r))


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


# ================================================================
# 1. BLOCKING de16: branch is a mechanism/example, not So sanh.
#    Same record copied in largely_disagree body2; fix both.
# ================================================================
for st, sec, slot in [("largely_agree", "body1", "b1_six_a_branch"),
                      ("largely_disagree", "body2", "b2_six_a_branch")]:
    R("de16", st, sec, "editorial_2026_alternative", slot,
      title="Cơ chế",
      idea="Cơ chế: Chương trình giáo dục giúp trẻ hiểu từ mới "
           "qua bối cảnh một câu chuyện rõ ràng (ý chính)")
for st, sec, s1, s2, res in [
        ("largely_agree", "body1", "b1s1", "b1s2", "b1_six_a_result"),
        ("largely_disagree", "body2", "b2s1", "b2s2", "b2_six_a_result")]:
    for rt in ["primary", "editorial_2026_alternative"]:
        # mid-list cue completed to the full list
        C("de16", st, sec, rt, s2, "expose children to language",
          "expose children to language, science and stories")
    # slash VI for "the medium itself" rewritten plainly
    vi = ("Phải thừa nhận rằng truyền hình và trò chơi không tự thân "
          "gây hại vì nội dung, thời lượng và bối cảnh quan trọng "
          "hơn bản thân phương tiện đó." if st == "largely_agree" else
          "Truyền hình và trò chơi không tự thân gây hại vì nội dung, "
          "thời lượng và bối cảnh quan trọng hơn bản thân phương "
          "tiện đó.")
    idea = ("Nhượng bộ: nội dung, thời lượng và bối cảnh quan trọng "
            "hơn bản thân phương tiện" if st == "largely_agree" else
            "Thân chính: nội dung, thời lượng và bối cảnh quan trọng "
            "hơn bản thân phương tiện")
    for rt in ["primary", "editorial_2026_alternative"]:
        R("de16", st, sec, rt, s1, vi=vi, idea=idea)
    # subjectless / dropped-complement result cues completed
    C("de16", st, sec, "editorial_2026_alternative", res,
      "Retelling the story", "Retelling the story in new sentences")
    C("de16", st, sec, "editorial_2026_alternative", res,
      "switched off", "after it is switched off")

# ================================================================
# 2. BLOCKING de98: adapt cue drops to-local-tastes; fragment and
#    relative-clause cues in the same alt route (all copies).
# ================================================================
for rt in ["primary", "editorial_2026_alternative"]:
    C("de98", "largely_disagree", "body2", rt, "b2s1",
      "adapt global dishes", "adapt global dishes to local tastes")
for st, sec, br, de_ in [
        ("largely_agree", "body1", "b1_six_a_branch", "b1_six_a_detail"),
        ("largely_disagree", "body2", "b2_six_a_branch",
         "b2_six_a_detail")]:
    C("de98", st, sec, "editorial_2026_alternative", br,
      "adapt an international sandwich",
      "adapt an international sandwich to include a sauce")
    C("de98", st, sec, "editorial_2026_alternative", br,
      "made with ingredients",
      "ingredients commonly used in local cooking")
    C("de98", st, sec, "editorial_2026_alternative", de_,
      "recognise the flavours", "recognise the flavours they enjoy at home")

# ================================================================
# 4a. B minor de40: genuine priority differentiation.
#     integrated = two substantial pillars, broadly even share;
#     view_a = public provision dominant, private top-up only;
#     view_b = private saving dominant, minimal public floor only.
#     Bodies (swapped routes) untouched.
# ================================================================
R("de40", "integrated", "intro", None, "intro2",
  en="Retirement income should rest on two substantial pillars: a "
     "public pension that covers essential living costs for "
     "everyone, and personal or occupational savings that provide "
     "a comparable share of income for those able to save.",
  vi="Thu nhập hưu trí nên dựa trên hai trụ cột đáng kể: lương hưu "
     "công trang trải chi phí sinh hoạt thiết yếu cho mọi người, và "
     "tiết kiệm cá nhân hoặc qua nơi làm việc cung cấp phần thu "
     "nhập tương đương cho những người có khả năng tiết kiệm.",
  idea="Lập trường của bài: hai trụ cột tương đương, lương hưu công "
       "trang trải thiết yếu và tiết kiệm cá nhân cung cấp phần "
       "thu nhập tương đương",
  words=["two substantial pillars", "covers essential living costs"],
  structure="Retirement income should rest on two substantial "
            "[nội dung]: a public pension that covers essential "
            "living costs for everyone, and personal or occupational "
            "savings that provide a comparable share of income for "
            "those able to save.")
R("de40", "integrated", "conclusion", None, "conclusion",
  en="Overall, the fairest system shares responsibility broadly "
     "evenly: the state guarantees essential costs through a "
     "public pension, while personal and occupational savings "
     "supply a substantial second pillar rather than a small "
     "top-up.",
  vi="Nhìn chung, hệ thống công bằng nhất chia sẻ trách nhiệm khá "
     "đều: nhà nước bảo đảm chi phí thiết yếu bằng lương hưu công, "
     "còn tiết kiệm cá nhân và qua nơi làm việc tạo trụ cột thứ hai "
     "đáng kể chứ không chỉ là khoản bổ sung nhỏ.",
  idea="Khép lập luận: chia sẻ trách nhiệm khá đều giữa lương hưu "
       "công cho chi phí thiết yếu và tiết kiệm cá nhân như trụ "
       "cột thứ hai đáng kể",
  words=["shares responsibility broadly evenly",
         "substantial second pillar"],
  structure="Overall, the fairest system shares responsibility "
            "broadly evenly: the state guarantees essential costs "
            "through a public [nội dung], while personal and "
            "occupational savings supply a substantial second "
            "[nội dung] rather than a small top-up.")
R("de40", "view_a_stronger", "intro", None, "intro2",
  en="Although private saving can add a top-up for extras, I "
     "believe public provision should carry the main responsibility "
     "for retirement income, because many people cannot accumulate "
     "enough during working life and should not depend on their "
     "own savings for essentials.",
  vi="Mặc dù tiết kiệm cá nhân có thể bổ sung cho các khoản ngoài "
     "thiết yếu, tôi cho rằng hỗ trợ công nên gánh trách nhiệm "
     "chính về thu nhập hưu trí, vì nhiều người không tích lũy đủ "
     "trong thời gian làm việc và không nên phải dựa vào tiết kiệm "
     "của mình cho nhu cầu thiết yếu.",
  idea="Lập trường của bài: hỗ trợ công gánh trách nhiệm chính, "
       "tiết kiệm cá nhân chỉ bổ sung cho khoản ngoài thiết yếu",
  words=["carry the main responsibility",
         "depend on their own savings for essentials"],
  structure="Although private saving can add a top-up for extras, "
            "I believe public provision should carry the main "
            "responsibility for retirement [nội dung], because many "
            "people cannot accumulate enough during working life "
            "and should not depend on their own savings for "
            "essentials.")
R("de40", "view_a_stronger", "conclusion", None, "conclusion",
  en="Public support should therefore provide the main retirement "
     "income, covering essentials for everyone; private saving "
     "should remain an optional top-up for additional comfort, "
     "not a condition of basic security.",
  vi="Vì vậy, hỗ trợ công nên cung cấp thu nhập hưu trí chính, "
     "trang trải nhu cầu thiết yếu cho mọi người; tiết kiệm cá nhân "
     "chỉ nên là khoản bổ sung tùy chọn cho sự thoải mái thêm, "
     "không phải điều kiện của an sinh cơ bản.",
  idea="Khép lập luận: hỗ trợ công là thu nhập hưu trí chính cho "
       "thiết yếu, tiết kiệm cá nhân chỉ là bổ sung tùy chọn",
  words=["provide the main retirement income", "optional top-up"],
  structure="Public support should therefore provide the main "
            "retirement [nội dung], covering essentials for "
            "everyone; private saving should remain an optional "
            "top-up for additional comfort, not a condition of "
            "basic security.")
R("de40", "view_b_stronger", "intro", None, "intro2",
  en="Although the state should keep a minimal floor against "
     "poverty in old age, I believe individuals should carry the "
     "main responsibility by saving for their own retirement, "
     "because they know the standard of living they want and can "
     "plan for it during working life.",
  vi="Mặc dù nhà nước nên giữ mức sàn tối thiểu chống nghèo ở tuổi "
     "già, tôi cho rằng cá nhân nên gánh trách nhiệm chính bằng "
     "cách tự tiết kiệm cho tuổi hưu, vì họ biết mức sống mình "
     "mong muốn và có thể lên kế hoạch cho mức sống đó trong thời "
     "gian làm việc.",
  idea="Lập trường của bài: cá nhân gánh trách nhiệm chính bằng "
       "tiết kiệm, nhà nước chỉ giữ mức sàn tối thiểu chống nghèo",
  words=["minimal floor against poverty",
         "carry the main responsibility"],
  # Final integrator: structure must mask content phrases, not
  # repeat the EN verbatim (formulaVerbatim/structureNoPlaceholder
  # guards); masked runs avoid -ing/-ed/comparative heads.
  structure="Although the state should keep a [nội dung] "
            "against poverty in old age, I believe individuals "
            "should carry the [nội dung] by saving for "
            "their own retirement, because they know the "
            "[nội dung] of living they want and can plan for it "
            "during working life.")
R("de40", "view_b_stronger", "conclusion", None, "conclusion",
  en="A minimal public floor should prevent poverty, but it should "
     "not replace personal provision: individuals should save "
     "during working life to fund most of the retirement income "
     "and standard of living they want.",
  vi="Mức sàn công tối thiểu nên ngăn nghèo, nhưng không nên thay "
     "thế chuẩn bị cá nhân: cá nhân nên tiết kiệm trong thời gian "
     "làm việc để trang trải phần lớn thu nhập hưu trí và mức "
     "sống mình mong muốn.",
  idea="Khép lập luận: mức sàn công tối thiểu chỉ ngăn nghèo, cá "
       "nhân tiết kiệm trang trải phần lớn thu nhập hưu trí",
  words=["minimal public floor should prevent poverty",
         "fund most of the retirement income"],
  structure="A minimal public floor should prevent poverty, but it "
            "should not replace personal [nội dung]: individuals "
            "should save during working life to fund most of the "
            "retirement income and standard of living they want.")

# ================================================================
# 4b. B minor de87: binding withholding rule (agree) vs
#     standards-based disclosure with safeguards (disagree),
#     intro/conclusion/body1 opener, both body1 routes.
# ================================================================
R("de87", "largely_agree", "intro", None, "intro2",
  en="I largely agree that detailed reporting of crimes should be "
     "limited by a binding general rule: newspapers and television "
     "must withhold victim-identifying details and unverified "
     "allegations by default, even when an editor believes "
     "publication would attract readers, and may report only "
     "non-identifying facts that serve a clear public interest.",
  vi="Tôi phần lớn đồng ý rằng đưa tin chi tiết về tội phạm nên bị "
     "giới hạn bằng một quy tắc chung có tính ràng buộc: báo và "
     "truyền hình mặc định phải giữ lại chi tiết làm lộ danh tính "
     "nạn nhân và cáo buộc chưa kiểm chứng, ngay cả khi biên tập "
     "viên tin rằng đăng tin sẽ thu hút độc giả, và chỉ được đưa "
     "thông tin không làm lộ danh tính mà phục vụ lợi ích công "
     "chúng rõ ràng.",
  idea="Lập trường của bài: quy tắc ràng buộc mặc định giữ lại chi "
       "tiết lộ danh tính và cáo buộc chưa kiểm chứng, chỉ đăng "
       "thông tin không lộ danh tính vì lợi ích công chúng",
  words=["binding general rule", "withhold victim-identifying details"],
  structure="I largely agree that detailed reporting of crimes "
            "should be limited by a binding general [nội dung]: "
            "newspapers and television must withhold "
            "victim-identifying details and unverified allegations "
            "by default, even when an editor believes publication "
            "would attract readers, and may report only "
            "non-identifying facts that serve a clear public "
            "interest.")
R("de87", "largely_agree", "conclusion", None, "conclusion",
  en="I largely agree that detailed reporting of crimes in "
     "newspapers and on TV should be limited by a binding general "
     "rule withholding victim-identifying details and unverified "
     "allegations by default. Only non-identifying reporting that "
     "establishes a public-interest pattern or alerts people to a "
     "risk should remain possible.",
  vi="Tôi phần lớn đồng ý rằng đưa tin chi tiết về tội phạm trên "
     "báo và truyền hình nên bị giới hạn bằng một quy tắc chung có "
     "tính ràng buộc, mặc định giữ lại chi tiết làm lộ danh tính "
     "nạn nhân và cáo buộc chưa kiểm chứng. Chỉ việc đưa tin không "
     "làm lộ danh tính, làm rõ một xu hướng vì lợi ích công chúng "
     "hoặc cảnh báo nguy cơ, mới nên được thực hiện.",
  idea="Khép lập luận: quy tắc ràng buộc mặc định giữ lại chi tiết "
       "lộ danh tính và cáo buộc chưa kiểm chứng, ngoại lệ hẹp cho "
       "tin không lộ danh tính vì lợi ích công chúng",
  words=["binding general rule", "withholding victim-identifying details"],
  structure="I largely agree that detailed reporting of crimes in "
            "newspapers and on TV should be limited by a binding "
            "general [nội dung] withholding victim-identifying "
            "details and unverified allegations by default. Only "
            "non-identifying reporting that establishes a "
            "public-interest pattern or alerts people to a risk "
            "should remain possible.")
R("de87", "largely_disagree", "intro", None, "intro2",
  en="I largely disagree that detailed reporting of crimes in "
     "newspapers and on TV should be limited. Editors should be "
     "free to publish detailed verified facts, including methods "
     "and context, under accuracy and privacy safeguards: victims "
     "anonymised, unverified claims clearly labelled and kept out "
     "of headlines, and those accused given a chance to respond.",
  vi="Tôi phần lớn không đồng ý rằng đưa tin chi tiết về tội phạm "
     "trên báo và truyền hình nên bị giới hạn. Biên tập viên nên "
     "được tự do đăng thông tin chi tiết đã kiểm chứng, gồm cả thủ "
     "đoạn và bối cảnh, với các biện pháp bảo đảm chính xác và "
     "riêng tư: ẩn danh nạn nhân, ghi rõ cáo buộc chưa kiểm chứng "
     "và không đưa vào tiêu đề, và cho người bị cáo buộc cơ hội "
     "phản hồi.",
  idea="Lập trường của bài: không giới hạn chung, được đăng chi "
       "tiết đã kiểm chứng với biện pháp bảo đảm ẩn danh nạn nhân, "
       "ghi rõ cáo buộc chưa kiểm chứng, quyền phản hồi",
  words=["publish detailed verified facts",
         "accuracy and privacy safeguards"],
  structure="I largely disagree that detailed reporting of crimes "
            "in newspapers and on TV should be limited. Editors "
            "should be free to publish detailed verified facts, "
            "including methods and context, under accuracy and "
            "privacy [nội dung]: victims anonymised, unverified "
            "claims clearly labelled and kept out of headlines, "
            "and those accused given a chance to respond.")
R("de87", "largely_disagree", "conclusion", None, "conclusion",
  en="I largely disagree that detailed reporting of crimes in "
     "newspapers and on TV should be limited. Standards-based "
     "disclosure with safeguards can protect victims and restrain "
     "unverified allegations while still publishing the detail "
     "that holds institutions to account and alerts people to a "
     "risk.",
  vi="Tôi phần lớn không đồng ý rằng đưa tin chi tiết về tội phạm "
     "trên báo và truyền hình nên bị giới hạn. Việc công bố theo "
     "chuẩn mực kèm biện pháp bảo đảm có thể bảo vệ nạn nhân và "
     "kiềm chế cáo buộc chưa kiểm chứng mà vẫn đăng chi tiết buộc "
     "các tổ chức chịu trách nhiệm và cảnh báo nguy cơ cho mọi "
     "người.",
  idea="Khép lập luận: công bố theo chuẩn mực kèm biện pháp bảo "
       "đảm bảo vệ nạn nhân mà vẫn đăng chi tiết phục vụ giám sát "
       "và cảnh báo nguy cơ",
  words=["Standards-based disclosure with safeguards",
         "holds institutions to account"],
  structure="I largely disagree that detailed reporting of "
            "[nội dung] in newspapers and on TV should be "
            "limited. Standards-based disclosure with safeguards "
            "can protect victims and restrain unverified "
            "[nội dung] while still publishing the detail that "
            "holds institutions to account and alerts people to "
            "a risk.")
for rt in ["primary", "editorial_2026_alternative"]:
    R("de87", "largely_agree", "body1", rt, "b1s1",
      en="Admittedly, a withholding rule must not become a blanket "
         "ban on scrutiny, because public examination of crime and "
         "policing is important for accountability.",
      vi="Phải thừa nhận rằng quy tắc giữ lại thông tin không được "
         "trở thành lệnh cấm giám sát toàn diện, vì việc công chúng "
         "xem xét tội phạm và hoạt động cảnh sát quan trọng cho "
         "trách nhiệm giải trình.",
      idea="Nhượng bộ: quy tắc giữ lại thông tin không được cấm "
           "toàn diện việc giám sát tội phạm và cảnh sát",
      words=["blanket ban on scrutiny", "important for accountability"],
      structure="Admittedly, a withholding rule must not become a "
                "blanket ban on [nội dung], because public "
                "examination of crime and policing is important "
                "for accountability.")
    R("de87", "largely_disagree", "body1", rt, "b1s1",
      en="Admittedly, graphic details about how a crime was "
         "committed can harm victims or prejudice trials, but "
         "safeguards can govern disclosure without withholding the "
         "detail itself: victims can be anonymised, unverified "
         "claims labelled, and those accused given a chance to "
         "respond.",
      vi="Phải thừa nhận rằng chi tiết rùng rợn về cách gây án có "
         "thể làm hại nạn nhân hoặc gây định kiến cho phiên tòa, "
         "nhưng các biện pháp bảo đảm có thể chi phối việc công bố "
         "mà không giữ lại chính chi tiết đó: ẩn danh nạn nhân, ghi "
         "rõ cáo buộc chưa kiểm chứng và cho người bị cáo buộc cơ "
         "hội phản hồi.",
      idea="Nhượng bộ: chi tiết rùng rợn có thể gây hại, nhưng biện "
           "pháp bảo đảm chi phối công bố mà không giữ lại chi tiết",
      words=["safeguards can govern disclosure",
             "without withholding the detail itself"],
      structure="Admittedly, graphic [nội dung] about how a "
                "crime was committed can harm [nội dung] or "
                "prejudice trials, but safeguards can govern "
                "disclosure without withholding the detail "
                "itself: victims can be anonymised, unverified "
                "claims labelled, and those accused given a "
                "chance to respond.")

# 4c. B minor de99: hedged concession opener, both body1 routes.
for rt, words in [("primary", ["consumer goods",
                               "other buyers as examples"]),
                  ("alternative", ["use other buyers as examples"])]:
    R("de99", "largely_disagree", "body1", rt, "b1s1",
      en="Admittedly, fashion and consumer goods show how people "
         "sometimes use other buyers as examples when making "
         "choices.",
      vi="Phải thừa nhận rằng thời trang và hàng tiêu dùng cho thấy "
         "đôi khi người ta dùng lựa chọn của người mua khác làm ví "
         "dụ khi quyết định.",
      idea="Nhượng bộ: đôi khi người mua dùng người mua khác làm "
           "ví dụ khi quyết định",
      words=words, title="Luận điểm chính (nhượng bộ)",
      structure="Admittedly, fashion and [nội dung] show how "
                "people sometimes use other buyers as examples "
                "when making [nội dung].")

# 4d. B minors de11/de64: complete route-label gists.
L("de11", "largely_disagree", "body1", "primary",
  "Chính — người học lớn hơn có thể dừng bài giảng, thử giải một "
  "bài rồi quay lại phần giải thích liên quan và tự điều chỉnh "
  "tốc độ học")
for st, sec in [("largely_agree", "body2"), ("largely_disagree", "body1")]:
    L("de64", st, sec, "primary",
      "Chính — học sinh mệt cuối buổi học dài lặp lại bài mà không "
      "nhận ra lỗi đã mắc, nên thay phần kém hiệu quả nhất bằng "
      "đi bộ nhanh")

# ================================================================
# 5a. E minors 2026 (all copies of each defective cue).
# #17 de24 trivial/fragment/weak cues + VI event spending.
# ================================================================
for st, sec, s2, br, res in [
        ("view_a_stronger", "body1", "b1s2", "b1_six_a_branch",
         "b1_six_a_result"),
        ("view_b_stronger", "body2", "b2s2", "b2_six_a_branch",
         "b2_six_a_result"),
        ("integrated", "body2", "b2s2", "b2_six_a_branch",
         "b2_six_a_result")]:
    C("de24", st, sec, "alternative", s2, "the event",
      "pay for venues, security and transport")
    C("de24", st, sec, "alternative", br,
      "spectators arriving during a major event",
      "overstate the additional tourism")
    C("de24", st, sec, "alternative", res, "total income",
      "increase total income by the amount advertised")
    R("de24", st, sec, "alternative", res,
      vi="Vì vậy, một phần chi tiêu gắn với sự kiện có thể thay "
         "thế doanh thu du lịch thông thường thay vì làm tổng thu "
         "tăng đúng bằng con số được công bố.",
      idea="Hệ quả: chi tiêu gắn với sự kiện có thể thay thế doanh "
           "thu du lịch thông thường thay vì làm tổng thu tăng đúng "
           "bằng con số được công bố")

# #18 de90 PP/dropped-raise/weak cues; idea drops treatment.
for st, sec, s2, br, de_, res in [
        ("largely_disagree", "body1", "b1s2", "b1_six_a_branch",
         "b1_six_a_detail", "b1_six_a_result"),
        ("largely_agree", "body2", "b2s2", "b2_six_a_branch",
         "b2_six_a_detail", "b2_six_a_result")]:
    R("de90", st, sec, "editorial_2026_alternative", s2,
      idea="Quy tắc trung thực, xung đột, trách nhiệm và cách đối "
           "xử với người khác giữ lớp an toàn, hiệu quả")
    C("de90", st, sec, "editorial_2026_alternative", br,
      "outside school", "agree on who does each task")
    C("de90", st, sec, "editorial_2026_alternative", de_,
      "a concern about being left out",
      "raise a concern about being left out")
    C("de90", st, sec, "editorial_2026_alternative", res,
      "common result", "working towards a common result")

# #20 de71 VI repay adds "full"; weak cues; idea concession tag.
for st, sec, s1, s2, br, res in [
        ("advantages_outweigh", "body1", "b1s1", "b1s2",
         "b1_six_a_branch", "b1_six_a_result"),
        ("disadvantages_outweigh", "body2", "b2s1", "b2s2",
         "b2_six_a_branch", "b2_six_a_result")]:
    R("de71", st, sec, "editorial_2026_alternative", s1,
      idea="Luận điểm chính (nhượng bộ): Phải thừa nhận rằng việc "
           "dễ tiếp cận tín dụng có thể dẫn đến nợ kéo dài và chi "
           "phí lãi cao khi người vay chi tiêu vượt quá khả năng "
           "hoàn trả (ý chính)")
    C("de71", st, sec, "editorial_2026_alternative", s2,
      "additional income", "treat available credit as additional income")
    C("de71", st, sec, "editorial_2026_alternative", br,
      "working hours", "working hours are suddenly reduced")
    R("de71", st, sec, "editorial_2026_alternative", br,
      vi="Ngay cả người dùng thẻ dự định trả một khoản mua cũng có "
         "thể mất khả năng đó nếu số giờ làm đột ngột bị giảm.",
      idea="Cơ chế: Ngay cả người dùng thẻ dự định trả một khoản "
           "mua cũng có thể mất khả năng đó nếu số giờ làm đột ngột "
           "bị giảm (ý chính)")
    C("de71", st, sec, "editorial_2026_alternative", res,
      "immediate need", "long after the immediate need has passed")
    L("de71", st, sec, "editorial_2026_alternative",
      "Thay thế — ngay cả người dùng thẻ dự định trả một khoản mua "
      "cũng có thể mất khả năng đó nếu số giờ làm đột ngột bị giảm")

# #22 de25 cues drop defining relative clauses; weak NP cue.
for st, sec, br, res in [
        ("largely_agree", "body2", "b2_six_a_branch", "b2_six_a_result"),
        ("largely_disagree", "body1", "b1_six_a_branch",
         "b1_six_a_result")]:
    C("de25", st, sec, "editorial_2026_alternative", br,
      "vegetarian meals", "switch to vegetarian meals")
    C("de25", st, sec, "editorial_2026_alternative", br,
      "affect the quantities",
      "affect the quantities that shops and caterers order")
    C("de25", st, sec, "editorial_2026_alternative", res,
      "reduce the demand",
      "reduce the demand on which suppliers base later production "
      "decisions")
    C("de25", st, sec, "editorial_2026_alternative", res,
      "later production decisions", "Repeated changes in such orders")

# #23 de29 fragment cues; VI artificial.
for st, sec, s2, br, de_, res in [
        ("view_b_stronger", "body2", "b2s2", "b2_six_i_branch",
         "b2_six_i_detail", "b2_six_i_result"),
        ("view_a_stronger", "body1", "b1s2", "b1_six_i_branch",
         "b1_six_i_detail", "b1_six_i_result"),
        ("integrated", "body2", "b2s2", "b2_six_i_branch",
         "b2_six_i_detail", "b2_six_i_result")]:
    C("de29", st, sec, "illustrate", br, "include information",
      "include information intended to help a distant recipient")
    C("de29", st, sec, "illustrate", res, "assist identification",
      "details that assist identification")
    R("de29", st, sec, "illustrate", de_,
      vi="Thông tin đó có thể giúp hồi đáp dễ hơn, nhưng cũng có "
         "thể tiết lộ nhiều hơn mức cần thiết để cho thấy thông "
         "điệp là nhân tạo.",
      idea="Cụ thể hóa: Thông tin đó có thể giúp hồi đáp dễ hơn, "
           "nhưng cũng có thể tiết lộ nhiều hơn mức cần thiết để "
           "cho thấy thông điệp là nhân tạo")
for st, sec in [("integrated", "body2"), ("view_a_stronger", "body1"),
                ("view_b_stronger", "body2")]:
    for rt in ["primary", "illustrate", "illustrate_and_evaluate"]:
        C("de29", st, sec, rt,
          "b1s2" if sec == "body1" else "b2s2",
          "location without any guarantee",
          "reveal information about our location")

# #24 de79 weak/mid-list cues.
C("de79", "default", "body2", "editorial_2026_alternative", "b2s2",
  "limits encourage firms to plan staffing",
  "plan staffing and productivity")
C("de79", "default", "body2", "editorial_2026_alternative",
  "b2_six_a_detail", "closing tasks",
  "until the closing tasks are finished")
C("de79", "default", "body2", "editorial_2026_alternative",
  "b2_six_a_result", "paid shift",
  "move closing duties to a paid shift")

# ================================================================
# 5b. Guided handwriting weak/duplicate cues (IDs/structure kept).
# ================================================================
HC("positive", "intro2", "mainly positive",
   "see this shift as mainly positive")
HC("positive", "b2s1", "mainly positive", "shift is mainly positive")
HC("positive", "b2s2", "same information", "written out repeatedly")
HC("positive", "b2s5", "spend less time copying",
   "spend less time copying and filing information")
HC("positive", "b2s5", "copying and filing information",
   "more time on the work itself")
HC("negative", "b1_six_a_result", "current version",
   "works from the current version")
HC("negative", "b1_six_a_result", "final document",
   "before the final document is ready")
HC("negative", "b2s1", "mainly negative", "decline is mainly negative")
HC("negative", "conclusion", "mainly negative",
   "decline is mainly negative")

# ================================================================
# 3. Corpus scan true positives, hand-written per record.
# 3a. make NP more/less ADJ and make NP ADJ, complement dropped.
# ================================================================
C("de47", "default", "body2", "editorial_2026_alternative",
  "b2_six_a_branch", "making the transition",
  "transition from evening device use to sleep")
for rt in ["primary", "editorial_2026_alternative"]:
    C("de77", "largely_disagree", "body1", rt, "b1s1",
      "environmental damage by making high-emission",
      "reduce some environmental damage")
C("de77", "largely_disagree", "body1", "primary", "b1s1",
  "making high-emission travel",
  "making high-emission travel and consumption more expensive")
for rt in ["primary", "editorial_2026_alternative"]:
    C("de77", "largely_agree", "body2", rt, "b2s1",
      "make high-emission travel",
      "make high-emission travel and consumption more expensive")
C("de99", "completely_agree", "body2", "alternative",
  "b2_six_a_result", "make the same signal",
  "make the same signal even more persuasive")
C("de114", "default", "body1", "primary", "b1_six_p_result",
  "predictable treatment makes",
  "makes people less dependent on personal connections")
C("de125", "integrated", "conclusion", None, "conclusion",
  "connectivity make decline far", "make decline far less likely")
for st, sec in [("integrated", "body1"), ("view_a_stronger", "body2"),
                ("view_b_stronger", "body1")]:
    # Final integrator: cue must carry the full comparative
    # (worth far more than an average worker), not stop at more.
    C("de144", st, sec, "editorial_2026_alternative",
      "b1s2" if sec == "body1" else "b2s2", "make a top employee",
      "make a top employee worth far more than an average worker")
C("de57", "default", "conclusion", None, "conclusion",
  "fame makes poor behaviour seem",
  "makes poor behaviour seem acceptable")
C("de129", "default", "body2", "primary", "b2s2",
  "Standard products make travel",
  "Standard products make travel and consumption easier")
C("de129", "default", "body2", "editorial_2026_alternative", "b2s2",
  "make travel and consumption", "make travel and consumption easier")
C("de56", "completely_agree", "body2", "alternative", "b2s1",
  "total cost of making practical teaching",
  "making practical teaching available")

# 3b. Obligatory verb+prep complements dropped
#     (adapt/combine/draw and the same obligatory family).
C("de1", "default", "body1", "primary", "b1_six_p_branch",
  "replaces paper permission slips",
  "replaces paper permission slips with an online portal")
for st, sec, slot in [("largely_disagree", "body2", "b2_six_p_result"),
                      ("largely_agree", "body1", "b1_six_p_result")]:
    C("de10", st, sec, "primary", slot, "adapt the questions",
      "adapt the questions to what holds the child's attention")
for st, sec, slot in [("largely_agree", "body1", "b1_six_p_branch"),
                      ("largely_disagree", "body2", "b2_six_p_branch"),
                      ("completely_disagree", "body1",
                       "b1_six_p_branch")]:
    C("de12", st, sec, "primary", slot, "distinguish a weak signal",
      "distinguish a weak signal from background noise")
for st, sec, slot in [("negative", "body2", "b2_six_a_detail"),
                      ("positive", "body1", "b1_six_a_detail")]:
    C("de13", st, sec, "editorial_2026_alternative", slot,
      "combine their activity",
      "combine their activity with information from other services")
for st, sec, slot in [("view_a_stronger", "body2", "b2_six_p_result"),
                      ("view_b_stronger", "body1", "b1_six_p_result"),
                      ("integrated", "body1", "b1_six_p_result")]:
    C("de19", st, sec, "primary", slot,
      "replace an initial stereotype",
      "replace an initial stereotype with a clearer understanding")
C("de19", "integrated", "intro", None, "intro2",
  "actively protecting local languages",
  "actively protecting local languages, traditions and cultural "
  "institutions")
C("de19", "integrated", "conclusion", None, "conclusion",
  "protect local languages",
  "protect local languages, traditions and cultural institutions")
C("de27", "completely_disagree", "body2", "alternative",
  "b2_six_a_result", "divert resources", "divert resources from core work")
for st, sec, slot in [("largely_disagree", "body1", "b1_six_a_branch"),
                      ("largely_agree", "body2", "b2_six_a_branch")]:
    C("de28", st, sec, "editorial_2026_alternative", slot,
      "turn existing skills", "turn existing skills into evidence")
for st, sec, slot in [("largely_disagree", "body2", "b2_six_p_result"),
                      ("largely_agree", "body1", "b1_six_p_result")]:
    C("de28", st, sec, "primary", slot,
      "worker avoid drawing a conclusion",
      "drawing a conclusion from totals")
C("de41", "default", "body1", "primary", "b1s1",
  "modern supply chains connect consumers",
  "connect consumers with year-round production")
C("de42", "default", "body2", "primary", "b2_six_p_result",
  "connects everyday life",
  "connects everyday life to a choice made by an earlier generation")
C("de50", "view_a_stronger", "intro", None, "intro2",
  "expose rescuers", "expose rescuers or other people to serious danger")
C("de54", "default", "conclusion", None, "conclusion",
  "advantages of converting public parks",
  "converting public parks into community gardens")
C("de60", "largely_disagree", "body2", "primary", "b2_six_p_detail",
  "separate breeding sites", "separate breeding sites from the area")
for st, sec, slot in [("integrated", "body1", "b1_six_p_result"),
                      ("view_a_stronger", "body2", "b2_six_p_result"),
                      ("view_b_stronger", "body1", "b1_six_p_result")]:
    C("de62", st, sec, "primary", slot,
      "Removing that upfront barrier allows ability",
      "allows ability and interest to play a greater part")
C("de65", "largely_disagree", "body2", "editorial_2026_alternative",
  "b2_six_a_branch", "can connect renewable generators",
  "connect renewable generators to towns and factories")
C("de68", "default", "body2", "primary", "b2s2",
  "deposit-return schemes can combine convenience",
  "combine convenience with a direct financial incentive")
C("de68", "default", "body2", "editorial_2026_alternative", "b2s2",
  "can combine convenience",
  "combine convenience with a direct financial incentive")
C("de68", "default", "body2", "primary", "b2_six_p_branch",
  "separated waste", "collect separated waste from homes")
for st, sec, slot in [("largely_disagree", "body2", "b2_six_a_branch"),
                      ("largely_agree", "body1", "b1_six_a_branch")]:
    C("de77", st, sec, "editorial_2026_alternative", slot,
      "convert the land", "convert the land to more profitable "
      "agricultural use")
for st, sec, slot in [("largely_disagree", "body1", "b1s2"),
                      ("largely_agree", "body2", "b2s2")]:
    C("de83", st, sec, "primary", slot, "connect visitors",
      "connect visitors with the history of their region")
for st, sec, slot in [("view_a_stronger", "body1", "b1_six_a_detail"),
                      ("view_b_stronger", "body2", "b2_six_a_detail"),
                      ("integrated", "body2", "b2_six_a_detail")]:
    C("de94", st, sec, "alternative", slot, "connect the object",
      "connect the object with the working lives of people")
for st, sec, slot in [("view_a_stronger", "body2", "b2_six_p_result"),
                      ("view_b_stronger", "body1", "b1_six_p_result"),
                      ("integrated", "body1", "b1_six_p_result")]:
    C("de94", st, sec, "primary", slot, "drawing attention",
      "drawing attention to a problem")
C("de105", "default", "body1", "editorial_2026_alternative",
  "b1_six_a_result", "compare normal changes",
  "compare normal changes in their skin with an image")
C("de108", "largely_agree", "body1", "primary", "b1s1",
  "essential role in protecting society",
  "protecting society from dangerous criminals")
for st, sec, slot in [("largely_disagree", "body1", "b1_six_p_result"),
                      ("largely_agree", "body2", "b2_six_p_result")]:
    C("de113", st, sec, "primary", slot, "remove a long journey",
      "remove a long journey from a corridor")
for st, sec, slot in [("largely_agree", "body2", "b2_six_a_detail"),
                      ("largely_disagree", "body1", "b1_six_a_detail"),
                      ("completely_agree", "body1", "b1_six_a_detail")]:
    C("de131", st, sec, "alternative", slot,
      "can distinguish a popular launch",
      "distinguish a popular launch from a programme")
for st, sec, slot in [("largely_agree", "body2", "b2_six_a_result"),
                      ("largely_disagree", "body1", "b1_six_a_result"),
                      ("completely_agree", "body1", "b1_six_a_result")]:
    C("de131", st, sec, "alternative", slot, "guide funding",
      "guide funding towards the parts of the programme")
for st, sec, slot in [("integrated", "body1", "b1_six_a_detail"),
                      ("view_a_stronger", "body2", "b2_six_a_detail"),
                      ("view_b_stronger", "body1", "b1_six_a_detail")]:
    C("de133", st, sec, "editorial_2026_alternative", slot,
      "adapt the technique", "study how the transitions work")
C("de148", "completely_agree", "body2", "primary", "b2_six_p_detail",
  "draw attention away",
  "draw attention away from whether the household will use all three")
C("de155", "largely_disagree", "body2", "primary", "b2s2",
  "divert funds", "divert funds from existing services")
C("de36", "default", "conclusion", None, "conclusion",
  "break that cycle by giving school-leavers",
  "break that cycle by giving school-leavers a chance")
for rt in ["primary", "editorial_2026_alternative"]:
    C("de57", "default", "body2", rt, "b2s1",
      "weaken young people's judgement",
      "weaken young people's judgement about what deserves respect")

# 3c. Cue ending in a modifier before its head noun.
C("de28", "largely_disagree", "body1", "primary", "b1s1",
  "schools should give students practical career",
  "give students practical career preparation")
C("de30", "largely_disagree", "body2", "primary", "b2s1",
  "Family normally remains the deeper", "remains the deeper influence")
C("de71", "disadvantages_outweigh", "body1", "primary", "b1s1",
  "credit cards provide flexible short-term",
  "provide flexible short-term finance")
C("de71", "advantages_outweigh", "body2", "primary", "b2s1",
  "Credit cards provide flexible short-term",
  "Credit cards provide flexible short-term finance")
C("de154", "disadvantages_outweigh", "conclusion", None, "conclusion",
  "regardless of need adds avoidable", "adds avoidable pressure")
for st, sec, slot in [("largely_disagree", "body1", "b1_six_p_branch"),
                      ("largely_agree", "body2", "b2_six_p_branch")]:
    C("de26", st, sec, "primary", slot,
      "reduce the pressure on a low-paid",
      "pressure on a low-paid worker")

# 3d. Wrong-function titles (title + idea prefix hand-rewritten).
for st, sec, slot in [("largely_agree", "body1", "b1_six_a_branch"),
                      ("largely_disagree", "body2", "b2_six_a_branch")]:
    R("de4", st, sec, "editorial_2026_alternative", slot,
      title="Cơ chế",
      idea="Cơ chế: Bằng cấp cũng quyết định một ứng viên có đủ "
           "điều kiện chính thức để thực hiện một số công việc được "
           "quản lý hay không (ý chính)")
    R("de7", st, sec, "editorial_2026_alternative", slot,
      title="Cơ chế",
      idea="Cơ chế: Quy mô hộ cũng có thể ảnh hưởng đến nơi mua sắm "
           "và lượng thực phẩm mua trong mỗi lần (ý chính)")
R("de12", "completely_agree", "body2", "alternative", "b2_six_a_branch",
  title="Lý do bổ sung",
  idea="Lý do bổ sung: Sự bất định cũng phát sinh vì có thể phải qua "
       "nhiều giai đoạn tốn kém trước khi thiết kế được thử trong "
       "điều kiện của nhiệm vụ (ý chính)")
for st, sec in [("view_a_stronger", "body2"), ("view_b_stronger", "body1"),
                ("integrated", "body1")]:
    R("de84", st, sec, "alternative",
      "b1_six_a_branch" if sec == "body1" else "b2_six_a_branch",
      title="Minh họa",
      idea="Minh họa: Trong chương trình cho trẻ nhỏ, nhân vật có "
           "thể xin dùng đồ chơi sau khi bạn khác chơi xong")
R("de131", "completely_disagree", "body2", "alternative",
  "b2_six_a_branch", title="Cơ chế",
  idea="Cơ chế: Người sống với tình trạng tiến triển có thể cần hỗ "
       "trợ từ nhiều dịch vụ lâu sau chẩn đoán ban đầu (ý chính)")
R("de147", "default", "body2", "alternative", "b2_six_a_branch",
  title="Cơ chế",
  idea="Cơ chế: Gián đoạn nghiêm trọng có thể tạo nhiều bản tin "
       "trong ngày vì tình hình liên tục đổi và khán giả muốn cập "
       "nhật (ý chính)")
R("de17", "largely_agree", "body1", "alternative", "b1_six_a_branch",
  title="Cơ chế",
  idea="Cơ chế: Giám sát chính thức có thể giúp các nước hợp tác "
       "mà không phụ thuộc vào quan hệ cá nhân thân thiết giữa "
       "lãnh đạo (ý chính)")


# 3e. Sibling cues left nested inside an extended cue above,
#     hand-replaced with non-overlapping complete cues.
for st, sec, slot in [("largely_agree", "body1", "b1_six_p_branch"),
                      ("largely_disagree", "body2", "b2_six_p_branch"),
                      ("completely_disagree", "body1",
                       "b1_six_p_branch")]:
    C("de12", st, sec, "primary", slot, "background noise",
      "without frequent adjustment")
for st, sec, slot in [("integrated", "body1", "b1_six_a_detail"),
                      ("view_a_stronger", "body2", "b2_six_a_detail"),
                      ("view_b_stronger", "body1", "b1_six_a_detail")]:
    C("de133", st, sec, "editorial_2026_alternative", slot,
      "the transitions", "adapt the technique to a subject")
for st, sec, slot in [("view_a_stronger", "body1", "b1_six_a_detail"),
                      ("view_b_stronger", "body2", "b2_six_a_detail"),
                      ("integrated", "body2", "b2_six_a_detail")]:
    C("de94", st, sec, "alternative", slot,
      "the working lives of people", "absent from a public account")
for st, sec, slot in [("integrated", "body1", "b1_six_p_result"),
                      ("view_a_stronger", "body2", "b2_six_p_result"),
                      ("view_b_stronger", "body1", "b1_six_p_result")]:
    C("de62", st, sec, "primary", slot, "play a greater part",
      "deciding who enrols")
C("de41", "default", "body1", "primary", "b1s1",
  "year-round production", "modern supply chains")
C("de114", "default", "body1", "primary", "b1_six_p_result",
  "personal connections", "obtain basic services")
C("de47", "default", "body2", "editorial_2026_alternative",
  "b2_six_a_branch", "evening device use", "Families can help")
C("de68", "default", "body2", "primary", "b2s2",
  "direct financial incentive", "standardised labels")

# ================================================================
# Assert every cue of every touched record is a verbatim
# word-boundary subspan of its EN; then write.
# ================================================================
bad = []
seen = set()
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
    print("round34_hand2026: FAILED checks")
    for b in bad + missing:
        print(" ", b)
    sys.exit(1)
for fn in FILES:
    if not DRY:
        (ROOT / fn).write_text(
            json.dumps(DATA[fn], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")
print(f"round34_hand2026: {len(changes)} field changes"
      + (" (dry-run)" if DRY else ""))
for c in changes:
    print(" ", c)
