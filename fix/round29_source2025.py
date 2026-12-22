#!/usr/bin/env python3
"""Round-29 SOURCE-2025 fixes.  Owns ONLY 2025.json (+ this script).
Does not touch academic-v2.json / language-lab.js / index.html /
check.js / docs and does not commit: the integrator syncs overlay
slots from these source edits and adds the JS function mapping for
the new 'Khuyen nghi' title (see below).  Prints changed slots by
field (for that sync) and detector counts before/after.

Stance differentiation (EN+VI+idea+words+structure):
- de55 view_b_stronger intro2 carried the integrated position
  ('accepting common standards only where...'); removed, so view_b
  is purely national laws reflecting distinct values, distinct from
  integrated (international standards for cross-border/basic rights
  + locally determined domestic law).
- de67 view_a_stronger was integrated in disguise ('basic
  protection' for all + conclusion 'highly threatened species need
  greater resources'); now all wild animals deserve protection
  (intro2, body2 head in both routes, conclusion), not basic-for-
  all plus greater-for-threatened.  Integrated keeps basic+greater.

Titles:
- de27 body2 primary b2s4 'Tong hop hai phia' is a recommendation
  ('should therefore report more positive stories'), not a
  synthesis -> 'Khuyen nghi'.  The alt-route twin (distinct_3,
  'Editors should instead give...', titled 'Co che') is the same
  class -> also 'Khuyen nghi'.  NEW TITLE: language-lab.js
  FUNCTION_TABLE has no recommendation function yet; integrator/JS
  must map body1|body2 'Khuyen nghi' (suggested fn 'recommendation',
  relation 'solution') or it falls back to unknown.
- de38 largely_agree body1 primary b1s3 'Co che' states a limit
  ('can reduce other risks, but they do not remove the danger...')
  -> 'Gioi han/dieu kien' (its idea already said so).
- de3 Minh hoa x3: the two primary-route illustration sentences
  titled 'Minh hoa' had no example marker (medical school x3
  copies, manufacturer x3 copies); both sets now open 'For
  example,' / 'Vi du,' in EN+VI+structure (6 records).
- Solution heads: problem-solution prompts in 2025 (de6, de26,
  de31, de68, de85, de100, de107, de109, de111, de114, de115)
  had body2 solution heads titled plain 'Luan diem chinh';
  retitled 'Luan diem chinh (giai phap)', the 2026 source
  convention (prefix already maps to topic_sentence in JS).
  de29 punishment head left plain (recommendation, not solution).

Alt minors (words/idea/VI) de17/de108/de33/de73/de81/de52/de62/
de82/de53/de89/de29/de107/de1/de37 (de104 is 2026, skipped):
VI calques/mistranslations fixed by exact substring in VI + idea
+ route_labels within the topic (shared copies stay in sync);
truncated ideas restored (de108 climate/trade heads, de62 global
business, de89 road/bus heads, de107 rent controls, de33 missing
'Vi'); spliced/dangling words cues replaced with clean verbatim
cues; cue order sorted to EN order in those topics (+ de3/de27/
de38/de55/de67 touched records).  de37 structure/knowledge: the
acknowledge-the-gravity alt mechanism kept its structure (frame
is sound) but its lone cue 'offence' taught nothing; cue is now
'acknowledge the gravity' + 'under eighteen', and the VI
'penalties that acknowledge' calque is fixed topic-wide.

Corpus scan, duplicate primary=alt routes (2025, printed):
exact EN-sequence duplicate route pairs within a stance/body = 0
before and after; primary-vs-alt exact = 0; max shared sentences
4 (de4/de42/de60 integrated/disagree body2, shared head+example/
synthesis by design, distinct mechanism) -- no route is a copy.

Idempotent: exact-old-value sets, substring replaces, cue
replacements and order sort are all stable on re-run.
"""
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "2025.json").read_text(encoding="utf-8"))
counts = collections.Counter()
changes = []          # (path, field) en/vi/title/label for sync
aux_changed = set()   # (path, field) idea/words/structure
warnings = []
DRY = "--dry-run" in sys.argv


def records(de=None):
    for d, topic in DATA.items():
        if de and d != de:
            continue
        for st, sv in topic["stances"].items():
            for sec, val in sv.items():
                if sec in ("route_labels", "route_guidance"):
                    continue
                if sec in ("intro", "conclusion"):
                    for slot, rec in val.items():
                        yield f"{d}/{st}/{sec}/{slot}", rec
                else:
                    for rt, slots in val.items():
                        for slot, rec in slots.items():
                            yield f"{d}/{st}/{sec}/{rt}/{slot}", rec


def set_field(path, rec, field, new):
    if rec[field] != new:
        rec[field] = new
        counts[field] += 1
        if field in ("en", "vi", "title", "label"):
            changes.append((path, field))
        else:
            aux_changed.add((path, field))


def replace_in_topic(de, pairs):
    """Exact substring replaces in VI + idea + route_labels."""
    for path, rec in records(de):
        for field in ("vi", "idea"):
            new = rec[field]
            for old, repl in pairs:
                new = new.replace(old, repl)
            set_field(path, rec, field, new)
    for st, sv in DATA[de]["stances"].items():
        for sec, labs in sv.get("route_labels", {}).items():
            for rt, label in labs.items():
                new = label
                for old, repl in pairs:
                    new = new.replace(old, repl)
                if new != label:
                    labs[rt] = new
                    counts["label"] += 1
                    changes.append(
                        (f"{de}/{st}/route_labels/{sec}/{rt}", "label"))


