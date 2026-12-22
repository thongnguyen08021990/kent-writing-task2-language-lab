#!/usr/bin/env python3
"""Round-28 SOURCE-2025 fixes.  Owns ONLY 2025.json (+ this script).
Does not touch academic-v2.json / language-lab.js / index.html /
check.js / docs and does not commit: the integrator syncs overlay
slots from these source edits.  No EN text changes, so no structure
regeneration.  Prints VI/label/guidance slots changed (for that
sync), idea/words counts, and detector counts before/after.

de24: every 'thu thuat' was a mistranslation of operation/surgery
(EN 'cosmetic surgery', 'seek an operation', 'varying by operation',
'technically successful operation') -> 'phau thuat tham my' /
'phau thuat' / 'ca phau thuat' in VI + idea.

de108: route_guidance IS stored in source (de112 precedent, VI
string per stance); de108 had none.  Added pairing guidance for all
four stances from the actual route contents: largely_agree pairs
Huong 1+1 or 2+2 (cross pairs duplicate the institutions point or
the collective-action point); largely_disagree Chinh+Chinh or
concession body1 + Chinh body2 (Chinh body1 + alt body2 duplicates
the historical-stakes point); completely_agree/disagree any one
route per body (the two routes in each body restate one claim).

Sampled alt minors (words/idea/VI), focus de49/de73/de40/de48/
de75/de44: VI mistranslations and calques fixed by exact substring
in VI + idea + route_labels within the topic (copies stay in sync);
meta/garbled ideas replaced with learner gists; spliced or dangling
words cues replaced with clean verbatim cues; cue order sorted to
EN order in the six topics + de108.  de49 mixed-ability term
unified to 'nhieu trinh do'; de75 route label truncated at
'sua loi tuc' completed; de73/de44 fragment labels expanded.

Corpus scans (2025, 8,280 records):
- idea truncated mid-word / spliced: idea ending mid-compound
  (de43 'can di', de27 'dien bien tich', de72 'bat chuoc hanh',
  de13 'ha tang thay', de22 'va thuc thi', de43 conclusion
  'dich vu dia') or with a stray ';' spliced mid-compound (de40,
  de43, de45, de52, de55, de71, de84, de89, de102), plus meta
  ideas found by the same scan (de76 'khop intro2', de110 English
  fragment, de35/de37 'khop', de70/de71 'do do, khong phai nho
  do') and de95 idea contradicting its EN.  All restored to
  title + full VI.  Remaining prefix-shortened ideas end at
  complete clauses (verified gists, left).
- words spliced: 76 cue pairs whose EN intervals overlap
  (e.g. 'remains a subject' + 'subject of debate'); merged into
  the exact union span from EN.  de48 pairs given short clean
  cues instead.  No cue was a non-substring of its EN.

Idempotent: substring replaces, exact-idea replaces, interval
merge and order sort are all stable on re-run.
"""
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "2025.json").read_text(encoding="utf-8"))
counts = collections.Counter()
changes = []          # (path, field) vi/label/guidance for sync
aux_changed = set()   # (path, field) idea/words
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
        if field in ("vi", "label", "guidance"):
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
                        (f"{de}/{st}/route_labels/{sec}/{rt}",
                         "label"))


# ---------------------------------------------------------------- de24
def de24():
    replace_in_topic("de24", [
        ("thủ thuật thẩm mỹ", "phẫu thuật thẩm mỹ"),
        ("tìm đến thủ thuật", "tìm đến phẫu thuật"),
        ("tùy thủ thuật", "tùy ca phẫu thuật"),
        ("thủ thuật trước", "ca phẫu thuật trước"),
        ("phần lớn tiêu cực; vì", "phần lớn tiêu cực, vì"),
    ])


