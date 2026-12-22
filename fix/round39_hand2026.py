#!/usr/bin/env python3
"""Round-39 HAND-EDIT fixes, source-2026 + handwriting only.

Owner order: rules scan for candidates only; final content is
hand-written per record.  No generation logic: every replacement
below is an exact hand-written value for a named record or an
exact hand-read sentence/cue, applied to every identical copy.
Owns ONLY 2026.json + handwriting.json (+ this script).  No
overlay/2025/JS/docs, no commit/push.  Idempotent.  Every cue of
every touched record asserted verbatim (word-boundary) in its EN.

Scope (base bcbe3e3):
(1) B blocking: de23 view_b_stronger ranked digital provision
only where residents already have reliable access (= integrated
subgroup) -> general ranking (intro2, conclusion, body2 primary
result, evaluate branch/detail/result + route label).
de31 integrated collapsed into view_a (open if standard met)
against a strawman quota nobody proposed -> genuine split:
equal role across police and testable military posts, narrow
close-combat roles may remain restricted (intro2, conclusion,
body1 topic, body2 topic/reason/branch/detail/results, labels).
de49 largely_agree narrowed to exceptionally dangerous sports
banned unless safety standards suffice (= largely_disagree
targeted restrictions) -> largely ban as public recreation,
supervision reduces but does not remove risk and is not a route
to permission (intro2, conclusion, body1 alternative
branch/detail/result + label, body2 topic/reason).
de94 integrated label hierarchy contradicted the shared-purpose
essay (body1 idea "Quan diem A" vs body2 "Tich hop phia B";
route labels named only examples) -> both sides labelled as
integrated shares of purpose (b1s1 idea both routes, all four
integrated route labels).
de151 integrated rejected all-lawbreakers exactly as view_b
(alternatives for less serious, prison for serious) -> split
by seriousness AND history: prison also for repeat minor
offending, alternatives for a first minor offence (intro2,
conclusion, body1 topic/reason/branch/detail/results, body2
topic/branch, route labels).
(2) E blocking: de155 cue crossing clauses "limited and
cultural value" -> "budgets are limited"; cue "Expensive
commissions chosen" completed with its without-complement.
de150 cue "regardless of harm" / "enforced regardless of harm"
completed with "or preference".  de77 garbled cue "run over
the years" -> "cheaper to run over the years it will be used";
cue cut before "price" completed without duplicating the
subset cue.  de5 heatwave label/idea mis-gist (local
preparation presented as handling a global problem) -> local
adaptation to impacts, not the global cause (2 ideas, 2 route
labels).
(3) Corpus scans 2026, hand-read every candidate:
- integrated collapse/strawman: all 39 integrated intro2 +
  conclusion read against sibling stances; only de31/de151
  collapsed (fixed).  Conditional/split integrations de19,
  de24, de29, de50, de58, de59, de103, de104, de133, de137,
  de138, de142, de144 hand-read as genuine splits distinct
  from both stronger stances, rejected.
- stronger subgroup ranking (where/when/for-those markers in
  intro2/conclusion, 30 hits read): de23 (fixed) plus de81
  view_b (settings where costs/first impressions), de146
  view_b conclusion (where research would delay), de19 view_b
  (when/where displacement), de150 view_b conclusion (where
  lasting consequences) ranked only for a subgroup -> general
  ranking below.  de35/de59 conditions are the proposition's
  own scope with a general ranking in the conclusion; de24,
  de72, de75, de96, de103, de104, de111, de133, de137, de138,
  de140, de142, de153 general claim with mechanism/exception,
  rejected.
- largely narrowing unless/exceptionally/only (11 hits read):
  only de49 collapsed into its opposite (fixed).  de25/de51
  narrow genuine exceptions, de87 only-non-identifying is the
  proposition, de106 unless-voluntary keeps return as default,
  de5/de7 "only" rebuts the sole-way claim itself, de76
  only-in-English is a mechanism; rejected.
- label hierarchy vs position: integrated route labels + body
  topic ideas scanned for hierarchy words and A/B asymmetry;
  only de94 (fixed) and de151 body1 (fixed with its rewrite)
  mislabelled a side; other "Quan diem A/B" topic ideas name
  the two views both bodies then weigh, rejected.
- cue coordinated/complement/fragment/label gist: (a) cue
  ending participle/preposition cut before its complement:
  true cuts de155 chosen, de88 "judge decisions made", de93
  "verified record used", de106 "ceremonial object taken"
  (completed); complete phrasal endings de29 from, de51 used,
  de59 in, de78 to, de120 on, de128 in, de154 on rejected.
  (b) cue crossing a clause boundary at "and": pattern scan
  8 hits, only de155 "limited and cultural value" crosses;
  de65 "create shortages first and reductions" cuts its
  coordinated complement "only later" (completed); de37/de90/
  de109/de112/de144 complete coordination, rejected.
  (c) cue followed by or/and + determiner NP: 19 unique read;
  true object/predicate cuts de14, de15, de38, de64, de78,
  de80, de88, de89, de108, de110, de114, de118, de147 and
  de31 "police" before "or military forces" (completed);
  subject/clause coordination de6, de27, de56, de60, de61,
  de123 complete first conjuncts, rejected.  (d) one-word
  cues (32) are vocabulary cues, not fragments, rejected.
Guided handwriting read: no cue/stance defect in this class;
unchanged.
OVERLAY NOTES (for integrator, NOT edited here): overlay slots
mirroring changed source sentences/cues/VI/labels need the
usual mechanical sync -- de23 view_b intro2/conclusion/body2
primary result + evaluate branch/detail/result + evaluate
route label; de31 integrated intro2/conclusion/body1 topic/
body2 topic/reason/branch/detail/results + body2 labels;
de49 largely_agree intro2/conclusion/body1 alternative
branch/detail/result + label/body2 topic/reason; de94
integrated b1s1 idea + all integrated route labels (overlay
stance/position label for de94 integrated must say education
and enjoyment share the purpose, neither primary nor merely a
means); de151 integrated intro2/conclusion/body1
topic/reason/branch/detail/results/body2 topic/branch +
labels; de81/de146/de19/de150 stronger intro2/conclusion
sync; cue completions de155/de150/de77/de31/de65/de88/de93/
de106 and the coordinated-object list; de5 heatwave idea +
route labels (overlay gist must say local adaptation to
impacts, not solving the global problem).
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


def LABEL(de, st, sec, rt, new):
    sv = D[de]["stances"][st]
    path = f"2026.json/{de}/stances/{st}/route_labels/{sec}/{rt}"
    _set(path, sv["route_labels"][sec], rt, new)


# ================================================================
# (1) B blocking
# ================================================================
# de23 view_b_stronger: subgroup -> general ranking.
R("de23", "view_b_stronger", "intro", None, "intro2",
  en="Although libraries provide valuable guidance or study space, "
     "I give greater weight to the second view in general: advanced "
     "computers have made traditional libraries a poor use of public "
     "money, because digital provision delivers information faster "
     "and more cheaply, and the help libraries offer can be provided "
     "without maintaining costly physical collections.",
  vi="Dù thư viện có thể cung cấp hướng dẫn hoặc chỗ học hữu ích, "
     "tôi coi quan điểm thứ hai mạnh hơn nói chung: máy tính tiên "
     "tiến đã khiến thư viện truyền thống thành cách dùng ngân sách "
     "công kém hiệu quả, vì dịch vụ số cung cấp thông tin nhanh và "
     "rẻ hơn, và sự hỗ trợ thư viện mang lại có thể được cung cấp mà "
     "không cần duy trì kho tài liệu vật lý tốn kém.",
  idea="Lập trường B: máy tính làm thư viện truyền thống kém hiệu "
       "quả nói chung, hỗ trợ không cần kho vật lý",
  words=["give greater weight to the second view in general",
         "poor use of public money"],
  structure="Although libraries provide valuable guidance or study "
            "space, I give greater [nội dung] to the second view in "
            "general: advanced computers have made traditional "
            "libraries a poor use of public [nội dung], because "
            "digital provision delivers information faster and more "
            "cheaply, and the help libraries offer can be provided "
            "without maintaining costly physical collections.")
R("de23", "view_b_stronger", "conclusion", None, "conclusion",
  en="Overall, public money should prioritise digital provision "
     "over traditional libraries: duplicate print holdings and "
     "buildings should be cut, and any remaining guidance or study "
     "space should be provided as a targeted service rather than as "
     "a reason to preserve libraries in their present form.",
  vi="Nhìn chung, ngân sách công nên ưu tiên dịch vụ số hơn thư "
     "viện truyền thống: kho in trùng lặp và cơ sở vật chất nên bị "
     "cắt giảm, và hướng dẫn hay chỗ học còn lại nên được cung cấp "
     "như dịch vụ có mục tiêu thay vì lý do giữ thư viện ở hình thức "
     "hiện tại.",
  idea="Khép lập luận B: ưu tiên số nói chung, cắt kho in/cơ sở, "
       "hỗ trợ còn lại là dịch vụ có mục tiêu",
  words=["prioritise digital provision over traditional libraries",
         "duplicate print holdings and buildings should be cut"],
  structure="Overall, public money should prioritise digital "
            "[nội dung] over traditional libraries: duplicate print "
            "holdings and buildings should be cut, and any remaining "
            "guidance or study space should be provided as a targeted "
            "[nội dung] rather than as a reason to preserve libraries "
            "in their present form.")
R("de23", "view_b_stronger", "body2", "primary", "b2_six_p_result",
  en="That spending could instead fund digital material and "
     "targeted help that readers cannot yet obtain.",
  vi="Khoản chi đó thay vào đó có thể tài trợ tài liệu số và hỗ trợ "
     "có mục tiêu mà độc giả chưa có được.",
  idea="Hệ quả: chi cho tài liệu số và hỗ trợ có mục tiêu",
  words=["fund digital material and targeted help"],
  structure="That spending could instead fund digital [nội dung] "
            "and targeted help that readers cannot yet obtain.")
R("de23", "view_b_stronger", "body2", "illustrate_and_evaluate",
  "b2_six_e_branch",
  en="Uneven digital access is a reason to fund targeted access, "
     "not a reason to preserve traditional libraries for everyone.",
  vi="Truy cập số không đều là lý do tài trợ truy cập có mục tiêu, "
     "không phải lý do giữ thư viện truyền thống cho mọi người.",
  idea="Cân trọng lượng: truy cập không đều cần hỗ trợ có mục tiêu, "
       "không giữ thư viện cho tất cả",
  words=["fund targeted access",
         "not a reason to preserve traditional libraries"],
  structure="Uneven digital [nội dung] is a reason to fund targeted "
            "access, not a reason to preserve traditional libraries "
            "for everyone.")
R("de23", "view_b_stronger", "body2", "illustrate_and_evaluate",
  "b2_six_e_detail",
  en="Devices, connections and digital subscriptions can be "
     "supplied directly to residents who lack them, without paying "
     "to store and staff duplicate print collections.",
  vi="Thiết bị, kết nối và đăng ký số có thể được cung cấp trực tiếp "
     "cho cư dân thiếu chúng, mà không phải trả chi phí lưu trữ và "
     "nhân sự cho kho in trùng lặp.",
  idea="Cụ thể hóa: cấp thiết bị/kết nối/đăng ký trực tiếp, không "
       "nuôi kho in trùng lặp",
  words=["supplied directly to residents who lack them",
         "duplicate print collections"],
  structure="Devices, connections and digital subscriptions can be "
            "supplied directly to residents who lack them, without "
            "paying to store and staff duplicate print [nội dung].")
R("de23", "view_b_stronger", "body2", "illustrate_and_evaluate",
  "b2_six_e_result",
  en="Digital provision therefore remains the stronger general "
     "claim on public money, even where access still has to be "
     "built for some residents.",
  vi="Vì vậy dịch vụ số vẫn là yêu cầu mạnh hơn nói chung đối với "
     "ngân sách công, ngay cả nơi vẫn phải xây dựng truy cập cho một "
     "số cư dân.",
  idea="Hệ quả: dịch vụ số mạnh hơn nói chung kể cả nơi cần xây truy cập",
  words=["stronger general claim on public money"],
  structure="Digital provision therefore remains the stronger "
            "general [nội dung] on public money, even where access "
            "still has to be built for some residents.")
LABEL("de23", "view_b_stronger", "body2", "illustrate_and_evaluate",
      "Minh họa và đánh giá — truy cập không đều cần hỗ trợ có mục "
      "tiêu, không phải giữ thư viện truyền thống cho mọi người")

# de31 integrated: collapse A / strawman quota -> genuine split.
R("de31", "integrated", "intro", None, "intro2",
  en="The answer splits by the nature of the role: women should "
     "play an equal role across the police and in military posts "
     "whose demands can be specified and tested, while the small "
     "set of close-combat roles built around unpredictable, "
     "sustained physical extremes may legitimately remain "
     "restricted, because no selection test can guarantee that "
     "performance in advance.",
  vi="Đáp án chia theo bản chất vai trò: phụ nữ nên đóng vai trò "
     "ngang bằng trong cảnh sát và ở các vị trí quân đội mà yêu cầu "
     "có thể xác định và kiểm tra được, trong khi nhóm nhỏ vai trò "
     "chiến đấu cận chiến xoay quanh cực hạn thể chất bền bỉ, không "
     "dự đoán được có thể hợp lý vẫn bị giới hạn, vì không bài kiểm "
     "tra tuyển chọn nào bảo đảm trước được hiệu quả đó.",
  idea="Tích hợp: ngang bằng ở cảnh sát/vị trí kiểm tra được, giới "
       "hạn nhóm nhỏ chiến đấu cận chiến không dự đoán được",
  words=["answer splits by the nature of the role",
         "close-combat roles built around unpredictable, sustained "
         "physical extremes"],
  structure="The answer splits by the nature of the [nội dung]: "
            "women should play an equal role across the police and "
            "in military posts whose demands can be specified and "
            "tested, while the small set of close-combat roles built "
            "around unpredictable, sustained physical extremes may "
            "legitimately remain restricted, because no selection "
            "test can guarantee that performance in advance.")
R("de31", "integrated", "conclusion", None, "conclusion",
  en="Overall, equal role and restriction each govern a real set of "
     "posts: women belong on the same terms as men across the police "
     "and in testable military roles, while close-combat roles whose "
     "physical extremes cannot be predicted or tested in advance "
     "may remain restricted.",
  vi="Nhìn chung, vai trò ngang bằng và giới hạn mỗi bên chi phối "
     "một tập hợp vị trí thực: phụ nữ thuộc về với điều kiện như nam "
     "giới trong cảnh sát và ở vai trò quân đội kiểm tra được, trong "
     "khi vai trò chiến đấu cận chiến mà cực hạn thể chất không dự "
     "đoán hay kiểm tra trước được có thể vẫn bị giới hạn.",
  idea="Khép tích hợp: ngang bằng và giới hạn mỗi bên một tập hợp "
       "thực, chia theo tính dự đoán/kiểm tra được",
  words=["equal role and restriction each govern a real set of posts",
         "cannot be predicted or tested in advance"],
  structure="Overall, equal role and restriction each govern a real "
            "set of [nội dung]: women belong on the same terms as men "
            "across the police and in testable military roles, while "
            "close-combat roles whose physical extremes cannot be "
            "predicted or tested in advance may remain restricted.")
for rt in ("primary", "editorial_2026_alternative"):
    R("de31", "integrated", "body1", rt, "b1s1",
      en="Across the police and most military posts, equal "
         "opportunity requires that a woman who meets the full "
         "standard for a post is appointed on the same terms as a man.",
      vi="Trong cảnh sát và phần lớn vị trí quân đội, cơ hội bình "
         "đẳng đòi hỏi phụ nữ đáp ứng đầy đủ tiêu chuẩn của vị trí "
         "được bổ nhiệm với điều kiện như nam giới.",
      idea="Tích hợp phía A: ngang bằng trong cảnh sát/phần lớn quân "
           "đội khi đạt đủ tiêu chuẩn",
      words=["equal opportunity requires",
             "appointed on the same terms as a man"],
      structure="Across the police and most military posts, equal "
                "[nội dung] requires that a woman who meets the full "
                "standard for a post is appointed on the same terms "
                "as a man.")
    R("de31", "integrated", "body2", rt, "b2s1",
      en="Close-combat roles are different: where unpredictable "
         "extreme physical performance is itself the job, restricting "
         "those posts is justified even though many individual duties "
         "elsewhere depend on judgement and technical skill.",
      vi="Vai trò chiến đấu cận chiến thì khác: nơi hiệu quả thể chất "
         "cực đoan không dự đoán được tự nó là công việc, giới hạn "
         "những vị trí đó là hợp lý dù nhiều nhiệm vụ riêng lẻ ở nơi "
         "khác phụ thuộc vào phán đoán và kỹ năng kỹ thuật.",
      idea="Tích hợp phía B: giới hạn chiến đấu cận chiến nơi cực hạn "
           "không dự đoán được là chính công việc",
      words=["Close-combat roles are different",
             "restricting those posts is justified"],
      structure="Close-combat roles are different: where unpredictable "
                "extreme physical performance is itself the [nội dung], "
                "restricting those posts is justified even though many "
                "individual duties elsewhere depend on judgement and "
                "technical skill.")
    R("de31", "integrated", "body2", rt, "b2s2",
      en="In such units every member may have to carry heavy "
         "equipment or rescue colleagues without warning, and a test "
         "passed in training cannot guarantee that capacity under "
         "combat conditions.",
      vi="Trong những đơn vị như vậy mọi thành viên có thể phải mang "
         "thiết bị nặng hoặc cứu đồng đội mà không có cảnh báo, và bài "
         "kiểm tra đạt trong huấn luyện không bảo đảm được năng lực đó "
         "trong điều kiện chiến đấu.",
      idea="Lý do trực tiếp: mang nặng/cứu đồng đội bất ngờ, kiểm tra "
           "huấn luyện không bảo đảm trong chiến đấu",
      words=["carry heavy equipment or rescue colleagues without warning",
             "cannot guarantee that capacity under combat conditions"],
      structure="In such units every member may have to carry heavy "
                "equipment or rescue colleagues without warning, and a "
                "test passed in training cannot guarantee that "
                "[nội dung] under combat conditions.")
R("de31", "integrated", "body2", "primary", "b2_six_p_branch",
  en="A physical standard can specify a known task, but it cannot "
     "specify every extreme a close-combat role may suddenly demand.",
  vi="Tiêu chuẩn thể lực có thể xác định một nhiệm vụ đã biết, nhưng "
     "không thể xác định mọi cực hạn mà vai trò chiến đấu cận chiến "
     "có thể bất ngờ đòi hỏi.",
  idea="Cơ chế: tiêu chuẩn xác định nhiệm vụ đã biết, không mọi cực "
       "hạn bất ngờ của cận chiến",
  words=["cannot specify every extreme"],
  structure="A physical [nội dung] can specify a known task, but it "
            "cannot specify every extreme a close-combat role may "
            "suddenly demand.")
R("de31", "integrated", "body2", "primary", "b2_six_p_detail",
  en="An evacuation exercise, for example, tests one planned rescue "
     "with the equipment normally available, not repeated exertion "
     "when conditions have already broken down.",
  vi="Ví dụ, bài tập sơ tán kiểm tra một lần cứu hộ có kế hoạch với "
     "thiết bị thường có, không phải gắng sức lặp lại khi điều kiện "
     "đã đổ vỡ.",
  idea="Cụ thể hóa: bài tập sơ tán chỉ kiểm tra cứu hộ có kế hoạch, "
       "không gắng sức khi điều kiện đổ vỡ",
  words=["tests one planned rescue",
         "not repeated exertion when conditions have already broken down"],
  structure="An evacuation exercise, for example, tests one planned "
            "[nội dung] with the equipment normally available, not "
            "repeated exertion when conditions have already broken down.")
R("de31", "integrated", "body2", "primary", "b2_six_p_result",
  en="That gap between a passed test and an unpredictable demand "
     "is what justifies restricting this narrow set of roles.",
  vi="Khoảng cách đó giữa bài kiểm tra đã đạt và yêu cầu không dự "
     "đoán được là điều biện minh cho việc giới hạn nhóm vai trò hẹp này.",
  idea="Hệ quả: khoảng cách kiểm tra/yêu cầu bất ngờ biện minh giới "
       "hạn nhóm hẹp",
  words=["gap between a passed test and an unpredictable demand"],
  structure="That [nội dung] between a passed test and an "
            "unpredictable demand is what justifies restricting this "
            "narrow set of roles.")
R("de31", "integrated", "body2", "editorial_2026_alternative",
  "b2_six_a_result",
  en="This is why the restriction belongs to the role itself, not "
     "to an assessment of any individual applicant.",
  vi="Đây là lý do giới hạn thuộc về chính vai trò, không thuộc về "
     "đánh giá bất kỳ ứng viên cá nhân nào.",
  idea="Hệ quả: giới hạn thuộc về vai trò, không đánh giá cá nhân",
  words=["restriction belongs to the role itself"],
  structure="This is why the restriction belongs to the [nội dung] "
            "itself, not to an assessment of any individual applicant.")
LABEL("de31", "integrated", "body2", "primary",
      "Chính — tiêu chuẩn xác định nhiệm vụ đã biết nhưng không mọi "
      "cực hạn bất ngờ của chiến đấu cận chiến")
LABEL("de31", "integrated", "body2", "editorial_2026_alternative",
      "Thay thế — trong đội nhỏ, việc một thành viên không thực hiện "
      "được nhiệm vụ nặng bất ngờ có thể ảnh hưởng cả đội")

# de49 largely_agree: exceptionally/unless-safety -> largely ban.
R("de49", "largely_agree", "intro", None, "intro2",
  en="Although informed adults deserve freedom to take reasonable "
     "risks, I largely agree that dangerous and extreme sports "
     "should be banned as public recreational activities: qualified "
     "supervision and safety standards reduce the danger but do not "
     "remove it, so they should not turn an exceptionally risky "
     "activity into a permitted one.",
  vi="Dù người trưởng thành có đầy đủ thông tin xứng đáng được tự do "
     "chấp nhận rủi ro hợp lý, tôi phần lớn đồng ý rằng thể thao nguy "
     "hiểm và mạo hiểm nên bị cấm như hoạt động giải trí công cộng: "
     "giám sát chuyên môn và tiêu chuẩn an toàn giảm nguy hiểm nhưng "
     "không loại bỏ nó, nên không nên biến hoạt động đặc biệt rủi ro "
     "thành hoạt động được phép.",
  idea="Lập trường phần lớn đồng ý: cấm như giải trí công cộng, giám "
       "sát giảm nhưng không xóa nguy hiểm",
  words=["banned as public recreational activities",
         "reduce the danger but do not remove it"],
  structure="Although informed adults deserve freedom to take "
            "reasonable risks, I largely agree that dangerous and "
            "extreme sports should be banned as public recreational "
            "[nội dung]: qualified supervision and safety standards "
            "reduce the danger but do not remove it, so they should "
            "not turn an exceptionally risky activity into a permitted one.")
R("de49", "largely_agree", "conclusion", None, "conclusion",
  en="I largely agree that dangerous and extreme sports should be "
     "banned as public recreation. Supervision and safety standards "
     "reduce the risk without removing it, and personal choice does "
     "not remove the costs imposed on rescuers and public services; "
     "only closed professional or scientific work, not public "
     "participation, should fall outside the ban.",
  vi="Tôi phần lớn đồng ý rằng thể thao nguy hiểm và mạo hiểm nên bị "
     "cấm như giải trí công cộng. Giám sát và tiêu chuẩn an toàn giảm "
     "rủi ro mà không loại bỏ nó, và lựa chọn cá nhân không xóa bỏ "
     "chi phí gây ra cho cứu hộ và dịch vụ công; chỉ công việc chuyên "
     "nghiệp hoặc khoa học khép kín, không phải tham gia công cộng, "
     "nên nằm ngoài lệnh cấm.",
  idea="Khép phần lớn đồng ý: cấm giải trí công cộng, an toàn không "
       "xóa rủi ro, chỉ việc chuyên nghiệp/khoa học khép kín ngoài cấm",
  words=["banned as public recreation",
         "only closed professional or scientific work"],
  structure="I largely agree that dangerous and extreme sports "
            "should be banned as public [nội dung]. Supervision and "
            "safety standards reduce the risk without removing it, "
            "and personal choice does not remove the costs imposed on "
            "rescuers and public services; only closed professional "
            "or scientific work, not public participation, should "
            "fall outside the ban.")
R("de49", "largely_agree", "body1", "editorial_2026_alternative",
  "b1_six_a_branch",
  en="Even in independently checked, closely supervised settings, a "
     "fall, equipment failure or sudden change in conditions can "
     "still kill or seriously injure a participant.",
  vi="Ngay cả ở cơ sở được kiểm tra độc lập, giám sát chặt, một cú "
     "ngã, hỏng thiết bị hoặc thay đổi điều kiện đột ngột vẫn có thể "
     "giết hoặc làm người tham gia bị thương nặng.",
  idea="Cơ chế: ngay cả cơ sở kiểm tra/giám sát chặt vẫn có thể chết/"
       "thương nặng",
  words=["independently checked, closely supervised settings",
         "still kill or seriously injure a participant"],
  structure="Even in independently checked, closely supervised "
            "[nội dung], a fall, equipment failure or sudden change "
            "in conditions can still kill or seriously injure a "
            "participant.")
R("de49", "largely_agree", "body1", "editorial_2026_alternative",
  "b1_six_a_detail",
  en="Supervision can check preparation and give feedback, but it "
     "cannot intervene in the seconds in which such an accident happens.",
  vi="Giám sát có thể kiểm tra chuẩn bị và phản hồi, nhưng không thể "
     "can thiệp trong vài giây tai nạn như vậy xảy ra.",
  idea="Cụ thể hóa: giám sát kiểm tra/phản hồi, không can thiệp kịp "
       "vài giây tai nạn",
  words=["cannot intervene in the seconds"],
  structure="Supervision can check preparation and give feedback, "
            "but it cannot intervene in the [nội dung] in which such "
            "an accident happens.")
R("de49", "largely_agree", "body1", "editorial_2026_alternative",
  "b1_six_a_result",
  en="Checked settings therefore reduce risk without removing it, "
     "which is why they should not be an exception that reopens "
     "public participation.",
  vi="Vì vậy cơ sở được kiểm tra giảm rủi ro mà không loại bỏ nó, đó "
     "là lý do chúng không nên là ngoại lệ mở lại tham gia công cộng.",
  idea="Hệ quả: cơ sở kiểm tra giảm không xóa rủi ro, không là ngoại "
       "lệ mở lại công cộng",
  words=["reduce risk without removing it",
         "not be an exception that reopens public participation"],
  structure="Checked settings therefore reduce risk without removing "
            "it, which is why they should not be an [nội dung] that "
            "reopens public participation.")
LABEL("de49", "largely_agree", "body1", "editorial_2026_alternative",
      "Thay thế — ngay cả cơ sở kiểm tra độc lập, giám sát chặt vẫn "
      "giảm mà không xóa rủi ro, nên không là ngoại lệ")
for rt in ("primary", "editorial_2026_alternative"):
    R("de49", "largely_agree", "body2", rt, "b2s1",
      en="Banning these sports as public recreation is justified "
         "because accidents can endanger rescuers and draw heavily on "
         "public services despite the precautions participants take.",
      vi="Cấm những môn này như giải trí công cộng là hợp lý vì tai "
         "nạn có thể gây nguy hiểm cho người cứu hộ và tiêu tốn nhiều "
         "dịch vụ công dù người tham gia có phòng ngừa.",
      idea="Thân chính: cấm giải trí công cộng vì nguy cho cứu hộ/"
           "dịch vụ công dù phòng ngừa",
      words=["Banning these sports as public recreation is justified",
             "endanger rescuers"],
      structure="Banning these sports as public recreation is "
                "justified because accidents can endanger [nội dung] "
                "and draw heavily on public services despite the "
                "precautions participants take.")
    R("de49", "largely_agree", "body2", rt, "b2s2",
      en="Training, licensing and equipment standards reduce "
         "preventable risk, but they cannot remove the danger that "
         "makes these sports exceptionally risky in the first place.",
      vi="Huấn luyện, cấp phép và tiêu chuẩn thiết bị giảm rủi ro "
         "phòng tránh được, nhưng không thể loại bỏ nguy hiểm khiến "
         "những môn này đặc biệt rủi ro ngay từ đầu.",
      idea="Lý do trực tiếp: tiêu chuẩn giảm rủi ro phòng tránh, không "
           "xóa nguy hiểm gốc",
      words=["reduce preventable risk",
             "cannot remove the danger"],
      structure="Training, licensing and equipment standards reduce "
                "preventable [nội dung], but they cannot remove the "
                "danger that makes these sports exceptionally risky "
                "in the first place.")

# de94 integrated: label hierarchy -> both sides integrated shares.
for rt in ("primary", "alternative"):
    R("de94", "integrated", "body1", rt, "b1s1",
      idea="Tích hợp phía A: thưởng thức gánh phần đáng kể mục đích, "
           "chuyến hấp dẫn thu hút công chúng")
LABEL("de94", "integrated", "body1", "primary",
      "Chính — phía thưởng thức, một phần đáng kể của mục đích: ví dụ "
      "bảo tàng giao thông, mô hình ga đông")
LABEL("de94", "integrated", "body1", "alternative",
      "Thay thế — phía thưởng thức, một phần đáng kể của mục đích: "
      "khách lần đầu có thể không biết bắt đầu ở đâu")
LABEL("de94", "integrated", "body2", "primary",
      "Chính — phía giáo dục, một phần đáng kể của mục đích: ví dụ "
      "hai lá thư cùng sự kiện, vị trí khác")
LABEL("de94", "integrated", "body2", "alternative",
      "Thay thế — phía giáo dục, một phần đáng kể của mục đích: bảo "
      "tàng giữ khung cửi ghi lại ai dùng, làm gì, bán ra sao")

# de151 integrated: duplicate view_b -> split by seriousness+history.
R("de151", "integrated", "intro", None, "intro2",
  en="Sentencing should split by seriousness and history: "
     "imprisonment for serious or dangerous crimes and for minor "
     "offenders who keep reoffending, and community service or "
     "rehabilitation for a first minor offence where supervision is "
     "enough.",
  vi="Kết án nên chia theo mức nghiêm trọng và tiền sử: tù cho tội "
     "nghiêm trọng hoặc nguy hiểm và cho người phạm tội nhẹ cứ tái "
     "phạm, và lao động công ích hay phục hồi cho tội nhẹ lần đầu nơi "
     "giám sát là đủ.",
  idea="Tích hợp: chia theo nghiêm trọng/tiền sử, tù cho nguy hiểm "
       "và tái phạm nhẹ, cộng đồng cho tội nhẹ lần đầu",
  words=["split by seriousness and history",
         "minor offenders who keep reoffending"],
  structure="Sentencing should split by seriousness and [nội dung]: "
            "imprisonment for serious or dangerous crimes and for "
            "minor offenders who keep reoffending, and community "
            "service or rehabilitation for a first minor offence "
            "where supervision is enough.")
R("de151", "integrated", "conclusion", None, "conclusion",
  en="Prison and alternatives each govern a substantial set of "
     "cases: custody answers serious crime and repeated minor "
     "offending, while a first minor offence is met in the community "
     "under supervision.",
  vi="Tù và hình phạt thay thế mỗi bên chi phối một tập hợp trường "
     "hợp đáng kể: giam giữ đáp ứng tội nghiêm trọng và phạm tội nhẹ "
     "lặp lại, trong khi tội nhẹ lần đầu được xử lý trong cộng đồng "
     "dưới giám sát.",
  idea="Khép tích hợp: tù cho nghiêm trọng/tái phạm nhẹ, cộng đồng "
       "cho tội nhẹ lần đầu",
  words=["each govern a substantial set of cases",
         "repeated minor offending"],
  structure="Prison and alternatives each govern a substantial set "
            "of [nội dung]: custody answers serious crime and repeated "
            "minor offending, while a first minor offence is met in "
            "the community under supervision.")
for rt in ("primary", "alternative"):
    R("de151", "integrated", "body1", rt, "b1s1",
      en="Prison must retain a substantial role, not only for serious "
         "or dangerous crimes but also when a minor offender "
         "repeatedly breaks the law.",
      vi="Tù phải giữ vai trò đáng kể, không chỉ với tội nghiêm trọng "
         "hoặc nguy hiểm mà cả khi người phạm tội nhẹ liên tục vi phạm "
         "pháp luật.",
      idea="Tích hợp phía A: tù giữ phần đáng kể, gồm tái phạm nhẹ",
      words=["Prison must retain a substantial role",
             "repeatedly breaks the law"],
      structure="Prison must retain a substantial [nội dung], not only "
                "for serious or dangerous crimes but also when a minor "
                "offender repeatedly breaks the law.")
    R("de151", "integrated", "body1", rt, "b1s2",
      en="A certain custodial sentence for repeat minor offending "
         "deters further offences and shows that alternatives are a "
         "first chance, not a permanent exemption from prison.",
      vi="Án giam giữ chắc chắn cho phạm tội nhẹ lặp lại răn đe tội "
         "tiếp theo và cho thấy hình phạt thay thế là cơ hội đầu tiên, "
         "không phải miễn trừ tù vĩnh viễn.",
      idea="Lý do trực tiếp: tù chắc chắn cho tái phạm nhẹ, thay thế "
           "là cơ hội đầu không miễn trừ vĩnh viễn",
      words=["certain custodial sentence for repeat minor offending",
             "not a permanent exemption from prison"],
      structure="A certain custodial sentence for repeat minor "
                "offending deters further offences and shows that "
                "alternatives are a first chance, not a permanent "
                "[nội dung] from prison.")
    R("de151", "integrated", "body2", rt, "b2s1",
      en="For a first minor offence where supervision is enough, "
         "alternative punishments can address the root causes of "
         "offending.",
      vi="Với tội nhẹ lần đầu nơi giám sát là đủ, hình phạt thay thế "
         "có thể xử lý nguyên nhân gốc của hành vi phạm tội.",
      idea="Tích hợp phía B: thay thế cho tội nhẹ lần đầu khi giám sát đủ",
      words=["first minor offence where supervision is enough",
             "address the root causes of offending"],
      structure="For a first minor offence where supervision is "
                "enough, alternative punishments can address the root "
                "[nội dung] of offending.")
R("de151", "integrated", "body1", "primary", "b1_six_p_branch",
  en="Two people convicted of similar minor offences may therefore "
     "receive different sanctions when one is a first offender and "
     "the other keeps reoffending.",
  vi="Vì vậy hai người bị kết án tội nhẹ tương tự có thể nhận chế "
     "tài khác nhau khi một người phạm lần đầu và người kia cứ tái phạm.",
  idea="Cơ chế: tội nhẹ tương tự, chế tài khác theo lần đầu/tái phạm",
  words=["similar minor offences",
         "one is a first offender and the other keeps reoffending"],
  structure="Two people convicted of similar minor offences may "
            "therefore receive different [nội dung] when one is a "
            "first offender and the other keeps reoffending.")
R("de151", "integrated", "body1", "primary", "b1_six_p_detail",
  en="The difference is predictable in advance: a first minor "
     "offence brings a supervised community sentence, and repeated "
     "minor offending brings custody.",
  vi="Khác biệt dự đoán được trước: tội nhẹ lần đầu mang án cộng đồng "
     "có giám sát, và phạm tội nhẹ lặp lại mang giam giữ.",
  idea="Cụ thể hóa: dự đoán được, lần đầu cộng đồng, lặp lại giam giữ",
  words=["difference is predictable in advance",
         "repeated minor offending brings custody"],
  structure="The difference is predictable in advance: a first minor "
            "offence brings a supervised community sentence, and "
            "repeated minor offending brings [nội dung].")
R("de151", "integrated", "body1", "primary", "b1_six_p_result",
  en="That predictability treats comparable histories alike while "
     "still reserving prison for those who have already had a "
     "community chance.",
  vi="Khả năng dự đoán đó đối xử như nhau với tiền sử tương tự đồng "
     "thời vẫn dành tù cho người đã có cơ hội cộng đồng.",
  idea="Hệ quả: tiền sử tương tự như nhau, tù dành người đã có cơ hội",
  words=["treats comparable histories alike",
         "already had a community chance"],
  structure="That predictability treats comparable histories alike "
            "while still reserving prison for those who have already "
            "had a community [nội dung].")
R("de151", "integrated", "body1", "alternative", "b1_six_a_detail",
  en="When community sanctions have already been tried and the "
     "offending continues, custody creates a more serious deterrent "
     "than another easily dismissed penalty.",
  vi="Khi chế tài cộng đồng đã được thử và hành vi phạm tội vẫn tiếp "
     "diễn, giam giữ tạo răn đe nghiêm túc hơn một hình phạt dễ bỏ qua nữa.",
  idea="Cụ thể hóa: cộng đồng đã thử mà vẫn phạm, giam giữ răn đe hơn",
  words=["community sanctions have already been tried",
         "more serious deterrent"],
  structure="When community sanctions have already been tried and "
            "the offending continues, custody creates a more serious "
            "[nội dung] than another easily dismissed penalty.")
R("de151", "integrated", "body1", "alternative", "b1_six_a_result",
  en="Prison therefore remains a real part of the response to minor "
     "crime, reached by repetition rather than imposed on every "
     "first offence.",
  vi="Vì vậy tù vẫn là phần thực của đáp ứng với tội nhẹ, đạt tới qua "
     "lặp lại thay vì áp đặt lên mọi tội lần đầu.",
  idea="Hệ quả: tù là phần thực với tội nhẹ qua lặp lại, không mọi lần đầu",
  words=["reached by repetition",
         "rather than imposed on every first offence"],
  structure="Prison therefore remains a real part of the response to "
            "minor crime, reached by repetition rather than imposed "
            "on every first [nội dung].")
R("de151", "integrated", "body2", "primary", "b2_six_p_branch",
  en="For a first minor offence, a court could require a fixed "
     "number of hours of supervised work that benefits the community.",
  vi="Với tội nhẹ lần đầu, tòa có thể yêu cầu số giờ cố định lao "
     "động có giám sát mang lợi cho cộng đồng.",
  idea="Cơ chế: tội nhẹ lần đầu, tòa áp số giờ lao động có giám sát",
  words=["first minor offence",
         "fixed number of hours of supervised work"],
  structure="For a first minor offence, a court could require a "
            "fixed number of hours of supervised [nội dung] that "
            "benefits the community.")
LABEL("de151", "integrated", "body1", "primary",
      "Chính — tội nhẹ tương tự nhận chế tài khác theo lần đầu hay "
      "tái phạm, dự đoán được trước")
LABEL("de151", "integrated", "body1", "alternative",
      "Thay thế — người liên tục vi phạm nhẹ xem phạt nhỏ như chi phí "
      "thường lệ, cộng đồng đã thử mà vẫn phạm thì giam giữ")

# ================================================================
# (2) E blocking
# ================================================================
CUE("limited and cultural value", "budgets are limited", de="de155")
CUE("Expensive commissions chosen",
    "Expensive commissions chosen without public support", de="de155")
CUE("regardless of harm", "regardless of harm or preference", de="de150")
CUE("enforced regardless of harm",
    "enforced regardless of harm or preference", de="de150")
CUE("run over the years",
    "cheaper to run over the years it will be used", de="de77")
# de77 price cut: complete without duplicating the subset cue.
for path, r in _all_recs("de77"):
    if "lifetime fuel costs alongside the purchase" in r["words"]:
        _set(path, r, "words",
             ["more reason to compare lifetime fuel costs",
              "alongside the purchase price"])
        touched.append((path, r))
# de5 heatwave label/idea gist.
R("de5", "largely_agree", "body1", "editorial_2026_alternative",
  "b1_six_a_branch",
  idea="Giới hạn: thích ứng tại chỗ với tác động sóng nhiệt, không "
       "xử lý nguyên nhân toàn cầu")
R("de5", "largely_disagree", "body2", "editorial_2026_alternative",
  "b2_six_a_branch",
  idea="Minh họa: thích ứng tại chỗ với tác động sóng nhiệt, không "
       "xử lý nguyên nhân toàn cầu")
LABEL("de5", "largely_agree", "body1", "editorial_2026_alternative",
      "Thay thế — thích ứng tại chỗ với tác động sóng nhiệt, không "
      "xử lý nguyên nhân toàn cầu")
LABEL("de5", "largely_disagree", "body2", "editorial_2026_alternative",
      "Thay thế — thích ứng tại chỗ với tác động sóng nhiệt, không "
      "xử lý nguyên nhân toàn cầu")

# ================================================================
# (3) Corpus-scan hand fixes
# ================================================================
# Stronger subgroup -> general ranking.
R("de81", "view_b_stronger", "intro", None, "intro2",
  en="Although hard work and determination are major drivers of "
     "success, I give more weight in general to money and appearance, "
     "because costs and first impressions decide who is considered "
     "for an opportunity at all.",
  vi="Dù chăm chỉ và quyết tâm là động lực lớn của thành công, tôi "
     "coi tiền và ngoại hình quan trọng hơn nói chung, vì chi phí và "
     "ấn tượng đầu quyết định ai được cân nhắc cho một cơ hội.",
  idea="Lập trường B: tiền/ngoại hình quan trọng hơn nói chung vì "
       "quyết định được cân nhắc",
  words=["give more weight in general to money and appearance",
         "decide who is considered for an opportunity"],
  structure="Although hard work and determination are major drivers "
            "of success, I give more weight in general to money and "
            "appearance, because costs and first impressions decide "
            "who is considered for an [nội dung] at all.")
R("de81", "view_b_stronger", "conclusion", None, "conclusion",
  en="I give greater weight in general to advantages that determine "
     "access: money and appearance decide whose work is seen at all, "
     "while hard work matters only once that first opportunity has "
     "been secured.",
  vi="Tôi coi lợi thế quyết định tiếp cận quan trọng hơn nói chung: "
     "tiền và ngoại hình quyết định công việc của ai được nhìn thấy, "
     "trong khi chăm chỉ chỉ quan trọng khi cơ hội đầu tiên đã được "
     "bảo đảm.",
  idea="Khép lập luận B: lợi thế tiếp cận quan trọng hơn nói chung",
  words=["greater weight in general to advantages that determine access",
         "decide whose work is seen at all"],
  structure="I give greater weight in general to advantages that "
            "determine [nội dung]: money and appearance decide whose "
            "work is seen at all, while hard work matters only once "
            "that first opportunity has been secured.")
R("de146", "view_b_stronger", "conclusion", None, "conclusion",
  en="I give priority in general to urgent needs on Earth: the "
     "search can still have scientific value, but its scale should "
     "reflect how much must be given up and what usable evidence it "
     "is expected to produce.",
  vi="Tôi ưu tiên nhu cầu cấp thiết trên Trái Đất nói chung: việc "
     "tìm kiếm vẫn có thể có giá trị khoa học, nhưng quy mô của nó "
     "nên phản ánh điều phải từ bỏ và chứng cứ dùng được kỳ vọng tạo ra.",
  idea="Khép lập luận B: ưu tiên Trái Đất nói chung, quy mô tìm kiếm "
       "theo chi phí cơ hội/chứng cứ",
  words=["give priority in general to urgent needs on Earth",
         "how much must be given up"],
  structure="I give priority in general to urgent needs on Earth: "
            "the search can still have scientific [nội dung], but its "
            "scale should reflect how much must be given up and what "
            "usable evidence it is expected to produce.")
R("de19", "view_b_stronger", "intro", None, "intro2",
  en="Although international contact creates economic opportunities "
     "and mutual understanding, I give greater weight in general to "
     "the risk of cultural loss, because global firms and dominant "
     "languages tend to displace local alternatives.",
  vi="Dù tiếp xúc quốc tế tạo cơ hội kinh tế và hiểu biết lẫn nhau, "
     "tôi coi rủi ro mất văn hóa quan trọng hơn nói chung, vì doanh "
     "nghiệp toàn cầu và ngôn ngữ chi phối có xu hướng thay thế lựa "
     "chọn địa phương.",
  idea="Lập trường B: rủi ro mất văn hóa quan trọng hơn nói chung",
  words=["give greater weight in general to the risk of cultural loss",
         "tend to displace local alternatives"],
  structure="Although international contact creates economic "
            "opportunities and mutual understanding, I give greater "
            "weight in general to the risk of cultural [nội dung], "
            "because global firms and dominant languages tend to "
            "displace local alternatives.")
R("de19", "view_b_stronger", "conclusion", None, "conclusion",
  en="International contact can open markets and encourage mutual "
     "understanding, but I give greater weight in general to the "
     "risk of cultural loss, because global competition makes it "
     "harder for communities to keep local practices alive.",
  vi="Tiếp xúc quốc tế có thể mở thị trường và khuyến khích hiểu "
     "biết lẫn nhau, nhưng tôi coi rủi ro mất văn hóa quan trọng hơn "
     "nói chung, vì cạnh tranh toàn cầu khiến cộng đồng khó giữ thực "
     "hành địa phương sống động hơn.",
  idea="Khép lập luận B: rủi ro mất văn hóa quan trọng hơn nói chung",
  words=["give greater weight in general to the risk of cultural loss",
         "keep local practices alive"],
  structure="International contact can open markets and encourage "
            "mutual understanding, but I give greater weight in "
            "general to the risk of cultural [nội dung], because "
            "global competition makes it harder for communities to "
            "keep local practices alive.")
R("de150", "view_b_stronger", "conclusion", None, "conclusion",
  en="I give priority in general to individual freedom: shared "
     "customs can still support belonging and learning, and allowing "
     "people to adapt them can preserve what remains valuable, but a "
     "traditional expectation should not shape a young person's "
     "lasting choices for them.",
  vi="Tôi ưu tiên tự do cá nhân nói chung: tập quán chung vẫn có thể "
     "hỗ trợ cảm giác thuộc về và học hỏi, và cho phép mọi người thích "
     "ứng chúng có thể giữ điều còn giá trị, nhưng kỳ vọng truyền "
     "thống không nên định hình lựa chọn lâu dài của người trẻ thay họ.",
  idea="Khép lập luận B: tự do cá nhân ưu tiên nói chung, tập quán "
       "thích ứng giữ phần giá trị",
  words=["give priority in general to individual freedom",
         "should not shape a young person's lasting choices"],
  structure="I give priority in general to individual [nội dung]: "
            "shared customs can still support belonging and learning, "
            "and allowing people to adapt them can preserve what "
            "remains valuable, but a traditional expectation should "
            "not shape a young person's lasting choices for them.")
# Cue complement / coordinated-object completions.
CUE("judge decisions made", "judge decisions made on their behalf")
CUE("verified record used",
    "verified record used by its authorised support staff")
CUE("ceremonial object taken", "ceremonial object taken without consent")
CUE("create shortages first and reductions",
    "create shortages first and reductions only later")
CUE("unsuitable for an equal role in a country's police",
    "unsuitable for an equal role in a country's police or military forces")
CUE("depicts a routine", "depicts a routine or an unusual event")
CUE("compare available alternatives",
    "compare available alternatives and the emissions avoided")
CUE("damages both the players themselves",
    "damages both the players themselves and the wider community")
CUE("a reason to move", "a reason to move and a chance to cooperate")
CUE("realistic goal", "realistic goal and a reason to continue practising")
CUE("predictable hours",
    "predictable hours or a credible chance to take on more demanding work",
    de="de80")
CUE("missed appointment", "missed appointment or an unnecessary trip")
CUE("sole measure of self-worth",
    "sole measure of self-worth or the only route to recognition")
CUE("provides justice to victims",
    "provides justice to victims and their families")
CUE("current event", "current event or an older incident")
CUE("trust one another", "trust one another and the state")
CUE("additional land for housing",
    "additional land for housing and the roads")
CUE("a fuller account of the event",
    "a fuller account of the event and its consequences")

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
    print("round39_hand2026: FAILED checks")
    for b in bad + missing:
        print(" ", b)
    sys.exit(1)
for fn in FILES:
    if not DRY:
        (ROOT / fn).write_text(
            json.dumps(DATA[fn], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")
print(f"round39_hand2026: {len(changes)} field changes, "
      f"{len(seen)} records touched"
      + (" (dry-run)" if DRY else ""))
for c in changes:
    print(" ", c)