def replace_cues(de, cue_map):
    """Exact words-cue replacement (value = list) within a topic."""
    for path, rec in records(de):
        if any(w in cue_map for w in rec["words"]):
            new = []
            for w in rec["words"]:
                new.extend(cue_map.get(w, [w]))
            set_field(path, rec, "words", new)


def sort_cues(de):
    for path, rec in records(de):
        en = rec["en"].lower()
        keyed = [(en.find(w.lower()), i, w)
                 for i, w in enumerate(rec["words"])]
        if any(k[0] < 0 for k in keyed):
            warnings.append(f"cue not in EN {path} {rec['words']}")
            continue
        set_field(path, rec, "words",
                  [w for _, _, w in sorted(keyed)])


def set_record(de, st, sec, rt, slot, **fields):
    sv = DATA[de]["stances"][st]
    rec = sv[sec][slot] if rt == "-" else sv[sec][rt][slot]
    path = f"{de}/{st}/{sec}/{slot}" if rt == "-" \
        else f"{de}/{st}/{sec}/{rt}/{slot}"
    for field, new in fields.items():
        set_field(path, rec, field, new)


def retitle_by_en(de, en, old_title, new_title):
    for path, rec in records(de):
        if rec["en"] == en and rec["title"] in (old_title, new_title):
            set_field(path, rec, "title", new_title)
            if rec["idea"].startswith(old_title + ":"):
                set_field(path, rec, "idea",
                          new_title + rec["idea"][len(old_title):])


# ------------------------------------------------- stance differentiation
def de55():
    set_record(
        "de55", "view_b_stronger", "intro", "-", "intro2",
        en="Although a single global legal system might simplify "
           "cross-border cooperation, I believe each country should "
           "retain its own laws so that legal frameworks reflect its "
           "distinct cultural, historical and social values.",
        vi="Dù một hệ thống pháp luật toàn cầu duy nhất có thể đơn "
           "giản hóa hợp tác xuyên biên giới, tôi tin mỗi quốc gia "
           "nên giữ luật riêng để khuôn khổ pháp lý phản ánh các "
           "giá trị văn hóa, lịch sử và xã hội riêng biệt của nước đó.",
        idea="Lập trường của bài: Dù một hệ thống pháp luật toàn cầu "
             "duy nhất có thể đơn giản hóa hợp tác xuyên biên giới, "
             "tôi tin mỗi quốc gia nên giữ luật riêng để khuôn khổ "
             "pháp lý phản ánh các giá trị văn hóa, lịch sử và xã "
             "hội riêng biệt của nước đó",
        words=["retain its own laws",
               "distinct cultural, historical and social values"],
        structure="Although a single global legal [nội dung] might "
                  "simplify [nội dung], I believe each [nội dung] "
                  "should retain its own laws so that legal "
                  "frameworks reflect its distinct cultural, "
                  "historical and social values.")


def de67():
    set_record(
        "de67", "view_a_stronger", "intro", "-", "intro2",
        en="While some argue that limited conservation resources "
           "should focus on species at imminent risk of extinction, "
           "I believe all wild animals deserve protection because "
           "species are interconnected within ecosystems.",
        vi="Dù một số người cho rằng nguồn lực bảo tồn hạn chế nên "
           "tập trung vào các loài sắp tuyệt chủng, tôi tin mọi động "
           "vật hoang dã cần được bảo vệ vì các loài có quan hệ phụ "
           "thuộc trong hệ sinh thái.",
        idea="Lập trường của bài: Dù một số người cho rằng nguồn lực "
             "bảo tồn hạn chế nên tập trung vào các loài sắp tuyệt "
             "chủng, tôi tin mọi động vật hoang dã cần được bảo vệ "
             "vì các loài có quan hệ phụ thuộc trong hệ sinh thái",
        words=["deserve protection", "interconnected within ecosystems"],
        structure="While some argue that limited [nội dung] resources "
                  "should focus on species at imminent [nội dung] of "
                  "[nội dung], I believe all [nội dung] animals "
                  "deserve protection because species are "
                  "interconnected within ecosystems.")
    for path, rec in records("de67"):
        if path.startswith("de67/view_a_stronger/body2/") and \
                rec["en"].startswith(
                    "I believe all wild animals deserve"):
            set_field(path, rec, "en",
                      "I believe all wild animals deserve protection "
                      "because species are interconnected within "
                      "ecosystems.")
            set_field(path, rec, "vi",
                      "Tôi cho rằng mọi động vật hoang dã cần được "
                      "bảo vệ vì các loài có quan hệ phụ thuộc trong "
                      "hệ sinh thái.")
            set_field(path, rec, "idea",
                      "Mọi động vật hoang dã cần được bảo vệ vì các "
                      "loài có quan hệ phụ thuộc trong hệ sinh thái")
            set_field(path, rec, "words",
                      ["deserve protection",
                       "interconnected within ecosystems"])
            set_field(path, rec, "structure",
                      "I believe all [nội dung] animals deserve "
                      "protection because species are interconnected "
                      "within ecosystems.")
    set_record(
        "de67", "view_a_stronger", "conclusion", "-", "conclusion",
        en="On balance, all wild animals deserve protection because "
           "they belong to interconnected ecological networks, rather "
           "than protection being reserved only for species already "
           "close to extinction.",
        vi="Xét tổng thể, mọi động vật hoang dã cần được bảo vệ vì "
           "chúng thuộc những mạng lưới sinh thái có quan hệ phụ "
           "thuộc, thay vì chỉ bảo vệ những loài đã gần tuyệt chủng.",
        idea="Mọi động vật hoang dã cần được bảo vệ vì chúng thuộc "
             "những mạng lưới sinh thái có quan hệ phụ thuộc, thay "
             "vì chỉ bảo vệ những loài đã gần tuyệt chủng",
        words=["deserve protection", "ecological networks"],
        structure="On balance, all [nội dung] animals deserve "
                  "protection because they belong to interconnected "
                  "ecological networks, rather than protection being "
                  "reserved only for species already close to "
                  "extinction.")