# ---------------------------------------------------------------- de108
GUIDANCE = {
    "largely_agree":
        "Cách ghép hai thân bài: ghép Hướng 1 ở thân bài 1 (rủi ro "
        "xuyên biên giới lan nhanh và rộng) với Hướng 1 ở thân bài "
        "2 (thể chế vẫn cần tin cậy lẫn nhau), hoặc Hướng 2 ở thân "
        "bài 1 (quan hệ tốt chỉ là một trong nhiều điều kiện) với "
        "Hướng 2 ở thân bài 2 (dù vậy, vấn đề toàn cầu đòi hỏi "
        "hành động tập thể). Tránh ghép chéo: Hướng 1 thân bài 1 "
        "với Hướng 2 thân bài 2 lặp lại ý hành động tập thể, còn "
        "Hướng 2 thân bài 1 với Hướng 1 thân bài 2 lặp lại ý thể "
        "chế và lòng tin.",
    "largely_disagree":
        "Cách ghép hai thân bài: dùng hướng Chính ở cả hai thân "
        "bài (quan hệ quốc tế luôn quan trọng, thể chế bảo đảm "
        "phối hợp khi quan hệ nguội), hoặc mở đầu bằng hướng Thay "
        "thế nhượng bộ ở thân bài 1 (vấn đề toàn cầu đòi hỏi hành "
        "động chung) rồi đáp lại bằng hướng Chính ở thân bài 2. "
        "Tránh ghép hướng Chính ở thân bài 1 với hướng Thay thế ở "
        "thân bài 2, vì cả hai đều nói ngoại giao xưa nay đã quyết "
        "định hòa bình và xung đột; tránh ghép hai hướng Thay thế "
        "vì bài sẽ thiếu ý thể chế và lợi ích quốc gia.",
    "completely_agree":
        "Cả hai thân bài đều khẳng định quan hệ quốc tế quan "
        "trọng hơn bao giờ hết: thân bài 1 chọn một trong hai "
        "hướng về rủi ro xuyên biên giới mà không nước nào tự xử "
        "lý được, thân bài 2 chọn Hướng 1 (quan hệ tốt làm hiệp "
        "ước và thể chế hiệu quả) hoặc Hướng 2 (hợp tác ổn định "
        "cho thương mại và chuỗi cung ứng). Mọi cách ghép một "
        "hướng mỗi thân bài đều mạch lạc; không dùng cả hai hướng "
        "của cùng một thân bài vì chúng nhắc lại cùng một ý.",
    "completely_disagree":
        "Cả hai thân bài đều bác bỏ khẳng định quan trọng hơn bao "
        "giờ hết: thân bài 1 chọn một trong hai hướng về cái giá "
        "của ngoại giao thất bại từ trước (chiến tranh, xâm lược, "
        "sụp đổ thương mại), thân bài 2 chọn hướng Chính (quan hệ "
        "lạnh vẫn hợp tác qua thể chế, hữu nghị vẫn từ chối cam "
        "kết tốn kém) hoặc hướng Thay thế (chính trị nội địa giới "
        "hạn hữu nghị). Mọi cách ghép một hướng mỗi thân bài đều "
        "mạch lạc; không dùng cả hai hướng của cùng một thân bài "
        "vì chúng nhắc lại cùng một ý.",
}


def de108():
    for st, text in GUIDANCE.items():
        sv = DATA["de108"]["stances"][st]
        if sv.get("route_guidance") != text:
            sv["route_guidance"] = text
            counts["guidance"] += 1
            changes.append((f"de108/{st}/route_guidance",
                            "guidance"))


