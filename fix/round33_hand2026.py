#!/usr/bin/env python3
"""Round-33 HAND-EDIT fixes, source-2026 + handwriting only.

Owner order (2026-12-22): rules scan for candidates only; final
content is hand-written per record.  This script therefore
contains NO generation/regeneration logic: every replacement
below is an exact, hand-written value for one named record path,
applied verbatim.  Owns ONLY 2026.json + handwriting.json
(+ this script).  No overlay (academic-v2.json), 2025.json, JS,
check.js, docs/reports, commit/push/merge/deploy: the integrator
syncs overlay slots from the paths printed here.  IDs/slot names
preserved.  Idempotent: set-by-slot / exact cue replacement;
run twice, second run 0 changes.

Hand work, by candidate class (scan -> hand review -> hand write):

1. Alt route verbatim opposite-stance policy.
   - de120 largely_disagree body1 alt detail/result were the
     largely_agree full-repayment route verbatim (repay the full
     amount / whole cost), collapsing the shared-funding stance.
     Rewritten by hand as distinct shared funding: graduate pays
     part only, public funding covers the rest; higher earners
     contribute more without anyone eventually repaying in full.
   - de49 near-collapse: largely_disagree (targeted limits,
     normal lawful participation) and largely_agree (general ban,
     narrow exception) shared the same regulated-progression alt
     route verbatim.  Differentiated by hand: largely_disagree
     alt = regulated access as the normal route, no exemption
     from a general ban needed (conclusion likewise);
     largely_agree alt = small, independently checked exception
     only, prohibition remains the default outside it.
   Other policy-marked verbatim alt candidates (87 groups,
   161 with broader markers) were hand-reviewed: concession /
   other-view mirroring whose content stays inside that body's
   concession scope; left unchanged.

2. Route-label gist mismatch (label vs route content; same-label
   and same-branch identity scans, 1,380 labels).
   Hand-written labels: de108 completely_agree body2 alt
   (prison-course label on a recognised community course),
   de27 largely_disagree body1 primary (extended-hours label on
   a sports-hall/community-rooms route), de31 view_b_stronger
   body2 primary (fitness-standard label on equal-deployability
   route), de98 largely_disagree body2 primary + body1 alt
   (labels from the opposite routes, contradicting the
   regularity / portable-form content), de5 largely_agree body1
   primary + largely_disagree body2 primary (climate-adaptation
   labels on urban-air-pollution routes).  de49 alt labels
   rewritten with their routes in (1).

3. Cue missing complement (alt routes + guided handwriting).
   Named: de27 'could not maintain separately' (object missing)
   and 'community rather than only for staff' (rather-fragment);
   de12 'comparison of space spending' (with-complement cut)
   and 'repeated missions unproven' (NP + predicate, reliability
   head cut); de146 'is easier to assess' (than-complement cut)
   and 'be measured' (subject/how cut).  Scan-found, same
   classes, hand-written per record: noun-complement cuts
   (difference between, relationship between, connection with,
   reason to, contribution to/from), preposition-start severed
   cues (of/to/for/during/into + head cut), and guided
   handwriting minor cues ('faster for communication',
   'slower and harder to search', 'written out repeatedly',
   'work itself', 'of ordinary classroom work').  Every
   replacement cue is a verbatim subspan of its own sentence,
   2-6 tokens, a complete phrase with its complement included,
   not nested in / duplicating a sibling cue.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["2026.json", "handwriting.json"]
DATA = {fn: json.loads((ROOT / fn).read_text(encoding="utf-8"))
        for fn in FILES}
D = DATA["2026.json"]
H = DATA["handwriting.json"]
changes = []
DRY = "--dry-run" in sys.argv


def _set(path, rec, field, new):
    if rec.get(field) != new:
        rec[field] = new
        changes.append(f"{path} [{field}]")


def rec2026(de, st, sec, rt, slot):
    sv = D[de]["stances"][st]
    if rt is None:
        return (f"2026.json/{de}/stances/{st}/{sec}/{slot}",
                sv[sec][slot])
    return (f"2026.json/{de}/stances/{st}/{sec}/{rt}/{slot}",
            sv[sec][rt][slot])


def hand_record(de, st, sec, rt, slot, en, vi, idea, words,
                structure):
    """One hand-written record, applied exactly as written."""
    path, r = rec2026(de, st, sec, rt, slot)
    _set(path, r, "en", en)
    _set(path, r, "vi", vi)
    _set(path, r, "idea", idea)
    _set(path, r, "words", list(words))
    _set(path, r, "structure", structure)


def hand_label(de, st, sec, rt, label):
    path = f"2026.json/{de}/stances/{st}/route_labels/{sec}/{rt}"
    _set(path, D[de]["stances"][st]["route_labels"][sec], rt, label)


def hand_cue(de, st, sec, rt, slot, old, new):
    """One hand-written cue replacement at one exact path."""
    path, r = rec2026(de, st, sec, rt, slot)
    words = list(r["words"])
    if old in words:
        words[words.index(old)] = new
        _set(path, r, "words", words)
    elif new not in words:
        raise SystemExit(f"cue not found at {path}: {old!r} / {new!r}")


def hand_cue_hw(side, slot, old, new):
    path = f"handwriting.json/{side}/{slot}"
    r = H[side][slot]
    words = list(r["words"])
    if old in words:
        words[words.index(old)] = new
        _set(path, r, "words", words)
    elif new not in words:
        raise SystemExit(f"cue not found at {path}: {old!r} / {new!r}")


# ================================================================
# 1a. de120 largely_disagree alt: full-repayment collapse ->
#     hand-written distinct shared funding (detail + result).
# ================================================================
hand_record(
    "de120", "largely_disagree", "body1",
    "editorial_2026_alternative", "b1_six_a_detail",
    en="Under a shared funding model, the graduate would repay "
       "only part of the cost, while public funding covered the "
       "rest in recognition of the benefits others receive.",
    vi="Theo mô hình tài trợ chung, người tốt nghiệp chỉ trả "
       "một phần chi phí, còn ngân sách công chi phần còn lại "
       "để ghi nhận lợi ích mà người khác nhận được.",
    idea="Cụ thể hóa: mô hình tài trợ chung — người tốt nghiệp "
         "chỉ trả một phần, ngân sách công chi phần còn lại",
    words=["shared funding model", "only part of the cost"],
    structure="Under a shared funding [nội dung], the graduate "
              "would repay only part of the [nội dung], while "
              "public funding covered the rest in recognition of "
              "the benefits others receive.")
hand_record(
    "de120", "largely_disagree", "body1",
    "editorial_2026_alternative", "b1_six_a_result",
    en="Higher earners could therefore contribute more without "
       "every graduate eventually repaying the full amount, and "
       "lower-paid graduates would not carry the whole cost of "
       "a degree that also serves the public.",
    vi="Vì vậy, người có thu nhập cao hơn có thể đóng góp "
       "nhiều hơn mà không phải mọi người tốt nghiệp cuối cùng "
       "đều trả toàn bộ số tiền, và người lương thấp sẽ không "
       "gánh toàn bộ chi phí của tấm bằng cũng phục vụ công "
       "chúng.",
    idea="Hệ quả: thu nhập cao đóng góp nhiều hơn, nhưng không "
         "ai phải trả toàn bộ; lương thấp không gánh toàn bộ "
         "chi phí",
    words=["Higher earners", "carry the whole cost"],
    # Integrator: "Higher" stays unmasked (comparative subject
    # head); masking it collapsed the frame (structureCollapse).
    structure="Higher [nội dung] could therefore contribute more "
              "without every graduate eventually repaying the "
              "full [nội dung], and lower-paid graduates would "
              "not carry the whole cost of a degree that also "
              "serves the public.")

# ================================================================
# 1b. de49 near-collapse differentiation, hand-written.
#     largely_disagree: regulated access = normal route.
#     largely_agree:    checked settings = narrow exception,
#                       prohibition the default outside them.
# ================================================================
hand_record(
    "de49", "largely_disagree", "body2",
    "editorial_2026_alternative", "b2_six_a_branch",
    en="Regulated access should be the normal route for adults: "
       "they can take on more demanding challenges in stages as "
       "they demonstrate the relevant ability, without needing "
       "a special exemption from a general ban.",
    vi="Tiếp cận có quản lý nên là con đường bình thường cho "
       "người lớn: họ có thể nhận thách thức khó hơn theo từng "
       "giai đoạn khi chứng minh năng lực liên quan, mà không "
       "cần ngoại lệ đặc biệt khỏi lệnh cấm chung.",
    idea="Cơ chế: tiếp cận có quản lý là con đường bình "
         "thường, không cần ngoại lệ khỏi lệnh cấm chung "
         "(ý chính)",
    words=["normal route for adults", "more demanding challenges"],
    structure="Regulated [nội dung] should be the normal route "
              "for adults: they can take on more demanding "
              "challenges in stages as they demonstrate the "
              "relevant [nội dung], without needing a special "
              "exemption from a general ban.")
hand_record(
    "de49", "largely_disagree", "body2",
    "editorial_2026_alternative", "b2_six_a_detail",
    en="A beginner can therefore start with supervised practice, "
       "receive feedback and choose whether to continue, just "
       "as participants in other regulated risky activities do.",
    vi="Vì vậy, người mới có thể bắt đầu bằng luyện tập có "
       "giám sát, nhận phản hồi và chọn có tiếp tục hay không, "
       "như người tham gia các hoạt động rủi ro có quản lý "
       "khác.",
    idea="Cụ thể hóa: người mới bắt đầu có giám sát, nhận phản "
         "hồi và tự chọn tiếp tục như hoạt động rủi ro có quản "
         "lý khác (ý chính)",
    words=["supervised practice", "receive feedback"],
    structure="A [nội dung] can therefore start with supervised "
              "practice, receive [nội dung] and choose whether "
              "to continue, just as participants in other "
              "regulated risky activities do.")
hand_record(
    "de49", "largely_disagree", "body2",
    "editorial_2026_alternative", "b2_six_a_result",
    en="That ordinary, staged access treats informed adults as "
       "capable of judging personal risk, while reserving bans "
       "for activities whose dangers cannot be controlled.",
    vi="Cách tiếp cận bình thường theo giai đoạn đó coi người "
       "lớn có hiểu biết là đủ khả năng đánh giá rủi ro cá "
       "nhân, đồng thời dành lệnh cấm cho hoạt động mà nguy "
       "hiểm không kiểm soát được.",
    idea="Hệ quả: tiếp cận bình thường theo giai đoạn, lệnh cấm "
         "chỉ dành cho nguy hiểm không kiểm soát được (ý chính)",
    words=["judging personal risk", "reserving bans"],
    structure="That ordinary, staged [nội dung] treats informed "
              "adults as capable of judging personal risk, while "
              "reserving bans for activities whose dangers "
              "cannot be controlled.")
hand_label(
    "de49", "largely_disagree", "body2",
    "editorial_2026_alternative",
    "Thay thế — tiếp cận có quản lý là con đường bình thường "
    "cho người lớn, không cần ngoại lệ khỏi lệnh cấm chung")
hand_record(
    "de49", "largely_disagree", "conclusion", None, "conclusion",
    en="I largely disagree with a general ban because informed "
       "adults should normally be free to take part under "
       "enforceable safety conditions, without needing an "
       "exemption from a general prohibition. Targeted "
       "restrictions remain justified where organisers cannot "
       "control risks to participants or to the people who "
       "would have to rescue them.",
    vi="Tôi phần lớn không đồng ý cấm chung vì người trưởng "
       "thành có hiểu biết bình thường nên được tự do tham gia "
       "dưới điều kiện an toàn thực thi được, mà không cần "
       "ngoại lệ khỏi lệnh cấm chung. Hạn chế có mục tiêu vẫn "
       "hợp lý ở nơi đơn vị tổ chức không kiểm soát được rủi "
       "ro với người chơi hay người phải cứu hộ.",
    idea="Khép lập luận: Tôi phần lớn không đồng ý cấm chung "
         "vì người trưởng thành có hiểu biết bình thường nên "
         "được tự do tham gia dưới điều kiện an toàn thực thi "
         "được, không cần ngoại lệ khỏi lệnh cấm. Hạn chế có "
         "mục tiêu vẫn hợp lý ở nơi đơn vị tổ chức không kiểm "
         "soát được rủi ro với người chơi hay người phải cứu "
         "hộ (ý chính)",
    words=["normally be free to take part",
           "enforceable safety conditions"],
    structure="I largely disagree with a general ban because "
              "informed adults should normally be free to take "
              "[nội dung] under enforceable [nội dung] "
              "conditions, without needing an exemption from a "
              "general prohibition. Targeted restrictions "
              "remain justified where organisers cannot "
              "control risks to participants or to the "
              "[nội dung] who would have to rescue them.")
hand_record(
    "de49", "largely_agree", "body1",
    "editorial_2026_alternative", "b1_six_a_branch",
    en="Only in a small number of independently checked, "
       "closely supervised settings should adults be allowed "
       "to attempt more demanding challenges, and then only "
       "after demonstrating the relevant ability.",
    vi="Chỉ trong một số ít cơ sở được kiểm tra độc lập và "
       "giám sát chặt chẽ, người lớn mới nên được phép thử "
       "thách thức khó hơn, và khi đó cũng chỉ sau khi chứng "
       "minh năng lực liên quan.",
    idea="Cơ chế: chỉ một số ít cơ sở kiểm tra độc lập, giám "
         "sát chặt mới được thử thách thức khó hơn (ý chính)",
    words=["independently checked", "more demanding challenges"],
    structure="Only in a small number of independently checked, "
              "closely supervised [nội dung] should adults be "
              "allowed to attempt more demanding challenges, "
              "and then only after demonstrating the relevant "
              "[nội dung].")
hand_record(
    "de49", "largely_agree", "body1",
    "editorial_2026_alternative", "b1_six_a_detail",
    en="A beginner in such a setting can practise under "
       "controlled conditions and receive feedback before any "
       "decision to proceed is made.",
    vi="Người mới trong cơ sở như vậy có thể luyện trong điều "
       "kiện được kiểm soát và nhận phản hồi trước khi có "
       "quyết định cho tiếp tục.",
    idea="Cụ thể hóa: người mới luyện có kiểm soát, nhận phản "
         "hồi trước khi được quyết định cho tiếp tục (ý chính)",
    words=["controlled conditions", "receive feedback"],
    structure="A [nội dung] in such a setting can practise "
              "under controlled conditions and receive "
              "[nội dung] before any decision to proceed is "
              "made.")
hand_record(
    "de49", "largely_agree", "body1",
    "editorial_2026_alternative", "b1_six_a_result",
    en="That narrow exception does not make exceptionally "
       "dangerous sports a normal leisure option; outside "
       "those checked settings, prohibition remains the "
       "default.",
    vi="Ngoại lệ hẹp đó không biến thể thao đặc biệt nguy "
       "hiểm thành lựa chọn giải trí bình thường; ngoài các "
       "cơ sở đã kiểm tra đó, cấm vẫn là mặc định.",
    idea="Hệ quả: ngoại lệ hẹp không thành lựa chọn bình "
         "thường; ngoài cơ sở đã kiểm tra, cấm vẫn là mặc định "
         "(ý chính)",
    words=["narrow exception", "prohibition remains the default"],
    structure="That narrow exception does not make exceptionally "
              "dangerous [nội dung] a normal leisure option; "
              "outside those checked settings, prohibition "
              "remains the default.")
hand_label(
    "de49", "largely_agree", "body1",
    "editorial_2026_alternative",
    "Thay thế — chỉ một số ít cơ sở kiểm tra độc lập, giám sát "
    "chặt mới là ngoại lệ hẹp; ngoài đó cấm vẫn là mặc định")

# ================================================================
# 2. Route-label gist mismatches, hand-written labels.
# ================================================================
hand_label(
    "de108", "completely_agree", "body2", "alternative",
    "Thay thế — khóa học trong cộng đồng được đánh giá theo "
    "chuẩn được công nhận, cho bằng chứng kỹ năng nhà tuyển "
    "dụng hiểu được")
hand_label(
    "de27", "largely_disagree", "body1", "primary",
    "Chính — công ty lớn cung cấp nhà thi đấu và phòng sinh "
    "hoạt cộng đồng để cư dân tập luyện, họp mặt và sinh hoạt "
    "nhóm địa phương")
hand_label(
    "de31", "view_b_stronger", "body2", "primary",
    "Chính — vai trò ngang bằng đòi hỏi khả năng sẵn sàng "
    "triển khai ngang bằng, không chỉ cơ hội ngang bằng trong "
    "một bài kiểm tra")
hand_label(
    "de98", "largely_disagree", "body2", "primary",
    "Chính — gia đình mua đồ ăn nhanh quốc tế vài buổi tối "
    "mỗi tuần dùng thời gian nấu ăn tiết kiệm được cho bài "
    "tập, nghỉ ngơi hoặc ăn cùng nhau")
hand_label(
    "de98", "largely_disagree", "body1",
    "editorial_2026_alternative",
    "Thay thế — quán truyền thống ứng phó cạnh tranh đồ ăn "
    "nhanh bằng cách bán món của mình dưới dạng nhanh và dễ "
    "mang đi hơn")
hand_label(
    "de5", "largely_agree", "body1", "primary",
    "Chính — giới hạn của “phần lớn”: ô nhiễm không khí đô "
    "thị có nguồn thải trong một khu vực pháp lý")
hand_label(
    "de5", "largely_disagree", "body2", "primary",
    "Chính — ô nhiễm không khí đô thị: nguồn thải trong một "
    "khu vực pháp lý, xử lý bằng chính sách quốc gia")

# ================================================================
# 3. Cue missing complement, hand-written cue per record.
#    Named first: de27, de12, de146.
# ================================================================
hand_cue("de27", "largely_agree", "body2", "alternative",
         "b2_six_a_branch", "could not maintain separately",
         "local employees and other residents")
hand_cue("de27", "largely_disagree", "body1", "alternative",
         "b1_six_a_branch", "could not maintain separately",
         "local employees and other residents")
hand_cue("de27", "largely_agree", "body2", "alternative",
         "b2_six_a_result",
         "community rather than only for staff",
         "take part alongside neighbours")
hand_cue("de27", "largely_disagree", "body1", "alternative",
         "b1_six_a_result",
         "community rather than only for staff",
         "take part alongside neighbours")
hand_cue("de12", "largely_agree", "body2", "alternative",
         "b2_six_a_branch", "comparison of space spending",
         "space spending with public services")
hand_cue("de12", "largely_disagree", "body1", "alternative",
         "b1_six_a_branch", "comparison of space spending",
         "space spending with public services")
hand_cue("de12", "completely_agree", "body1", "alternative",
         "b1_six_a_branch", "comparison of space spending",
         "space spending with public services")
hand_cue("de12", "completely_agree", "body2", "alternative",
         "b2_six_a_detail", "repeated missions unproven",
         "reliability across repeated missions")
hand_cue("de146", "integrated", "body2",
         "editorial_2026_alternative", "b2_six_a_detail",
         "is easier to assess", "The expected improvement")
hand_cue("de146", "view_a_stronger", "body1",
         "editorial_2026_alternative", "b1_six_a_detail",
         "is easier to assess", "The expected improvement")
hand_cue("de146", "view_b_stronger", "body2",
         "editorial_2026_alternative", "b2_six_a_detail",
         "is easier to assess", "The expected improvement")
hand_cue("de146", "integrated", "body2",
         "editorial_2026_alternative", "b2_six_a_branch",
         "be measured", "how progress will be measured")
hand_cue("de146", "view_a_stronger", "body1",
         "editorial_2026_alternative", "b1_six_a_branch",
         "be measured", "how progress will be measured")
hand_cue("de146", "view_b_stronger", "body2",
         "editorial_2026_alternative", "b2_six_a_branch",
         "be measured", "how progress will be measured")

# Scan-found noun-complement cuts, hand-written per record.
hand_cue("de146", "integrated", "body1",
         "editorial_2026_alternative", "b1_six_a_result",
         "no direct connection",
         "connection with the search for life")
hand_cue("de146", "view_a_stronger", "body2",
         "editorial_2026_alternative", "b2_six_a_result",
         "no direct connection",
         "connection with the search for life")
hand_cue("de146", "view_b_stronger", "body1",
         "editorial_2026_alternative", "b1_six_a_result",
         "no direct connection",
         "connection with the search for life")
hand_cue("de6", "largely_agree", "body1", "alternative",
         "b1_six_a_branch", "create a sharp difference",
         "difference between households")
hand_cue("de6", "largely_disagree", "body2", "alternative",
         "b2_six_a_branch", "create a sharp difference",
         "difference between households")
hand_cue("de6", "completely_disagree", "body1", "alternative",
         "b1_six_a_branch", "create a sharp difference",
         "difference between households")
hand_cue("de17", "largely_agree", "body1", "alternative",
         "b1_six_a_branch", "close personal relationship",
         "relationship between their leaders")
hand_cue("de31", "integrated", "body2",
         "editorial_2026_alternative", "b2_six_a_result",
         "gives planners a reason", "carry out the duties")
hand_cue("de31", "view_a_stronger", "body1",
         "editorial_2026_alternative", "b1_six_a_result",
         "gives planners a reason", "carry out the duties")
hand_cue("de31", "view_b_stronger", "body2",
         "editorial_2026_alternative", "b2_six_a_result",
         "gives planners a reason", "carry out the duties")
hand_cue("de66", "integrated", "body2",
         "editorial_2026_alternative", "b2_six_a_result",
         "concrete reason", "provide the same document")
hand_cue("de66", "view_a_stronger", "body1",
         "editorial_2026_alternative", "b1_six_a_result",
         "concrete reason", "provide the same document")
hand_cue("de66", "view_b_stronger", "body2",
         "editorial_2026_alternative", "b2_six_a_result",
         "concrete reason", "provide the same document")
hand_cue("de92", "largely_agree", "body1",
         "editorial_2026_alternative", "b1_six_a_detail",
         "gives the writer a specific reason",
         "unclear reference")
hand_cue("de92", "largely_disagree", "body2",
         "editorial_2026_alternative", "b2_six_a_detail",
         "gives the writer a specific reason",
         "unclear reference")
hand_cue("de46", "completely_disagree", "body2", "alternative",
         "b2_six_a_branch", "defined contribution",
         "give someone a defined contribution")
hand_cue("de80", "largely_disagree", "body2",
         "editorial_2026_alternative", "b2_six_a_result",
         "make little difference", "difference to daily life")
hand_cue("de80", "largely_agree", "body1",
         "editorial_2026_alternative", "b1_six_a_result",
         "make little difference", "difference to daily life")
hand_cue("de62", "integrated", "body2",
         "editorial_2026_alternative", "b2_six_a_result",
         "modest contribution",
         "contribution from those able to pay")
hand_cue("de62", "view_a_stronger", "body1",
         "editorial_2026_alternative", "b1_six_a_result",
         "modest contribution",
         "contribution from those able to pay")
hand_cue("de62", "view_b_stronger", "body2",
         "editorial_2026_alternative", "b2_six_a_result",
         "modest contribution",
         "contribution from those able to pay")

# Scan-found preposition-start severed cues (head cut off),
# hand-written per record.
hand_cue("de1", "default", "body2",
         "editorial_2026_alternative", "b2_six_a_result",
         "of ordinary classroom work", "repeat these movements")
hand_cue("de4", "largely_agree", "body2",
         "editorial_2026_alternative",
         "b2s1", "to other people", "respond to other people")
hand_cue("de4", "largely_disagree", "body1",
         "editorial_2026_alternative",
         "b1s1", "to other people", "respond to other people")
hand_cue("de14", "largely_agree", "body2",
         "editorial_2026_alternative", "b2s1", "For learning",
         "film and video records")
hand_cue("de20", "default", "body2",
         "editorial_2026_alternative", "b2s1", "to consumers",
         "visible to consumers")
hand_cue("de24", "view_a_stronger", "body2", "alternative",
         "b2partialfix_de24_view_a_stronger_body2_alternative_ill1",
         "during television coverage", "coverage of the marathon")
hand_cue("de24", "view_b_stronger", "body1", "alternative",
         "b1partialfix_de24_view_b_stronger_body1_alternative_ill1",
         "during television coverage", "coverage of the marathon")
hand_cue("de24", "integrated", "body1", "alternative",
         "b1partialfix_de24_integrated_body1_alternative_ill1",
         "during television coverage", "coverage of the marathon")
hand_cue("de25", "largely_agree", "body2",
         "editorial_2026_alternative", "b2s1",
         "For the great majority", "great majority of people")
hand_cue("de31", "integrated", "body1",
         "editorial_2026_alternative", "b1_six_a_branch",
         "of qualified people", "number of qualified people")
hand_cue("de31", "view_a_stronger", "body2",
         "editorial_2026_alternative", "b2_six_a_branch",
         "of qualified people", "number of qualified people")
hand_cue("de31", "view_b_stronger", "body1",
         "editorial_2026_alternative", "b1_six_a_branch",
         "of qualified people", "number of qualified people")
hand_cue("de67", "largely_disagree", "body1",
         "editorial_2026_alternative", "b1_six_a_branch",
         "of a commonly assigned novel",
         "a commonly assigned novel")
hand_cue("de67", "largely_agree", "body2",
         "editorial_2026_alternative", "b2_six_a_branch",
         "of a commonly assigned novel",
         "a commonly assigned novel")
hand_cue("de106", "largely_disagree", "body2",
         "editorial_2026_alternative", "b2s1", "of its origin",
         "merely because of its origin")
hand_cue("de108", "completely_agree", "body2", "alternative",
         "b2_six_a_result", "into lawful work",
         "route into lawful work")
hand_cue("de148", "largely_agree", "body2", "alternative",
         "b2_six_a_branch", "of admired people",
         "group of admired people")
hand_cue("de148", "largely_disagree", "body1", "alternative",
         "b1_six_a_branch", "of admired people",
         "group of admired people")
hand_cue("de148", "completely_agree", "body1", "alternative",
         "b1_six_a_branch", "of admired people",
         "group of admired people")

# Guided handwriting minor cues, hand-written per record.
hand_cue_hw("positive", "b1s1", "faster for communication",
            "digital devices")
hand_cue_hw("negative", "b1s1", "faster for communication",
            "digital devices")
hand_cue_hw("positive", "b1s2", "slower and harder to search",
            "Messages, forms and documents")
hand_cue_hw("negative", "b1s2", "slower and harder to search",
            "Messages, forms and documents")
hand_cue_hw("positive", "b2s2", "written out repeatedly",
            "same information")
hand_cue_hw("positive", "b2s5", "work itself",
            "copying and filing information")
hand_cue_hw("negative", "b2_six_a_result",
            "of ordinary classroom work", "repeat these movements")

# ================================================================
for fn in FILES:
    if not DRY:
        (ROOT / fn).write_text(
            json.dumps(DATA[fn], indent=2, ensure_ascii=False)
            + "\n", encoding="utf-8")
print(f"round33_hand2026: {len(changes)} field changes"
      + (" (dry-run)" if DRY else ""))
for c in changes:
    print(" ", c)