# ---------------------------------------------------------------- titles
def titles():
    retitle_by_en(
        "de27",
        "News organisations should therefore report more positive "
        "stories instead of part of this negative coverage: credible "
        "reports of solutions and improvements show audiences what "
        "responses work and keep public understanding proportionate.",
        "Tổng hợp hai phía", "Khuyến nghị")
    retitle_by_en(
        "de27",
        "Editors should instead give credible positive developments "
        "regular prominence, because solution stories attract "
        "sustained attention when they affect readers' own "
        "communities.",
        "Cơ chế", "Khuyến nghị")
    retitle_by_en(
        "de38",
        "Stricter traffic laws, better driver training and safer "
        "infrastructure can reduce other risks, but they do not "
        "remove the danger of allowing the youngest teenagers to "
        "drive independently.",
        "Cơ chế", "Giới hạn/điều kiện")
    # de3 Minh hoa x3 x2 sets: add the example marker.
    for old_en, new_en, old_vi, new_vi in [
        ("A medical school cannot expand student numbers safely "
         "without enough specialist lecturers, laboratories and "
         "supervised hospital placements.",
         "For example, a medical school cannot expand student "
         "numbers safely without enough specialist lecturers, "
         "laboratories and supervised hospital placements.",
         "Một trường y không thể tăng số lượng sinh viên",
         "Ví dụ, một trường y không thể tăng số lượng sinh viên"),
        ("A manufacturer that cannot recruit trained technicians may "
         "leave machinery idle even while degree-holders struggle "
         "to find suitable work.",
         "For example, a manufacturer that cannot recruit trained "
         "technicians may leave machinery idle even while "
         "degree-holders struggle to find suitable work.",
         "Một nhà máy không tuyển được kỹ thuật viên",
         "Ví dụ, một nhà máy không tuyển được kỹ thuật viên"),
    ]:
        for path, rec in records("de3"):
            if rec["en"] in (old_en, new_en) and \
                    rec["title"] == "Minh họa":
                set_field(path, rec, "en", new_en)
                if old_vi in rec["vi"]:
                    set_field(path, rec, "vi",
                              rec["vi"].replace(old_vi, new_vi))
                if not rec["structure"].startswith("For example,"):
                    s = rec["structure"]
                    set_field(path, rec, "structure",
                              "For example, " + s[0].lower() + s[1:])
    # Solution heads (2026 convention).
    for de in ("de6", "de26", "de31", "de68", "de85", "de100",
               "de107", "de109", "de111", "de114", "de115"):
        for st, sv in DATA[de]["stances"].items():
            for rt, slots in sv["body2"].items():
                slot, rec = next(iter(slots.items()))
                if rec["title"] in ("Luận điểm chính",
                                    "Luận điểm chính (giải pháp)"):
                    path = f"{de}/{st}/body2/{rt}/{slot}"
                    set_field(path, rec, "title",
                              "Luận điểm chính (giải pháp)")
                    if rec["idea"].startswith("Luận điểm chính:"):
                        set_field(
                            path, rec, "idea",
                            "Luận điểm chính (giải pháp):"
                            + rec["idea"][len("Luận điểm chính:"):])