# ------------------------------------------------- named-topic VI fixes
VI_FIXES = {
    "de34": [
        ("phụ thuộc khả năng bị phát hiện và thực thi.",
         "phụ thuộc vào khả năng phát hiện và thực thi pháp luật."),
        ("phụ thuộc khả năng bị phát hiện và thực thi",
         "phụ thuộc vào khả năng phát hiện và thực thi pháp luật"),
    ],
    "de45": [
        ("Quan điểm B sạch: cha mẹ chịu trách nhiệm, không hỗ trợ công",
         "Lập trường của bài: cha mẹ nên đưa con đến trường vì đáp "
         "ứng nhu cầu cá nhân và tăng gắn kết gia đình"),
    ],
    "de49": [
        ("kết quả toán mạnh", "kết quả toán cao"),
        ("kết quả mạnh", "kết quả cao"),
        ("giao bài toán ở mức đòi hỏi cao",
         "giao bài tập toán ở mức đòi hỏi cao"),
        ("học sinh yếu", "học sinh gặp khó khăn"),
        ("theo tốc độ riêng của chúng", "theo tốc độ riêng của các em"),
        ("chúng phát triển sự đồng cảm", "các em phát triển sự đồng cảm"),
        ("chuẩn bị cho học sinh đối mặt với môi trường thực tế đa dạng",
         "chuẩn bị cho học sinh làm việc trong môi trường thực tế đa dạng"),
        ("đa năng lực", "nhiều trình độ"),
        ("trình độ hỗn hợp", "nhiều trình độ"),
        ("giúp khớp mức thử thách", "giúp điều chỉnh mức thử thách phù hợp"),
    ],
    "de73": [
        ("xây dựng phong cách riêng", "xây dựng bản sắc cá nhân"),
        ("chứ không chỉ sao chép người khác",
         "chứ không chỉ bắt chước người khác"),
        ("thay vì chỉ sao chép chúng", "thay vì chỉ bắt chước theo chúng"),
        ("bắt chước dòng chính", "bắt chước xu hướng chủ đạo"),
        ("mua nhãn hàng thiết kế mới", "mua món đồ hàng hiệu mới"),
        ("sản phẩm bán rộng rãi", "sản phẩm phổ biến rộng rãi"),
        ("bảo vệ máy tính trong", "bảo vệ máy tính xách tay trong"),
        ("người ảnh hưởng", "người có sức ảnh hưởng"),
        ("Nền tảng số làm mạnh hơn xu hướng bắt chước",
         "Nền tảng số tăng cường xu hướng bắt chước"),
        ("hòa hợp với nhóm quan trọng hơn",
         "trông hòa nhập với nhóm quan trọng hơn"),
        ("vào các thứ Sáu được mặc thoải mái",
         "vào những ngày thứ Sáu mặc tự do"),
        ("ăn sâu vào học tập xã hội",
         "ăn sâu vào quá trình học hỏi xã hội"),
        ("đặc điểm cơ bản của con người", "đặc tính căn bản của con người"),
        ("khuếch đại những lựa chọn này",
         "khuếch đại xu hướng bắt chước giữa các nhóm"),
        ("nhu cầu được chấp nhận xã hội", "nhu cầu được xã hội chấp nhận"),
        ("Giảm công tìm tên sản phẩm", "Không phải tự tìm tên sản phẩm"),
        ("thể hiện sự quan tâm đến việc tái sử dụng",
         "thể hiện mối quan tâm đến việc tái sử dụng quần áo"),
        ("Minh họa: Văn hóa hip-hop",
         "Minh họa: Thời trang punk, văn hóa hip-hop"),
        ("Chính — khuyến khích nhiều hành vi bắt chước hơn",
         "Chính — nền tảng số tăng cường bắt chước bằng cách liên tục "
         "cho người dùng tiếp xúc với cùng sản phẩm, phong cách và "
         "thói quen tiêu dùng"),
    ],
    "de40": [
        ("thư viện vật lý", "thư viện thực tế"),
        ("bộ sưu tập sách giấy", "bộ sưu tập tài liệu in"),
        ("bộ sưu tập sách", "bộ sưu tập tài liệu"),
        ("bộ sưu tập được sử dụng miễn phí",
         "bộ sưu tập tài liệu được sử dụng miễn phí"),
        ("một thư viện đầy đủ", "một thư viện quy mô đầy đủ"),
        ("không xứng đáng với chi phí vận hành",
         "không tương xứng với chi phí vận hành"),
        ("hàng triệu nguồn số", "hàng triệu nguồn tài liệu số"),
        ("hiểu biết kỹ thuật số", "năng lực số"),
        ("điều hướng thông tin trực tuyến hiệu quả",
         "tìm kiếm và sử dụng thông tin trực tuyến hiệu quả"),
        ("đóng vai trò độc đáo", "có vai trò riêng"),
        ("một sinh viên không có nơi học yên tĩnh",
         "một học sinh không có nơi học yên tĩnh"),
        ("cung cấp quyền tiếp cận tri thức bình đẳng",
         "bảo đảm khả năng tiếp cận tri thức công bằng"),
        ("thư viện công cộng miễn phí", "thư viện công miễn phí"),
        ("tiếp cận trực tuyến đáng tin cậy", "tiếp cận trực tuyến ổn định"),
        ("truy cập trực tuyến đáng tin cậy", "truy cập trực tuyến ổn định"),
        ("tiếp cận đáng tin cậy", "tiếp cận ổn định"),
        ("Internet đáng tin cậy", "kết nối Internet ổn định"),
        ("một thư viện thực tế có cơ sở khi nó bù đắp",
         "một chi nhánh thư viện thực tế là hợp lý khi nó bù đắp"),
        ("Thư viện công vẫn đáng được đầu tư",
         "Thư viện thực tế vẫn đáng được đầu tư"),
        ("trong thời Internet", "trong thời đại Internet"),
        ("chờ phát hành sách giấy mới đến thư viện",
         "chờ bản in mới đến chi nhánh thư viện"),
        ("Trang thông tin của chính quyền và danh mục số",
         "Trang web của chính quyền địa phương và danh mục trực tuyến"),
    ],
    "de48": [
        ("lựa chọn dinh dưỡng vừa túi tiền và dễ hiểu hơn",
         "lựa chọn thực phẩm bổ dưỡng có chi phí hợp lý và dễ nhận "
         "biết hơn"),
        ("một hộ ít tiền", "một hộ thu nhập thấp"),
        ("thay vì chỉ được khuyên thay đổi lựa chọn",
         "thay vì chỉ khuyên hộ đó thay đổi lựa chọn"),
        ("tạo ra văn hóa phụ thuộc", "tạo ra tâm lý ỷ lại"),
        ("ăn uống kém", "ăn uống thiếu lành mạnh"),
        ("phúc lợi công cộng tổng thể", "sức khỏe cộng đồng nói chung"),
        ("vừa túi tiền", "có chi phí hợp lý"),
        ("hợp túi tiền", "có chi phí hợp lý"),
        ("chính sách y tế công cộng cộng", "chính sách y tế công cộng"),
        ("chính sách y tế công.", "chính sách y tế công cộng."),
        ("chủ động với sức khoẻ của mình",
         "chủ động chăm sóc sức khỏe của mình"),
        ("chủ động với sức khỏe của mình",
         "chủ động chăm sóc sức khỏe của mình"),
        ("không tự thực hiện thay họ", "không thể thực hiện thay họ"),
        ("có thể thúc đẩy công dân hướng tới",
         "có thể khuyến khích nhẹ công dân hướng tới"),
        ("xử lý những điều kiện", "thay đổi những điều kiện"),
        ("Quan điểm B: ", "Luận điểm chính: "),
        ("Quan điểm A mạnh hơn, vẫn thừa nhận bảo đảm tiếp cận",
         "Lập trường của bài: cá nhân chịu trách nhiệm lựa chọn hằng "
         "ngày, chính phủ bảo đảm khả năng tiếp cận"),
        ("Quan điểm B mạnh hơn: ", "Lập trường của bài: "),
        ("Kết luận A: ", "Khép lập luận: "),
        ("Kết luận B: ", "Khép lập luận: "),
        ("Tích hợp phân vai: ", "Lập trường của bài: "),
        ("Kết luận tích hợp: ", "Khép lập luận: "),
        ("Chủ động duy trì thói quen khi điều kiện cho phép, không so "
         "sánh kết quả",
         "Hệ quả: chủ động duy trì thói quen lành mạnh khi điều kiện "
         "xung quanh cho phép"),
        ("Hệ quả: Khả thi có thể giúp duy trì",
         "Hệ quả: Đặt mục tiêu nhỏ, khả thi có thể giúp duy trì"),
    ],
    "de75": [
        ("tài nguyên tự học", "nguồn tài liệu tự học"),
        ("Tài nguyên tự học", "Nguồn tài liệu tự học"),
        ("bổ sung việc học hiệu quả", "bổ trợ việc học hiệu quả"),
        ("phản hồi chọn lọc từ giáo viên", "phản hồi mẫu từ giáo viên"),
        ("tăng luyện tập chủ động vượt quá vài phút",
         "giúp thời gian luyện tập chủ động vượt xa vài phút"),
        ("giảng viên có thể cung cấp nhiều thời gian nói hơn và sửa "
         "lỗi tức thì",
         "giáo viên có thể dành nhiều thời gian nói hơn và sửa lỗi ngay"),
        ("giảng viên có thể cung cấp nhiều thời gian nói hơn và sửa "
         "lỗi tức",
         "giáo viên có thể dành nhiều thời gian nói hơn và sửa lỗi ngay"),
        ("chỉnh sửa có trọng tâm", "nhận xét sửa lỗi tập trung"),
        ("sĩ số lớp tạo ít khác biệt", "sĩ số lớp không tạo nhiều khác biệt"),
        ("lớp ngoại ngữ nhỏ", "lớp học ngôn ngữ sĩ số nhỏ"),
        ("có sức nặng lớn hơn sĩ số", "quan trọng hơn sĩ số"),
        ("tạo kết quả ngôn ngữ tốt", "mang lại kết quả học ngôn ngữ tốt"),
        ("dùng sự chú ý bổ sung cho luyện nói",
         "dành thời gian quan tâm thêm cho luyện nói"),
        ("giữ nguyên cách dạy thuyết giảng",
         "giữ nguyên hình thức giảng bài một chiều"),
        ("thời lượng nói cá nhân", "thời gian nói của từng học viên"),
        ("Người ủng hộ lớp học nhỏ hơn",
         "Người ủng hộ lớp học sĩ số nhỏ"),
        ("lớp học nhỏ mang lại", "lớp học sĩ số nhỏ mang lại"),
        ("lớp học nhỏ đặc biệt", "lớp học sĩ số nhỏ đặc biệt"),
        ("lớp nhỏ có lợi hơn lớp lớn",
         "lớp sĩ số nhỏ có lợi hơn lớp sĩ số lớn"),
        ("Lớp nhỏ có lợi hơn", "Lớp sĩ số nhỏ có lợi hơn"),
        ("lớp nhỏ giúp phản hồi", "lớp sĩ số nhỏ giúp phản hồi"),
        ("Lớp nhỏ có giá trị nhất", "Lớp sĩ số nhỏ có giá trị nhất"),
        ("Quan điểm thứ hai: ", "Luận điểm chính: "),
    ],
    "de44": [
        ("giết thời gian rảnh", "dành thời gian rảnh"),
        ("có thể được chi tốt hơn cho", "có thể được dùng hiệu quả hơn cho"),
        ("được coi là sự phân tâm hơn là",
         "được coi là yếu tố gây xao nhãng hơn là"),
        ("đang thiếu nhà ở hoặc dịch vụ y tế cấp thiết",
         "đang đối mặt với tình trạng thiếu nhà ở hoặc dịch vụ y tế "
         "cấp bách"),
        ("các trận đấu giao lưu mang tính tự nguyện",
         "các trận đấu tự phát mang tính tự nguyện"),
        ("dịch vụ mà người dân không thể chọn cách sống thiếu",
         "dịch vụ thiết yếu mà người dân không thể thiếu trong đời sống"),
        ("thể thao là đáp án duy nhất", "thể thao là lựa chọn duy nhất"),
        ("bắc cầu chia rẽ xã hội", "thu hẹp khoảng cách xã hội"),
        ("luyện tính tự giác cùng cách làm việc nhóm",
         "rèn tính kỷ luật và kỹ năng làm việc nhóm"),
        ("cung cấp hoạt động có giám sát cho học sinh",
         "tổ chức hoạt động vận động có giám sát cho học sinh"),
        ("không đủ tiền học lớp tư",
         "không đủ tiền cho các lớp học tư nhân"),
        ("người từ các xuất thân khác nhau", "người có hoàn cảnh khác nhau"),
        ("không thành vai trò quan trọng", "không tạo thành vai trò quan trọng"),
        ("cung cấp hoạt động thể chất giá rẻ cho cư dân",
         "tạo cơ hội vận động với chi phí phải chăng cho cư dân"),
        ("có thể so sánh nó với một nhà văn hóa cộng đồng có thể tổ "
         "chức hợp xướng",
         "có thể cân nhắc phương án nhà văn hóa cộng đồng, nơi có thể "
         "sinh hoạt hợp xướng"),
        ("thích gặp gỡ nhau", "thích bầu bạn với nhau"),
        ("xây dựng cùng một cảm giác gắn kết cộng đồng",
         "tạo cùng một cảm giác gắn kết cộng đồng"),
        ("gần giống cách một đội bóng nghiệp dư làm được",
         "tương tự như một đội bóng nghiệp dư"),
        ("bao gồm những cư dân không hứng thú",
         "thu hút cả những cư dân không hứng thú"),
        ("một cách để thuộc về cộng đồng của mình",
         "một cách để cảm thấy mình thuộc về cộng đồng"),
        ("Thay thế 1 — chúng thường phản ánh sở thích cá nhân",
         "Thay thế 1 — các trận đấu tự phát thường phản ánh sở thích "
         "cá nhân"),
        ("Quan trọng và đối với một số người giữ nguyên mức đề",
         "Diễn đạt lại đề: thể thao có vai trò quan trọng trong xã hội, "
         "hay chỉ là hoạt động giải trí đối với một số người"),
        ("Quan điểm đối lập giữ quan trọng, không thiết yếu",
         "Luận điểm chính: thể thao có vai trò quan trọng vì thúc đẩy "
         "sức khỏe thể chất, gắn kết xã hội và phát triển thanh thiếu niên"),
        ("Quan điểm thứ nhất giữ quan trọng, không thiết yếu",
         "Luận điểm chính: thể thao có vai trò quan trọng vì thúc đẩy "
         "sức khỏe thể chất, gắn kết xã hội và phát triển thanh thiếu niên"),
        ("Trả lời nguyên mệnh đề không gì hơn là hoạt động giải trí "
         "cho một số người",
         "Lập trường của bài: thể thao chỉ là hoạt động giải trí đối "
         "với một số người, lợi ích của nó không tạo thành vai trò "
         "quan trọng trong toàn xã hội"),
        ("Tổng hợp ở vai trò xã hội + giải trí, không chính sách",
         "Lập trường của bài: vai trò xã hội và giá trị giải trí của "
         "thể thao có thể cùng tồn tại"),
    ],
}