# ------------------------------------------------------------ alt minors
ALT = {
    "de17": ([
        ("một huyện xa không có nhà máy lớn",
         "một khu vực xa xôi không có nhà máy lớn"),
        ("Cung cấp tự nguyện bởi doanh nghiệp cũng là nền tảng không "
         "đáng tin cho một dịch vụ công",
         "Việc doanh nghiệp tự nguyện cung cấp cũng là nền tảng "
         "không đáng tin cậy cho một dịch vụ công"),
        ("có thể mất nhân viên, bảo dưỡng hoặc giờ mở cửa",
         "có thể bị cắt nhân viên và bảo dưỡng, hoặc phải rút ngắn "
         "giờ mở cửa"),
        ("tài trợ cơ sở vật chất theo nhu cầu",
         "cấp kinh phí cho cơ sở theo nhu cầu"),
        ("nơi doanh nghiệp có lãi tình cờ đặt trụ sở",
         "nơi các doanh nghiệp có lãi tình cờ đặt cơ sở"),
    ], {
        "neighbourhood youth club book": ["neighbourhood youth club"],
        "ties access to where profitable firms happen":
            ["profitable firms happen to be based"],
        "withdraw support when its own priorities":
            ["withdraw support"],
    }),
    "de108": ([
        ("cơ chế tài chính tiếp tục sau khi đổi chính phủ",
         "cơ chế tài chính vẫn tiếp tục áp dụng sau khi đổi chính phủ"),
        ("làm suy giảm tuân thủ", "làm giảm mức tuân thủ"),
        ("Trao đổi thông tin sớm giữa chính phủ có thể",
         "Trao đổi thông tin sớm giữa các chính phủ có thể"),
        ("giảm tổn hại tránh được",
         "giảm tổn hại có thể tránh được"),
        ("Lý do trực tiếp: Đại dịch và khủng hoảng kinh tế vượt qua",
         "Lý do trực tiếp: Biến đổi khí hậu, đại dịch và khủng "
         "hoảng kinh tế vượt qua"),
        ("Lý do trực tiếp: Hiệp ước ngoại giao và liên minh quân sự",
         "Lý do trực tiếp: Hiệp định thương mại, hiệp ước ngoại "
         "giao và liên minh quân sự"),
        ("doanh nghiệp phụ thuộc quy tắc thương mại dễ dự đoán",
         "doanh nghiệp phụ thuộc vào quy tắc thương mại dễ dự đoán"),
    ], {
        "today’s interconnected environmental":
            ["interconnected environmental and economic challenges"],
        "without modern global supply": ["modern global supply chains"],
        "trust each other share information": ["trust each other"],
        "predictable trade rules when their products require components":
            ["predictable trade rules"],
        "can help manufacturers schedule shipments":
            ["schedule shipments of parts"],
        "Domestic politics further": ["Domestic politics"],
        "energy firms oppose": ["energy firms"],
        "determine whether former opponents":
            ["rebuild trust or return to conflict"],
    }),
    "de33": ([
        ("là đáp án cho những điều kiện không còn tồn tại",
         "là cách ứng phó với những điều kiện không còn tồn tại"),
        ("một số ý tưởng truyền thống của thế hệ lớn tuổi",
         "một số quan niệm truyền thống của thế hệ lớn tuổi"),
        ("Hệ quả: Thế chạy theo danh tiếng đơn thuần",
         "Hệ quả: Vì thế chạy theo danh tiếng đơn thuần"),
        ("một khẳng định sức khỏe tự tin nhưng sai",
         "một thông tin sức khỏe nghe có vẻ chắc chắn nhưng sai"),
        ("sẽ phản tác dụng đúng nơi đời sống hiện đại đòi hỏi đọc "
         "bối cảnh mới",
         "sẽ gây tác dụng ngược đúng nơi đời sống hiện đại đòi hỏi "
         "đọc bối cảnh mới"),
        ("sự vâng lời uy quyền thừa hưởng chủ động ngăn cản",
         "thói quen vâng lời uy quyền thừa hưởng lại chủ động ngăn cản"),
    ], {
        "family traditions give younger": ["family traditions"],
        "traditional meal together gives": ["traditional meal together"],
        "conversations give cultural identity": ["cultural identity"],
        "community celebrates particular events":
            ["celebrates particular events"],
    }),
    "de73": ([
        ("mua đôi giày giống nhiều bạn cùng lớp",
         "mua đôi giày thể thao giống nhiều bạn cùng lớp"),
        ("vào những ngày thứ Sáu mặc tự do",
         "vào những ngày thứ Sáu được mặc thoải mái"),
        ("Nền tảng số tăng cường xu hướng bắt chước",
         "Nền tảng số khuếch đại xu hướng bắt chước"),
        ("bắt chước việc mua dù không có nhu cầu thực tế",
         "mua theo dù không có nhu cầu thực tế"),
    ], {
        "therefore produce similar purchases":
            ["produce similar purchases"],
        "each additional purchase gives undecided shoppers":
            ["undecided shoppers"],
        "choice first seen": ["first seen among a few creators"],
        "clips showing several creators": ["several creators"],
        "viewers copy what they see": ["copy what they see"],
        "Once enough members adopt": ["enough members adopt a style"],
        "shoppers cannot easily assess the quality":
            ["assess the quality of unfamiliar goods"],
    }),
    "de81": ([
        ("ngăn cản tiêu thụ và tạo doanh thu cho các chương trình",
         "làm giảm tiêu dùng và tạo nguồn thu cho các chương trình"),
        ("Phiếu hỗ trợ mua rau quả có mục tiêu có thể giảm rào cản",
         "Phiếu trợ giá rau quả nhắm đúng đối tượng có thể giảm "
         "rào cản"),
        ("giảm lượng đường tiếp xúc ngay cả khi",
         "giảm lượng đường tiêu thụ ngay cả khi"),
        ("dù kiến thức thực phẩm và sẵn có vẫn ảnh hưởng gia đình "
         "mua gì",
         "dù kiến thức dinh dưỡng và nguồn cung sẵn có vẫn ảnh "
         "hưởng quyết định mua của gia đình"),
        ("Tiếp cận vừa túi tiền hơn làm lựa chọn lành mạnh khả thi",
         "Khả năng mua dễ hơn khiến lựa chọn lành mạnh khả thi"),
    ], {}),
    "de52": ([
        ("dành hàng giờ lướt màn hình thay vì tương tác",
         "dành hàng giờ lướt mạng xã hội thay vì tương tác"),
        ("Một học sinh ở huyện xa có thể tải bài tập",
         "Một học sinh ở vùng xa có thể tải bài tập"),
        ("lợi ích phụ thuộc vào dữ liệu mạng giá hợp lý",
         "lợi ích phụ thuộc vào gói dữ liệu giá phải chăng"),
        ("nguồn tin trực tuyến liên tục cạnh tranh",
         "bảng tin trực tuyến liên tục cạnh tranh"),
        ("quay sang tin nhắn hay nguồn tin trực tuyến",
         "quay sang tin nhắn hay bảng tin trực tuyến"),
        ("tại những cộng đồng thiếu hạ tầng trực tiếp",
         "tại những cộng đồng thiếu hạ tầng vật chất"),
        ("sự chú ý bị chia sẻ và người đang có mặt trực tiếp có "
         "thể nhận được ít sự quan tâm hơn những liên lạc vắng mặt",
         "sự chú ý bị phân tán và người đang có mặt trực tiếp có "
         "thể nhận được ít sự quan tâm hơn người liên lạc ở xa"),
        ("khoảng thời gian không thiết bị, để liên lạc khẩn cấp",
         "khoảng thời gian không dùng thiết bị, để liên lạc khẩn cấp"),
        ("dành thời gian không thiết bị cho công việc",
         "dành khoảng thời gian không dùng thiết bị cho công việc"),
        ("vẫn có thể giữ việc học trực tuyến và liên lạc với bạn bè",
         "vẫn có thể duy trì việc học trực tuyến và liên lạc với "
         "bạn bè"),
        ("kéo dài yêu cầu vào mọi buổi tối",
         "kéo yêu cầu công việc vào mọi buổi tối"),
    ], {
        "mobile messaging allows everyday decisions":
            ["mobile messaging"],
        "conversation short": ["cut the conversation short"],
        "shared meal answering separate chats": ["shared meal"],
        "never fully switch": ["never fully switch off"],
        "help workers acquire practical skills in short intervals":
            ["acquire practical skills"],
        "make participation": ["participation in local markets"],
        "can help small operators reach a wider market":
            ["reach a wider market"],
        "make career development more realistic for adults":
            ["career development"],
        "initial travel required to obtain basic advice":
            ["initial travel"],
        "make routine payments possible for residents":
            ["routine payments"],
        "conditions still require examination":
            ["still require examination"],
        "Each time users respond to a message":
            ["respond to a message"],
        "checks break longer tasks": ["break longer tasks"],
        "every difficult decision to check": ["difficult decision"],
        "Once users expect frequent alerts": ["frequent alerts"],
    }),
    "de62": ([
        ("Lý do trực tiếp: Ngoại giao và hợp tác khoa học sẽ trở nên",
         "Lý do trực tiếp: Kinh doanh toàn cầu, ngoại giao và hợp "
         "tác khoa học sẽ trở nên"),
        ("Khó khăn chủ yếu là phối hợp việc chấp nhận:",
         "Khó khăn chủ yếu là phối hợp để mọi người cùng tiếp nhận:"),
        ("có thể học chung mệnh lệnh về thiết bị",
         "có thể học các mệnh lệnh chung về thiết bị"),
        ("khiến ngôn ngữ đề xuất thiếu người dùng",
         "khiến ngôn ngữ được đề xuất thiếu người dùng"),
        ("làm nản lòng đầu tư tiếp,",
         "làm nản lòng việc đầu tư tiếp,"),
    ], {
        "costs of establishing a newly invented international "
        "language would outweigh its likely benefits":
            ["newly invented international language",
             "outweigh its likely benefits"],
        "partner firms still communicate": ["partner firms"],
    }),
    "de82": ([
        ("sớm nhất, qua gương hằng ngày",
         "sớm nhất, qua tấm gương hằng ngày"),
        ("xây dựng thói quen lâu dài tại nhà",
         "hình thành thói quen lâu dài tại nhà"),
        ("biến giảm rác từ bài học thỉnh thoảng",
         "biến việc giảm lượng rác từ bài học thỉnh thoảng"),
        ("phân loại bao bì tái chế sau bữa ăn",
         "phân loại bao bì có thể tái chế sau bữa ăn"),
        ("gắn ý tưởng bảo tồn với lựa chọn thường ngày",
         "gắn ý thức bảo vệ môi trường với lựa chọn thường ngày"),
        ("có nguồn lực và kiến thức để dạy nó hiệu quả",
         "có nguồn lực và kiến thức để dạy trẻ hiệu quả"),
        ("khiến kiến thức tái chế nhất quán giữa học sinh",
         "khiến kiến thức về tái chế đồng đều giữa các học sinh"),
        ("giúp học sinh hiểu loại nào đi đâu và vì sao giảm rác",
         "giúp học sinh hiểu rác nào bỏ vào đâu và vì sao giảm rác"),
    ], {
        "turn waste reduction": ["waste reduction"],
        "repeated activity connects the idea of conservation":
            ["repeated activity"],
        "Repeated guided practice helps pupils understand what "
        "belongs where and why reducing waste matters":
            ["Repeated guided practice", "reducing waste matters"],
        "make recycling knowledge consistent":
            ["recycling knowledge consistent"],
    }),
    "de53": ([
        ("tạo việc làm và nguồn thu công để hỗ trợ giảm nghèo",
         "tạo việc làm và nguồn thu ngân sách để hỗ trợ giảm nghèo"),
        ("và tài trợ các dịch vụ công như giáo dục và y tế",
         "và cấp kinh phí cho các dịch vụ công như giáo dục và y tế"),
        ("ngành sử dụng nhiều lao động, họ có thể tạo việc làm",
         "ngành sử dụng nhiều lao động, các doanh nghiệp này có thể "
         "tạo việc làm"),
        ("mua nông sản từ nông trại lân cận bằng hợp đồng ổn định",
         "mua nông sản từ nông trại lân cận theo hợp đồng rõ ràng, "
         "ổn định"),
        ("việc làm lương thấp tự nó không thể xóa nghèo",
         "việc làm lương thấp tự nó không thể xóa bỏ nghèo đói"),
        ("có thể mở rộng nguồn thu thuế để chính phủ tài trợ",
         "có thể mở rộng cơ sở thuế để chính phủ cấp kinh phí cho"),
        ("ngành dịch vụ tại một vùng phát triển có thể tăng thu",
         "ngành dịch vụ đang phát triển của một vùng có thể tăng thu"),
        ("cơ hội mà chỉ thu nhập cá nhân không thể mang lại",
         "cơ hội mà thu nhập tư nhân đơn thuần không thể mang lại"),
        ("tài nguyên mà các cộng đồng nghèo phụ thuộc để sống",
         "tài nguyên mà các cộng đồng nghèo dựa vào để mưu sinh"),
        ("Lợi ích kinh tế tưởng có được phần nào bị triệt tiêu",
         "Lợi ích kinh tế bề ngoài phần nào bị triệt tiêu"),
        ("Dừng tăng trưởng không giam người dân trong nghèo đói",
         "Dừng tăng trưởng không khiến người dân mắc kẹt trong "
         "nghèo đói"),
        ("có thể chuyển hướng qua thuế, cải cách đất đai",
         "có thể được chuyển hướng thông qua thuế, cải cách đất đai"),
        ("tài nguyên cần cho đời sống tử tế đã tồn tại",
         "tài nguyên cần cho cuộc sống đàng hoàng đã tồn tại"),
        ("chứ không vắng mặt khỏi nền kinh tế",
         "chứ không phải hoàn toàn không tồn tại trong nền kinh tế"),
        ("không chờ tăng trưởng thấm xuống",
         "không chờ tăng trưởng lan tỏa xuống"),
        ("Thuê người địa phương cách nhiệt nhà ở hay phục hồi",
         "Thuê người địa phương cải tạo cách nhiệt cho nhà ở hay "
         "phục hồi"),
        ("nguồn thu công ở quy mô nghèo đói đòi hỏi",
         "nguồn thu ngân sách ở quy mô cần thiết để xóa nghèo"),
        ("Lương và nhu cầu đáng tin có thể nâng ngân sách hộ",
         "Lương và nhu cầu ổn định có thể nâng ngân sách hộ"),
        ("điều chuyển giao một lần từ nền kinh tế cố định không "
         "bảo đảm được",
         "điều mà khoản hỗ trợ một lần từ một nền kinh tế không "
         "tăng trưởng không bảo đảm được"),
        ("sẽ đóng băng vốn cũ bẩn hơn tại chỗ thay vì thay thế nó",
         "sẽ giữ nguyên hệ thống máy móc, nhà xưởng cũ gây ô nhiễm "
         "hơn thay vì thay thế chúng"),
        ("bảo vệ đường nước có thể bán nông sản",
         "bảo vệ dòng nước có thể bán nông sản"),
        ("mục tiêu đúng là thực hành gây hại",
         "mục tiêu đúng là hoạt động gây hại"),
        ("Nhắm thực hành hại, không nhắm tăng trưởng",
         "Nhắm vào hoạt động gây hại, không nhắm vào tăng trưởng"),
    ], {
        "can help poorer households access opportunities":
            ["poorer households"],
        "residents face higher costs": ["higher costs for clean water"],
        "otherwise support poorer residents": ["poorer residents"],
        "poor communities need": ["poor communities"],
    }),
    "de89": ([
        ("mở rộng năng lực đường bộ cho rằng mở rộng năng lực "
         "đường bộ có thể giảm ùn tắc",
         "mở rộng khả năng thông hành của đường cho rằng việc mở "
         "rộng này có thể giảm ùn tắc"),
        ("Lý do trực tiếp: Cầu và đường tránh có thể loại bỏ",
         "Lý do trực tiếp: Đường mới, cầu và đường tránh có thể "
         "loại bỏ"),
        ("Đường tránh có mục tiêu có thể chuyển xe tải và xe đi "
         "xuyên qua khỏi đường phố",
         "Tuyến tránh được quy hoạch đúng điểm nghẽn có thể chuyển "
         "xe tải và phương tiện đi xuyên thành phố ra khỏi đường phố"),
        ("cải thiện an toàn và độ ổn định hành trình nơi vận tải",
         "cải thiện an toàn và độ tin cậy của thời gian di chuyển "
         "nơi vận tải"),
        ("cải thiện an toàn và độ ổn định hành trình cho vận tải",
         "cải thiện an toàn và độ tin cậy của thời gian di chuyển "
         "cho vận tải"),
        ("Lý do trực tiếp: Tàu điện và đường sắt có thể chở",
         "Lý do trực tiếp: Xe buýt, tàu điện và đường sắt có thể chở"),
        ("Dịch vụ xe buýt thường xuyên có thể khiến người đi làm",
         "Xe buýt chạy thường xuyên có thể khiến người đi làm"),
        ("nối khu dân cư với khu việc làm lớn có thể mang lại",
         "nối khu dân cư với khu tập trung nhiều việc làm có thể "
         "mang lại"),
        ("giải phóng mặt đường khan hiếm",
         "giải phóng không gian mặt đường vốn khan hiếm"),
        ("vì năng lực đường bộ phục vụ mô hình đi lại dàn trải",
         "vì khả năng thông hành của đường phục vụ nhu cầu đi lại "
         "phân tán"),
        ("đường tránh bổ sung năng lực cho toàn mạng lưới",
         "đường tránh tăng khả năng thông hành cho toàn mạng lưới"),
        ("chuyển xe tải và xe đi xuyên qua khỏi đường phố phục vụ "
         "cả cửa hàng lẫn nhà dân, đồng thời vẫn phục vụ nhiều "
         "chuyến đi mà tuyến cố định bỏ sót",
         "chuyển xe tải và phương tiện đi xuyên thành phố ra khỏi "
         "đường phố phục vụ cả cửa hàng lẫn nhà dân, đồng thời vẫn "
         "phục vụ nhiều chuyến đi mà các tuyến cố định không đáp "
         "ứng được"),
        ("Năng lực trên toàn mạng lưới ấy có thể cải thiện",
         "Khả năng thông hành trên toàn mạng lưới ấy có thể cải thiện"),
    ], {
        "Supporters of greater public-transport investment argue":
            ["greater public-transport investment"],
        "fixed routes miss": ["fixed routes"],
    }),
    "de29": ([
        ("Tội phạm vị thành niên thường phản ánh",
         "Tội phạm ở trẻ em và thanh thiếu niên thường phản ánh"),
        ("khoảng trống do hướng dẫn yếu từ người lớn để lại",
         "khoảng trống do sự hướng dẫn lỏng lẻo từ người lớn để lại"),
        ("biện pháp tập trung phục hồi hiệu quả hơn hình phạt "
         "khắc nghiệt",
         "biện pháp chú trọng phục hồi hiệu quả hơn hình phạt "
         "khắc nghiệt"),
        ("Người trẻ vẫn phát triển về nhận thức và cảm xúc",
         "Người trẻ vẫn đang phát triển về nhận thức và cảm xúc"),
        ("Với những hành vi phù hợp, chương trình phục hồi",
         "Với những loại tội phù hợp, chương trình phục hồi"),
        ("kết hợp hệ quả cụ thể với suy ngẫm có hướng dẫn",
         "kết hợp hậu quả cụ thể, hữu hình với quá trình tự nhìn "
         "nhận có hướng dẫn"),
    ], {
        "leave minor behavioural problems":
            ["minor behavioural problems unaddressed"],
        "A young person who damaged public property":
            ["damaged public property"],
        "custody may be necessary for serious offences":
            ["custody may be necessary"],
    }),
    "de107": ([
        ("hai vấn đề chính: nhà ở không đủ khả năng chi trả và "
         "việc làm bấp bênh",
         "hai vấn đề chính: chi phí nhà ở vượt khả năng chi trả và "
         "việc làm bấp bênh"),
        ("cạnh tranh thuê những căn phù hợp có thể buộc lao động trẻ",
         "cạnh tranh gay gắt để thuê số ít căn nhà còn trống có thể "
         "buộc lao động trẻ"),
        ("Lý do trực tiếp: Nhà ở trợ giá và quan hệ đối tác công-tư",
         "Lý do trực tiếp: Kiểm soát tiền thuê, nhà ở trợ giá và "
         "quan hệ đối tác công-tư"),
        ("gần tuyến xe buýt hoặc đường sắt đáng tin cậy có thể giúp",
         "gần tuyến xe buýt hoặc tàu đáng tin cậy có thể giúp"),
        ("có thể dành quỹ đất phù hợp cho nhà ở",
         "có thể dành đất phù hợp cho nhà ở"),
    ], {
        "let young tenants reach work": ["young tenants"],
        "give residents more scope to save": ["more scope to save"],
        "lengthy bus journeys each day": ["lengthy bus journeys"],
    }),
    "de1": ([
        ("thế giới kết nối cao, nơi các sự kiện toàn cầu",
         "thế giới có mức độ kết nối cao, nơi các sự kiện toàn cầu"),
        ("Môn học này cũng chuẩn bị cho các em trở thành công dân "
         "toàn cầu",
         "Môn học này cũng giúp các em trở thành công dân toàn cầu"),
        ("Việc quen thuộc hơn với bối cảnh quốc tế có thể giúp",
         "Việc hiểu biết hơn về bối cảnh quốc tế có thể giúp"),
        ("có thể hỏi một học sinh trao đổi những câu có hiểu biết về",
         "có thể hỏi một học sinh trao đổi những câu hỏi có cơ sở về"),
        ("buộc nhà trường phải đứng về một phía trong các sự kiện "
         "quốc tế gây tranh cãi",
         "buộc nhà trường phải thể hiện lập trường về các sự kiện "
         "quốc tế gây tranh cãi"),
        ("bất kể giáo viên trình chiếu bản đồ nào, để lại ít chỗ "
         "xem xét bằng chứng",
         "bất kể giáo viên trình chiếu bản đồ nào, khiến ít còn "
         "thời gian xem xét bằng chứng"),
        ("một xung đột mới phát triển",
         "một xung đột mới nảy sinh"),
    ], {
        "Critics of teaching international news as a school subject":
            ["teaching international news as a school subject"],
        "directly prepare students for important exams":
            ["prepare students for important exams"],
        "where pupils need repeated exercises": ["repeated exercises"],
        "without grasping what each side is contesting":
            ["what each side is contesting"],
        "can help students see why decisions made abroad affect jobs":
            ["decisions made abroad"],
        "Tracing those links makes international events easier to "
        "understand": ["Tracing those links"],
        "exchange student informed questions": ["informed questions"],
        "Supporters of teaching international news":
            ["teaching international news"],
    }),
    "de37": ([
        ("xứng đáng được công lý bất kể tuổi người gây hại",
         "xứng đáng được hưởng công lý bất kể tuổi người gây hại"),
        ("Tòa án có thể cần mức phạt thừa nhận tính nghiêm trọng "
         "của hành vi",
         "Tòa án có thể cần mức phạt thể hiện sự thừa nhận đối với "
         "tính nghiêm trọng của hành vi"),
        ("mang lại tổn hại nghiêm trọng cho nạn nhân",
         "gây tổn hại nghiêm trọng cho nạn nhân"),
        ("Khi mức phạt dành cho người trưởng thành gồm giam giữ "
         "an toàn, nó cũng bảo vệ",
         "Khi mức phạt dành cho người trưởng thành gồm giam giữ "
         "trong cơ sở an toàn, nó cũng bảo vệ"),
        ("với giáo dục và điều trị có cấu trúc được cung cấp trong "
         "khuôn khổ mức phạt đó",
         "với chương trình giáo dục và trị liệu có cấu trúc được "
         "cung cấp trong khuôn khổ mức phạt đó"),
        ("Cách xử lý đó đối xử nhất quán với mọi tội nghiêm trọng "
         "do người trẻ thực hiện",
         "Cách xử lý đó xử lý mọi tội nghiêm trọng do người trẻ "
         "thực hiện một cách nhất quán"),
        ("Người ủng hộ mức phạt như người lớn cho tội nghiêm trọng "
         "của người trẻ cho rằng tội phạm nghiêm trọng do người trẻ",
         "Người ủng hộ mức phạt tương đương người trưởng thành cho "
         "tội nghiêm trọng của người trẻ cho rằng tội nghiêm trọng "
         "do người trẻ"),
        ("kết hợp giám sát an toàn với chương trình giải quyết hành "
         "vi và hỗ trợ tái hòa nhập",
         "kết hợp giám sát an toàn với chương trình can thiệp hành "
         "vi và hỗ trợ tái hòa nhập"),
        ("nơi quản lý có giám sát có thể yêu cầu trị liệu",
         "cơ sở quản lý có giám sát có thể yêu cầu trị liệu"),
        ("không đồng ý với việc đối xử với người phạm tội trẻ như "
         "người lớn vì giai đoạn phát triển",
         "không đồng ý với việc xử lý người phạm tội trẻ như người "
         "trưởng thành vì giai đoạn phát triển"),
    ], {
        "offence": ["acknowledge the gravity", "under eighteen"],
        "permanent injury presents serious harm": ["permanent injury"],
        "youth sentence appear dismissive":
            ["appear dismissive of the offence"],
        "expectation warrants a serious response":
            ["warrants a serious response"],
        "combine secure supervision": ["secure supervision"],
    }),
}


def alt_minors():
    for de, (pairs, cue_map) in ALT.items():
        replace_in_topic(de, pairs)
        if cue_map:
            replace_cues(de, cue_map)
        sort_cues(de)
    for de in ("de3", "de27", "de38", "de55", "de67"):
        sort_cues(de)


# ------------------------------------------------------------- detectors
def duplicate_scan():
    exact = primary_alt = pairs = 0
    max_shared = []
    for de, topic in DATA.items():
        for st, sv in topic["stances"].items():
            for sec in ("body1", "body2"):
                routes = sv[sec]
                seen = {}
                for rt, slots in routes.items():
                    key = tuple(r["en"] for r in slots.values())
                    if key in seen:
                        exact += 1
                    seen[key] = rt
                prim = [r for r in routes
                        if r == "primary" or r.endswith("_primary")]
                for p in prim:
                    pe = [r["en"] for r in routes[p].values()]
                    for rt, slots in routes.items():
                        if rt == p:
                            continue
                        pairs += 1
                        ae = [r["en"] for r in slots.values()]
                        if ae == pe:
                            primary_alt += 1
                        max_shared.append(
                            (len(set(pe) & set(ae)), len(pe), len(ae),
                             de, st, sec, p, rt))
    max_shared.sort(reverse=True)
    return exact, primary_alt, pairs, max_shared[:3]