# ------------------------------------------- corpus idea restore list
# (de, stance, section, route-or-None, slot): idea := title + full VI
IDEA_RESTORE = [
    ("de13", "completely_disagree", "conclusion", None, "conclusion"),
    ("de22", "view_b_stronger", "body1", "primary", "b1s3"),
    ("de22", "integrated", "body1", "primary", "b1s3"),
    ("de27", "default", "conclusion", None, "conclusion"),
    ("de34", "largely_agree", "body1", "primary", "b1s3"),
    ("de34", "largely_disagree", "body2", "primary", "b2s3"),
    ("de35", "largely_agree", "body2", "primary", "b2s5"),
    ("de35", "largely_disagree", "body1", "primary", "b1s5"),
    ("de37", "agree", "body2",
     "g7_n25_de37_agree_body2_primary", "b2s5"),
    ("de40", "view_a_stronger", "body1", "primary",
     "b1p2_de40_view_a_stronger_body1_primary_cons1"),
    ("de40", "integrated", "conclusion", None, "conclusion"),
    ("de43", "integrated", "intro", None, "intro2"),
    ("de43", "integrated", "conclusion", None, "conclusion"),
    ("de43", "integrated", "body2", "primary", "b2_synthesis_c"),
    ("de43", "integrated", "body2",
     "g7_n30_de43_integrated_body2_alternative", "b2_synthesis_c"),
    ("de45", "integrated", "intro", None, "intro2"),
    ("de52", "completely_agree", "body1", "primary", "b1s4"),
    ("de55", "integrated", "body2", "primary", "b2_synthesis_c"),
    ("de55", "integrated", "body2",
     "g7_n30_de55_integrated_body2_alternative", "b2_synthesis_c"),
    ("de70", "largely_disagree", "body2", "primary",
     "b2s6_de70_largely_disagree_body2_primary_cons1"),
    ("de71", "completely_agree", "body1", "primary",
     "b1s6_de71_completely_agree_body1_primary_cons1"),
    ("de71", "completely_agree", "body2",
     "rail_demand_illustration_2025", "b2s4"),
    ("de72", "default", "body2", "primary", "b2s4"),
    ("de73", "largely_disagree", "body2", "primary",
     "b2s6_de73_largely_disagree_body2_primary_cons1"),
    ("de73", "largely_agree", "body1", "primary",
     "b1s6_de73_largely_agree_body1_primary_cons1"),
    ("de76", "default", "body1", "primary", "b1s2"),
    ("de84", "largely_agree", "body1", "primary", "b1s5"),
    ("de84", "largely_disagree", "body2", "primary", "b2s5"),
    ("de89", "view_b_stronger", "body2", "primary", "b2s5"),
    ("de89", "integrated", "body2", "primary", "b2_synthesis_c"),
    ("de89", "integrated", "body2",
     "g7_n30_de89_integrated_body2_alternative", "b2_synthesis_c"),
    ("de95", "completely_disagree", "body1",
     "g7_n28_de95_completely_disagree_body1_primary", "b1s3"),
    ("de102", "integrated", "intro", None, "intro2"),
    ("de110", "default", "body1", "primary", "b1s3"),
]