def cue_detectors():
    order = overlap = missing = 0
    for de in ALT:
        for path, rec in records(de):
            en = rec["en"].lower()
            pos = []
            for w in rec["words"]:
                i = en.find(w.lower())
                if i < 0:
                    missing += 1
                else:
                    pos.append((i, i + len(w)))
            if pos != sorted(pos):
                order += 1
            sp = sorted(pos)
            overlap += sum(1 for a, b in zip(sp, sp[1:])
                           if b[0] < a[1])
    return order, overlap, missing


def main():
    before_dup = duplicate_scan()
    before_cue = cue_detectors()
    de55()
    de67()
    titles()
    alt_minors()
    after_dup = duplicate_scan()
    after_cue = cue_detectors()
    if not DRY:
        (ROOT / "2025.json").write_text(
            json.dumps(DATA, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
    print("DRY-RUN" if DRY else "WROTE 2025.json")
    print("counts", dict(counts))
    print("sync slots (en/vi/title/label):", len(changes))
    for path, field in changes:
        print(" ", field, path)
    print("aux slots (idea/words/structure):", len(aux_changed))
    aux_by = collections.Counter(f for _, f in aux_changed)
    print(" aux by field", dict(aux_by))
    print("duplicate scan before exact/primary-alt/pairs/max:",
          before_dup)
    print("duplicate scan after  exact/primary-alt/pairs/max:",
          after_dup)
    print("alt-topic cue order/overlap/missing before:", before_cue,
          "after:", after_cue)
    for w in warnings:
        print("WARN", w)


if __name__ == "__main__":
    main()