def idea_meta_prefix():
    # corpus: 'Quan diem A/B:' / 'Ket luan A/B:' meta prefixes ->
    # the slot's own title, gist text unchanged
    for path, rec in records():
        m = re.match(r"(Quan điểm|Kết luận) [AB]: ", rec["idea"])
        if m:
            set_field(path, rec, "idea",
                      f"{rec['title']}: " + rec["idea"][m.end():])


def idea_restore():
    for de, st, sec, rt, slot in IDEA_RESTORE:
        sv = DATA[de]["stances"][st]
        rec = sv[sec][slot] if rt is None else sv[sec][rt][slot]
        path = (f"{de}/{st}/{sec}/{slot}" if rt is None
                else f"{de}/{st}/{sec}/{rt}/{slot}")
        new = f"{rec['title']}: {rec['vi'].strip().rstrip('.')}"
        set_field(path, rec, "idea", new)


# ------------------------------------------------------------- words
# exact cue -> clean verbatim cue, within topic
CUE_FIXES = {
    "de73": {
        # Integrator round 28: complete cue, not severed "to fit in"
        # (truncated/severed detectors flag the particle ending).
        "fit": "to fit in despite already owning a serviceable pair",
        "several classmates despite already":
            "same trainers worn by several classmates",
        "casual Fridays even though": "casual Fridays",
        "adapts a trend to fit": "adapts a trend",
        "creator who demonstrates a makeup": "demonstrates a makeup look",
        "product links show them how to obtain the same items":
            "product links",
    },
    "de75": {
        "class size makes little difference remains a subject":
            "makes little difference",
        "personalised feedback that supports individual progress":
            "personalised feedback",
        "require frequent practice to develop speaking fluency":
            "speaking fluency",
        "prevent repeated errors from becoming habits": "repeated errors",
    },
    "de48": {
        "take responsibility for their everyday":
            "take responsibility for their everyday diet",
        "make healthier choices more realistic by reducing costs":
            "healthier choices more realistic",
        "can help pupils recognise affordable balanced meals":
            "affordable balanced meals",
        "pupils who practise planning inexpensive balanced lunches":
            "inexpensive balanced lunches",
    },
    "de40": {
        "Judged by whether residents can reliably obtain what they "
        "need online": "reliably obtain what they need online",
        "justified where residents cannot reliably obtain access":
            "cannot reliably obtain access",
    },
    "de44": {
        "work simply": "enjoy the game",
        "sport": "important social role",
        "make regular physical activity easier to sustain":
            "regular physical activity",
        "coaches give young participants": "guidance from coaches",
        "offer pupils supervised exercise": "supervised exercise",
        "Team activities require participants": "Team activities",
    },
}

# overlapping pair (exact list) -> short clean cue list, de48
PAIR_FIXES = [
    (["ensure that citizens have access to healthy food",
      "healthy food and lifestyles"],
     ["access to healthy food and lifestyles"]),
    (["healthcare costs", "lower healthcare"],
     ["lower healthcare costs"]),
]

ORDER_TOPICS = ("de49", "de73", "de40", "de48", "de75", "de44",
                "de108")


def words_fixes():
    for de, mapping in CUE_FIXES.items():
        for path, rec in records(de):
            new = [mapping.get(c, c) for c in rec["words"]]
            if new != rec["words"]:
                rec["words"] = new
                counts["words"] += 1
                aux_changed.add((path, "words"))
    for path, rec in records("de48"):
        for old, new in PAIR_FIXES:
            if rec["words"] == old:
                rec["words"] = list(new)
                counts["words"] += 1
                aux_changed.add((path, "words"))
    # corpus: merge cue pairs whose EN intervals overlap
    for path, rec in records():
        en_low = rec["en"].lower()
        ivs = []
        for cue in rec["words"]:
            i = en_low.find(cue.lower())
            if i < 0:
                warnings.append(f"words not in EN {path}: {cue}")
                ivs = None
                break
            ivs.append([i, i + len(cue)])
        if ivs is None:
            continue
        ivs.sort()
        merged = []
        for iv in ivs:
            if merged and iv[0] < merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], iv[1])
            else:
                merged.append(list(iv))
        if len(merged) != len(rec["words"]):
            rec["words"] = [rec["en"][a:b] for a, b in merged]
            counts["words"] += 1
            aux_changed.add((path, "words"))
    # named topics: cue order follows EN order
    for de in ORDER_TOPICS:
        for path, rec in records(de):
            en_low = rec["en"].lower()
            new = sorted(rec["words"],
                         key=lambda c: en_low.find(c.lower()))
            if new != rec["words"]:
                rec["words"] = new
                counts["words"] += 1
                aux_changed.add((path, "words"))


# ------------------------------------------------------------- scan
def detectors():
    g = collections.Counter()
    for path, rec in records("de24"):
        if "thủ thuật" in rec["vi"] or "thủ thuật" in rec["idea"]:
            g["de24_thu_thuat"] += 1
    for st, sv in DATA["de108"]["stances"].items():
        if not sv.get("route_guidance"):
            g["de108_guidance_missing"] += 1
    for path, rec in records():
        ivs = []
        for cue in rec["words"]:
            i = rec["en"].lower().find(cue.lower())
            if i >= 0:
                ivs.append((i, i + len(cue)))
        for x in range(len(ivs)):
            for y in range(x + 1, len(ivs)):
                if ivs[x][0] < ivs[y][1] and ivs[y][0] < ivs[x][1]:
                    g["words_interval_overlap"] += 1
        if re.search(r"(thay|có|và|ngân|khác|mở|loại|nhắm vào|duy "
                     r"trì|trọn vẹn);", rec["idea"]):
            g["idea_semi_splice"] += 1
        if rec["idea"].rstrip().endswith(
                ("cần di", "diễn biến tích", "bắt chước hành",
                 "dịch vụ địa", "và thực thi")):
            g["idea_truncated_midword"] += 1
        if re.search(r"khớp intro|outdoor space|không phải nhờ đó|"
                     r"giữ nguyên mức đề|Quan điểm [AB]\b|"
                     r"Kết luận [AB]\b", rec["idea"]):
            g["idea_meta_named"] += 1
    for st, sv in DATA["de75"]["stances"].items():
        for labs in sv.get("route_labels", {}).values():
            for label in labs.values():
                if label.endswith("sửa lỗi tức"):
                    g["de75_label_truncated"] += 1
    return g


def main():
    before = detectors()
    de24()
    de108()
    for de, pairs in VI_FIXES.items():
        replace_in_topic(de, pairs)
    idea_meta_prefix()
    idea_restore()
    words_fixes()
    after = detectors()
    if not DRY:
        (ROOT / "2025.json").write_text(
            json.dumps(DATA, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
    print("detectors before:", dict(sorted(before.items())))
    print("detectors after:", dict(sorted(after.items())))
    print("counts:", dict(sorted(counts.items())))
    print("aux distinct slots:", dict(sorted(
        collections.Counter(f for _, f in aux_changed).items())))
    by_field = collections.Counter(f for _, f in changes)
    print(f"VI/label/guidance slots changed: {len(changes)} "
          f"{dict(sorted(by_field.items()))}")
    for path, field in changes:
        print(f"  {field}: {path}")
    for w in warnings:
        print("WARNING:", w)


if __name__ == "__main__":
    main()
