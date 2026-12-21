#!/usr/bin/env python3
"""Purge learner-facing dev meta from academic-v2.json (+ 2025 de95 VI).

Independent-sample blockers fixed here:
1. Stale Tab-1 analysis claiming a stance is missing / "không tự thêm"
   for stances that now exist (2025 de33/de35/de53/de108 completely_*,
   2026 de95/de102 largely_agree): rewritten to describe the actual
   stance route. Same treatment for prompts that genuinely have one
   route (2026 de85/de88/de89/de105/de115): the analysis now says the
   model essay follows that direction, without dev bookkeeping.
2. 2025 de95 completely_agree intro2 Vietnamese dropped a negation
   ("probabilistic rather than indispensable" -> "chứ không thể
   thiếu"); fixed in academic-v2.json and 2025.json.
3. Re-sample meta: Tab-4 machine codes (additional_lý do, B2g7,
   B1partialfix, B2_synthesis), de110 "key default", Mặc định stance
   labels and English label prefixes relabelled in learner
   Vietnamese (content "mặc định" in 2026 de106/de151 stays);
   2025 de95 disagree intro/conclusion strawman ("unnecessary" for
   the prompt's "not essential") rewritten; 2025 de1 vocabulary
   example word order fixed.
4. Dev meta in learner-facing fields (task_type, Tab-1 note/analysis/
   pitfalls, Tab-2 conditions, stance label/position, slot idea/
   structure, Tab-4 chains): "sau vá", finding/P0/P1/P2/F-codes,
   "lỗi gốc", pilot, "xem position", "dữ liệu gốc", cue/slot/route/
   stance keys, machine chain codes (body1/primary/b1s1:
   forecast_to_body1), old-IPA/eSpeak notes. Replaced with learner
   wording or removed; English model-sentence content is untouched.

Idempotent. Run after fix/merge.py + fix/cloze_assembly.py:
    python3 fix/learner_meta_cleanup.py && node check.js
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# --- 1. Tab-1 analysis for stances that now exist / single-route prompts
ANALYSIS_REPLACEMENTS = {
    (2025, "de33", 1):
        "Đồng ý hoàn toàn: chỉ dẫn truyền thống về nghề nghiệp và vai trò "
        "xã hội thuộc điều kiện đã qua, và thói quen phục tùng chúng dạy "
        "cản trở phán đoán độc lập mà đời sống hiện đại đòi hỏi; không "
        "nhượng bộ giá trị bền vững như ở mức phần lớn.",
    (2025, "de35", 1):
        "Đồng ý hoàn toàn giữ nguyên impossible: hành trình và hạ tầng "
        "phục vụ du khách gây hại không tránh được, và du khách không "
        "kiểm soát hay kiểm chứng được toàn bộ tác động văn hóa, môi "
        "trường của dịch vụ mình mua.",
    (2025, "de53", 1):
        "Phần lớn đồng ý nên dừng tăng trưởng gây ô nhiễm nặng, đồng thời "
        "bác bỏ tính duy nhất (only) vì còn phân bổ lại, dịch vụ công và "
        "hoạt động sạch trong giới hạn sinh thái.",
    (2025, "de53", 3):
        "Đồng ý hoàn toàn: dừng tăng trưởng và bác bỏ con đường duy nhất, "
        "vì nghèo đói là vấn đề phân bổ và tiếp cận. Không đồng ý hoàn "
        "toàn: giữ con đường duy nhất và bác bỏ việc dừng, vì chỉ tăng "
        "trưởng tạo việc làm, nguồn thu; hại môi trường do cách sản xuất.",
    (2025, "de108", 1):
        "Stance phải rõ mức độ: đồng ý phần lớn/hoàn toàn, không đồng ý "
        "phần lớn/hoàn toàn. Không đồng ý hoàn toàn bác bỏ tính so sánh: "
        "quan hệ giữa các nước luôn mang hệ trọng sống còn, và hợp tác "
        "do lợi ích, thể chế, quyền lực quyết định chứ không phải thiện chí.",
    (2026, "de95", 2):
        "Phần lớn đồng ý cấm mọi quảng cáo: nhượng bộ chức năng thông tin "
        "và tài trợ truyền thông, nhưng thông tin thay được bằng nguồn "
        "phi thương mại, còn thao túng, áp lực lên trẻ em và tiêu dùng "
        "lãng phí gây hại lớn hơn.",
    (2026, "de102", 0):
        "Phần lớn đồng ý cấm thi đấu: nhượng bộ thi đấu được quản lý tốt "
        "dạy ứng phó và tinh thần thuộc về, nhưng các bài học ấy học "
        "được qua thể thao không xếp hạng, còn áp lực thắng thua công "
        "khai gây căng thẳng cảm xúc cho trẻ.",
    (2026, "de85", 2):
        "Bài mẫu đi theo hướng phần lớn không đồng ý: thích ứng cần "
        "thiết nhưng không thay thế phòng ngừa.",
    (2026, "de88", 2):
        "Bài mẫu đi theo hướng phần lớn không đồng ý: tin tức liên quan "
        "đời sống và đáng theo dõi khi chọn lọc.",
    (2026, "de89", 2):
        "Bài mẫu phán quyết xu hướng chủ yếu tích cực, với điều kiện luật "
        "công bằng và có hợp tác.",
    (2026, "de105", 1):
        "Bài mẫu phán quyết xu hướng chủ yếu tiêu cực: chi tiêu nuôi bất "
        "an, chi lặp lại và nâng chuẩn khiến người khác thấy buộc phải theo.",
    (2026, "de115", 1):
        "Bài mẫu phán quyết xu hướng chủ yếu tích cực: chi tiêu hỗ trợ "
        "sinh kế địa phương và tiếp xúc trực tiếp tăng hiểu biết, dù "
        "điểm đến chịu áp lực.",
}

TASK_TYPE_REPLACEMENTS = {
    (2026, "de85"):
        "extent agree/disagree; instead of preventing = thay phòng ngừa "
        "bằng sống chung (phép thay thế, không phải chọn một trong hai việc)",
    (2026, "de88"):
        "extent agree/disagree; news has no connection + waste of time "
        "(hai mệnh đề đều phải trả lời)",
    (2026, "de89"):
        "two-part: (1) how does competitiveness affect individuals? "
        "(2) positive or negative trend?",
    (2026, "de95"):
        "extent agree/disagree; ban on ALL forms + serves no useful "
        "purpose + can be damaging + society would benefit",
    (2026, "de105"): "why + positive/negative development",
    (2026, "de115"): "why + positive/negative development",
    (2026, "de110"):
        "positive or negative development; lập trường chính chủ yếu "
        "tích cực, phía đối lập chủ yếu tiêu cực",
    (2026, "de106"):
        "extent; phân biệt gánh nặng chứng minh: đồng ý phần lớn = "
        "mặc định hoàn trả trừ khi chuyển giao tự nguyện có hồ sơ; "
        "không đồng ý phần lớn = không mặc định, chỉ trả khi chứng "
        "minh lấy bất hợp pháp",
}

LABEL_REPLACEMENTS = {
    "Phần lớn đồng ý (theo pilot)": "Phần lớn đồng ý",
    "Phần lớn không đồng ý (theo pilot)": "Phần lớn không đồng ý",
    "Guided-positive: xu hướng tích cực":
        "Bài mẫu có hướng dẫn: xu hướng tích cực",
    "Guided-negative: xu hướng chủ yếu tiêu cực":
        "Bài mẫu có hướng dẫn: xu hướng chủ yếu tiêu cực",
    "Mặc định: mainly negative (chưa có route positive)":
        "Chủ yếu tiêu cực",
    "Mặc định: mainly positive (chưa có route negative)":
        "Chủ yếu tích cực",
}
LABEL_BY_PROMPT = {
    (2026, "de124"): "Nguyên nhân và giải pháp khuyến khích đi xe đạp",
    (2026, "de129"): "Nguyên nhân các nơi ngày càng giống nhau",
    (2026, "de130"): "Điều nghệ thuật cho thấy về đời sống",
    (2026, "de134"): "Quảng cáo kém ảnh hưởng hơn: nguyên nhân và đánh giá",
    (2026, "de136"): "Tin tức ảnh hưởng hơn: nguyên nhân và đánh giá",
    (2026, "de139"): "Áp lực của cha mẹ: nguyên nhân và đánh giá",
}

# Exact learner-facing rewrites where generic rules would mangle meaning.
EXACT = {
    "Topic pair de50 không có finding (printed books/physical books đạt) "
    "— vẫn sửa IPA/điều kiện trong tab2, không ghi finding.":
        "Printed books nhấn bản in giấy, physical books nhấn vật thể; "
        "hai cụm gần thay thế được trong đề này.",
    "Không có finding topic-card cho de50; IPA cũ đã đúng, giữ nguyên. "
    "Physical books nhấn vật thể, printed books nhấn bản in giấy — gần "
    "thay thế được trong đề này.":
        "Physical books nhấn vật thể, printed books nhấn bản in giấy — "
        "gần thay thế được trong đề này.",
    "slot cũ benefit/concede/compare/overall được thay bằng "
    "b2s1-b2s5/conclusion có words+structure đầy đủ":
        "Thân bài 2 đi đủ năm câu: mở rộng lợi ích → cơ chế → minh họa "
        "→ nhượng bộ có giới hạn → hệ quả, rồi kết bài chốt lập trường",
    "Nhãn default che mất stance positive (lỗi gốc) — label ghi rõ "
    "positive, key giữ default.":
        "Để nhãn mặc định che mất lập trường tích cực: ghi rõ xu hướng "
        "tích cực ngay ở lập trường.",
    "Stance default thực chất là positive — phải ghi nhãn rõ.":
        "Lập trường ở đây là tích cực và phải ghi rõ như vậy.",
    "Default ở đây là disadvantages greater; advantages_outweigh là "
    "stance đối lập.":
        "Lập trường chính ở đây là bất lợi lớn hơn; phía đối lập cho "
        "rằng lợi ích lớn hơn.",
    "Không cần stance đồng ý/phản đối; intro2 báo trước nguyên nhân "
    "chính và hướng giải pháp.":
        "Không cần lập trường đồng ý/phản đối; câu lập trường báo trước "
        "nguyên nhân chính và hướng giải pháp.",
    "Không cần stance agree/disagree.":
        "Không cần lập trường đồng ý/phản đối.",
    "Kết luận khớp intro đã sửa": "Kết luận khớp lập trường ở mở bài",
    "Cue cắt giữa cụm handwriting still supports fine: tab cấu trúc "
    "dạy mảnh vỡ.":
        "Không cắt cụm từ then chốt giữa cụm cố định như handwriting "
        "still supports fine.",
    "Thiếu words/structure ở mẫu guided: tab Từ vựng/Cấu trúc phải "
    "fallback pattern chung.":
        "Mỗi câu mẫu cần cụm từ then chốt và khung cấu trúc của chính "
        "câu đó, không dùng mẫu chung.",
    "Paraphrase trong intro1 đã sửa: giữ chủ thể, lượng từ, mức chắc "
    "chắn, phạm vi và cả hai vế của đề.":
        "Câu diễn đạt lại ở mở bài giữ chủ thể, lượng từ, mức chắc "
        "chắn, phạm vi và cả hai vế của đề.",
}

# Tab-1 analysis lines that described an old draft's errors (2025
# de46-de60): rewritten as present-tense guidance for the learner.
ANALYSIS_GUIDANCE = {
    (2025, "de47", 1):
        "Không đổi câu diễn đạt lại thành 'more benefits than drawbacks': "
        "cách đổi đó thêm phép so sánh outweigh không có trong đề và "
        "thêm major.",
    (2025, "de48", 0):
        "Vế B không nói chính phủ chịu trách nhiệm thay cá nhân, mà bảo "
        "đảm quyền tiếp cận; không đổi câu diễn đạt lại thành 'bear "
        "primary responsibility for maintaining citizens' health' vì "
        "làm lệch vế B.",
    (2025, "de48", 2):
        "Kết bài quan điểm B không dùng 'only the state can...' theo "
        "cách tuyệt đối hoá, vì mâu thuẫn nhượng bộ trách nhiệm cá nhân.",
    (2025, "de49", 0):
        "Đề vế A là schools select students (tuyển chọn đầu vào), khác "
        "cơ chế grouping by ability trong lớp; luận điểm phải nối rõ hai "
        "cơ chế hoặc quay về tuyển chọn.",
    (2025, "de50", 0):
        "Vế A dựa trên khả năng lưu trữ điện tử toàn bộ văn bản, không "
        "chỉ tiện lợi của e-book; không đổi câu diễn đạt lại thành "
        "'entirely replaced'.",
    (2025, "de50", 1):
        "Kết bài quan điểm A không đổi tiêu chí từ necessary sang "
        "practical ('electronic formats are more practical').",
    (2025, "de50", 2):
        "Thân bài 2 quan điểm A phải tách rõ lưu trữ, tìm kiếm và phân "
        "phối, không liệt kê tiện lợi/truy cập chồng lấn.",
    (2025, "de51", 2):
        "Không lặp ý doanh thu giúp nội dung miễn phí ở hai câu liên tiếp.",
    (2025, "de52", 1):
        "Không đồng ý phần lớn không nói 'transformed society in "
        "overwhelmingly positive ways': mạnh hơn mức phần lớn và không "
        "trả lời phép cân outweigh.",
    (2025, "de52", 2):
        "Đồng ý hoàn toàn không thu hẹp chủ thể thành excessive "
        "mobile-device use: đề nói về công nghệ, không chỉ cách dùng "
        "quá mức.",
    (2025, "de54", 0):
        "Không đổi câu diễn đạt lại thành 'brings more benefits or "
        "erodes national identities': cách đổi đó thêm phép cân "
        "outweigh và đổi loss thành erodes.",
    (2025, "de54", 2):
        "Minh họa phải nối cơ chế nhân quả về luận điểm: thu nhập từ "
        "thương nhân tài trợ lớp ngôn ngữ chưa tự nó chứng minh làm "
        "giàu xã hội.",
    (2025, "de55", 0):
        "Vế A là single global legal system (một hệ thống), không phải "
        "harmonisation/coordination từng phần; minh họa EU không phải "
        "một bộ luật thống nhất nên không minh họa được vế A.",
    (2025, "de55", 1):
        "Mệnh đề quan hệ phải hoà hợp số: 'which increases costs' chỉ "
        "được một chủ thể số ít, không chỉ complex legal environments.",
    (2025, "de55", 2):
        "Câu lập trường quan điểm B không thêm common standards: đó là "
        "vị trí tích hợp, làm mờ ranh giới quan điểm B; cụm từ then "
        "chốt phải có nguyên văn trong câu.",
    (2025, "de56", 1):
        "Câu lập trường không đồng ý phần lớn phải nói rõ không đồng ý "
        "với only/exclusion, không chỉ nói nhân văn/khoa học xã hội "
        "có lợi.",
    (2025, "de56", 2):
        "Đồng ý hoàn toàn giữ điều kiện genuinely scarce của đề; điều "
        "kiện mới như private markets may underfund phải ghi rõ là giới "
        "hạn của lập trường.",
    (2025, "de57", 0):
        "Mệnh đề là thay thế trách nhiệm (rather than), không phải hợp "
        "tác quốc tế có ích hay không; câu diễn đạt lại không thêm "
        "primary và không đổi an organisation thành organisations.",
    (2025, "de57", 1):
        "Đề agree/disagree thuần không hỏi mức độ: không chèn largely "
        "vào lập trường không đồng ý.",
    (2025, "de57", 2):
        "Nhãn chức năng phải khớp câu: câu cơ chế diễn đàn chung không "
        "phải câu cân trọng lượng, và cụm từ then chốt phải có nguyên "
        "văn trong câu.",
    (2025, "de58", 0):
        "Mệnh đề là more positive stories, không phải positive-only hay "
        "quota; không dựng hạn ngạch tin tích cực để phản bác.",
    (2025, "de58", 1):
        "Câu diễn đạt lại không đổi thành increase the proportion... "
        "broadcast: cách đổi đó thu hẹp media thành phát sóng và thêm "
        "proportion.",
    (2025, "de58", 2):
        "Câu lập trường và kết bài không lặp nguyên văn nhau; luận "
        "điểm nêu điều kiện credible/accuracy như thân bài.",
    (2025, "de59", 0):
        "Phép so sánh là better for learning how people lived; lập luận "
        "chỉ về hứng thú/thu hút công chúng chưa đủ chứng minh học "
        "tốt hơn.",
    (2025, "de59", 1):
        "Minh họa phải ủng hộ đúng phía: ví dụ kết thúc bằng tra hồi ký "
        "cho thấy phim chưa đủ, lệch phía đồng ý phần lớn.",
    (2025, "de59", 2):
        "Đồng ý hoàn toàn không thêm alone vào phía đối lập (written "
        "documents alone) để làm nhẹ phía đó.",
    (2025, "de60", 0):
        "Mệnh đề gồm chính sách (không ép) và lý do (thiếu năng khiếu "
        "tự nhiên); câu diễn đạt lại không đổi natural ability thành "
        "find it especially difficult.",
    (2025, "de60", 1):
        "Đồng ý không đổi thành not remain compulsory for every pupil "
        "kèm lý do thiếu hỗ trợ phân hoá: đó là lý do mới ngoài năng "
        "khiếu.",
    (2025, "de60", 2):
        "Đề không hỏi mức độ: không dùng largely disagree, và cụm từ "
        "then chốt phải có nguyên văn trong câu.",
}

STANCE_KEYS = [
    ("largely_agree", "đồng ý phần lớn"),
    ("largely_disagree", "không đồng ý phần lớn"),
    ("completely_agree", "đồng ý hoàn toàn"),
    ("completely_disagree", "không đồng ý hoàn toàn"),
    ("view_a_stronger", "quan điểm A mạnh hơn"),
    ("view_b_stronger", "quan điểm B mạnh hơn"),
    ("advantages_outweigh", "lợi ích lớn hơn"),
    ("disadvantages_outweigh", "bất lợi lớn hơn"),
    ("view_a", "quan điểm A"),
    ("view_b", "quan điểm B"),
]

RELATION_CODES = {
    "forecast_to_body1": "báo trước luận điểm thân bài 1",
    "stance_forecast": "báo trước lập trường",
    "reason": "lý do",
    "additional_reason": "lý do bổ sung",
    "consequence": "hệ quả",
    "example": "minh họa",
    "mechanism": "cơ chế",
    "specification": "cụ thể hóa",
    "contrast_or_addition_between_bodies": "chuyển đoạn tương phản/bổ sung",
    "synthesis_conclusion": "tổng hợp kết bài",
    "weighing": "cân trọng lượng",
    "synthesis": "tổng hợp",
    "stance": "lập trường",
}


# --- Re-sample blockers: Mặc định labels, machine chain codes, de95/de1
# Exact stance labels where "Mặc định" carried no learner meaning;
# derived from each stance's intro2/position. Content uses of
# "mặc định" (2026 de106 refund default, de151 alternatives) stay.
LABEL_BY_STANCE = {
    (2025, "de5", "default"): "Chủ yếu tích cực",
    (2025, "de6", "default"): "Nguyên nhân và giải pháp giảm rác thải",
    (2025, "de7", "default"):
        "Giáo dục quan trọng hơn tiến bộ kinh tế",
    (2025, "de14", "default"): "Lợi ích lớn hơn bất lợi",
    (2025, "de15", "default"): "Lợi ích lớn hơn bất lợi",
    (2025, "de21", "default"):
        "Hai mặt: lợi cho người mua, hại cho nhân viên và cửa hàng nhỏ",
    (2025, "de23", "default"): "Nguyên nhân và lợi ích lớn hơn bất lợi",
    (2025, "de24", "default"): "Chủ yếu tiêu cực",
    (2025, "de25", "default"): "Chủ yếu tiêu cực",
    (2025, "de26", "default"): "Nguyên nhân và giải pháp bảo vệ loài",
    (2025, "de27", "default"):
        "Tin tức quan trọng, cần cân bằng tin tích cực đáng tin",
    (2025, "de28", "default"): "Nguyên nhân và tác động hai mặt",
    (2025, "de29", "default"): "Nguyên nhân và phục hồi thay trừng phạt",
    (2025, "de30", "default"):
        "Thách thức định kiến giới hạn lựa chọn môn học",
    (2025, "de31", "default"):
        "Nguyên nhân và giải pháp bảo vệ môi trường sống",
    (2025, "de36", "default"): "Chủ yếu tích cực",
    (2025, "de51", "default"): "Chủ yếu tích cực có điều kiện",
    (2025, "de76", "default"):
        "Quảng cáo có mục tiêu hiệu quả nhất có điều kiện",
    (2025, "de79", "default"):
        "Chuyển sang xe đạp tốt hơn khi an toàn và khả thi",
    (2025, "de85", "default"):
        "Bất lợi mù chữ và lớp học miễn phí gắn nhu cầu",
    (2025, "de87", "default"): "Lợi ích lớn hơn bất lợi",
    (2025, "de90", "default"): "Bất lợi lớn hơn lợi ích",
    (2025, "de92", "default"): "Chủ yếu tiêu cực",
    (2025, "de96", "default"): "Tiêu cực nhìn chung",
    (2025, "de98", "default"):
        "Nghệ thuật hé lộ trải nghiệm và ý nghĩa chung",
    (2025, "de99", "default"): "Lợi ích lớn hơn bất lợi",
    (2025, "de100", "default"):
        "Áp lực đô thị và giải pháp quy hoạch, dịch vụ",
    (2025, "de101", "default"):
        "Làm việc chăm chỉ có giá trị nhưng không phải lúc nào cũng có lợi",
    (2025, "de103", "default"):
        "Năm nghỉ: trưởng thành và kinh nghiệm, kèm chi phí và khó "
        "quay lại học",
    (2026, "de3", "default"):
        "Nguyên nhân và giải pháp ăn uống lành mạnh",
    (2026, "de20", "default"): "Hỗ trợ thực phẩm địa phương cạnh tranh",
    (2026, "de32", "default"):
        "Khoa học thu hút ít học sinh: nguyên nhân và hệ quả",
    (2026, "de36", "default"):
        "Thất nghiệp thanh niên: tác động và giải pháp",
    (2026, "de39", "default"):
        "Trang phục phương Tây: nguyên nhân và đánh giá có điều kiện",
    (2026, "de41", "default"):
        "Nguyên nhân và đánh giá tiêu cực có điều kiện",
    (2026, "de42", "default"):
        "Nguyên nhân và đánh giá tích cực có điều kiện",
    (2026, "de43", "default"):
        "Bất lợi mù chữ và giải pháp của chính phủ",
    (2026, "de47", "default"):
        "Nguyên nhân mất tập trung và giải pháp ở nhà, trường",
    (2026, "de48", "default"):
        "Rào cản vận động và chương trình cá nhân hóa",
    (2026, "de52", "default"): "Nguyên nhân và lợi ích lớn hơn bất lợi",
    (2026, "de54", "default"):
        "Lợi ích lớn hơn bất lợi khi còn không gian mở khác",
    (2026, "de55", "default"):
        "Tham vọng quan trọng, tích cực khi có giới hạn đạo đức",
    (2026, "de57", "default"):
        "Chủ yếu tiêu cực khi hành vi xấu được dung thứ vì nổi tiếng",
    (2026, "de68", "default"): "Nguyên nhân và giải pháp tái chế",
    (2026, "de79", "default"):
        "Tích cực: tiếp xúc sớm với thiết bị có ích khi được hướng dẫn",
    (2026, "de89", "default"):
        "Chủ yếu tích cực khi luật công bằng và có hợp tác",
    (2026, "de91", "default"):
        "Nguyên nhân quá tải đô thị và giải pháp hai hướng",
    (2026, "de110", "default"): "Chủ yếu tích cực",
    (2026, "de110", "negative"): "Chủ yếu tiêu cực",
    (2026, "de112", "default"): "Nguyên nhân và vấn đề gây ra",
    (2026, "de114", "default"): "Thể chế công bằng quan trọng nhất",
    (2026, "de145", "default"): "Hệ quả và giải pháp",
    (2026, "de147", "default"):
        "Tin tức quan trọng, cần tin tích cực đáng tin",
    (2026, "de149", "default"): "Vấn đề và cách giảm sử dụng ô tô",
    (2026, "de152", "default"): "Nguyên nhân và giải pháp giảm tái phạm",
}

# 2025 de95: the prompt claims diet/exercise are NOT ESSENTIAL;
# disagree intro/conclusion must reject that claim, not the stronger
# strawman "unnecessary". Keyed by old EN, applied to academic slots
# and the 2025 base records with the same sentence.
DE95_REPLACEMENTS = {
    "While I acknowledge that genetics and medical care also affect "
    "lifespan, I largely disagree that healthy eating and exercise "
    "are unnecessary, because they can reduce disease risk and "
    "improve the chances of healthy living.": (
        "While I acknowledge that genetics and medical care also "
        "affect lifespan, I largely disagree that healthy eating and "
        "exercise are not essential for a long and healthy life, "
        "because they can reduce disease risk and improve the "
        "chances of healthy living.",
        "Dù thừa nhận di truyền và chăm sóc y tế cũng ảnh hưởng tuổi "
        "thọ, tôi phần lớn không đồng ý rằng ăn uống lành mạnh và "
        "vận động không thiết yếu để sống lâu và khỏe mạnh, vì chúng "
        "có thể giảm nguy cơ bệnh và tăng cơ hội sống khỏe.",
        "Phần lớn không đồng ý: ăn uống và vận động vẫn thiết yếu, "
        "dù di truyền và y tế cũng ảnh hưởng tuổi thọ"),
    "I reject the claim that healthy eating and exercise are "
    "unnecessary because they improve the chances of good health "
    "and reduce disease risk, although genetics and medical care "
    "also have an influence.": (
        "I largely reject the claim that healthy eating and exercise "
        "are not essential for a long and healthy life, because they "
        "improve the chances of good health and reduce disease risk, "
        "although genetics and medical care also have an influence.",
        "Tôi phần lớn phản đối nhận định rằng ăn uống lành mạnh và "
        "vận động không thiết yếu để sống lâu và khỏe mạnh, vì chúng "
        "tăng cơ hội sống khỏe và giảm nguy cơ bệnh, dù di truyền "
        "cùng chăm sóc y tế cũng có ảnh hưởng.",
        "Phần lớn phản đối: ăn uống và vận động vẫn thiết yếu cho "
        "sống lâu và khỏe mạnh"),
    "While genetics and medical advances affect lifespan, I "
    "completely disagree that healthy eating and exercise are "
    "unnecessary, because they are important ways to reduce disease "
    "risk and support long-term health.": (
        "While genetics and medical advances affect lifespan, I "
        "completely disagree that healthy eating and exercise are "
        "not essential for a long and healthy life, because they are "
        "basic ways to reduce disease risk and support long-term "
        "health.",
        "Dù di truyền và tiến bộ y học ảnh hưởng tuổi thọ, tôi hoàn "
        "toàn không đồng ý rằng ăn uống lành mạnh và vận động không "
        "thiết yếu để sống lâu và khỏe mạnh, vì chúng là những cách "
        "cơ bản để giảm nguy cơ bệnh và hỗ trợ sức khỏe lâu dài.",
        "Hoàn toàn không đồng ý: ăn uống và vận động là thiết yếu, "
        "dù di truyền và y tế cũng ảnh hưởng tuổi thọ"),
}

DE1_VOCAB_OLD = "Schools can embed within existing subjects major international events."
DE1_VOCAB_NEW = "Schools can embed major international events within existing subjects."


def clean_label(label):
    """Learner Vietnamese stance label: no Mặc định bookkeeping, no
    English stance prefixes, no raw codes."""
    s = label.strip()
    s = re.sub(r"^Mặc định:\s*", "", s)
    s = re.sub(r"^Lập trường mặc định của bài mẫu$", "Lập trường bài mẫu", s)
    s = re.sub(r"^Mặc định theo hai câu hỏi của đề$",
               "Trả lời hai câu hỏi của đề", s)
    s = re.sub(r"^Mặc định$", "Lập trường bài mẫu", s)
    for english, viet in (
            ("Largely agree:", "Đồng ý phần lớn:"),
            ("Largely disagree:", "Không đồng ý phần lớn:"),
            ("Completely agree:", "Đồng ý hoàn toàn:"),
            ("Completely disagree:", "Không đồng ý hoàn toàn:"),
            ("Mainly positive:", "Chủ yếu tích cực:"),
            ("Mainly negative:", "Chủ yếu tiêu cực:"),
            ("Positive (key default): mainly positive", "Chủ yếu tích cực"),
            ("Positive (mặc định):", "Tích cực:"),
            ("Positive:", "Tích cực:"),
            ("Negative:", "Tiêu cực:")):
        if s.startswith(english):
            s = viet + s[len(english):]
            break
    for english, viet in (
            ("largely positive", "chủ yếu tích cực"),
            ("mainly positive", "chủ yếu tích cực"),
            ("largely negative", "chủ yếu tiêu cực"),
            ("mainly negative", "chủ yếu tiêu cực"),
            ("alternatives cho tội nhẹ là mặc định tốt hơn",
             "hình phạt thay thế cho tội nhẹ là lựa chọn mặc định tốt hơn")):
        s = s.replace(english, viet)
    s = re.sub(r"\s*\((?:Thân bài|thân bài) [12]\)", "", s)
    s = s.replace("nguyên nhân + giải pháp", "Nguyên nhân và giải pháp")
    s = s.replace("nguyên nhân+vấn đề", "Nguyên nhân và vấn đề")
    s = s.replace("hệ quả+giải pháp", "Hệ quả và giải pháp")
    if s and s[0].islower():
        s = s[0].upper() + s[1:]
    return s


def clean_chain(text):
    s = text
    # re-sample machine codes: mixed relation code, capital slot
    # codes (B2g7_..._s5, B1partialfix_..._ill1, B2_synthesis_c)
    s = s.replace("additional_lý do — Lý do bổ sung", "lý do bổ sung")
    s = s.replace("additional_lý do", "lý do bổ sung")
    s = re.sub(r"\bB[12][A-Za-z0-9]*(?:_[A-Za-z0-9]+)*_s\d+\b",
               "Thân bài 2, câu cuối", s)
    s = re.sub(r"\bB[12][A-Za-z0-9]*(?:_[A-Za-z0-9]+)*_ill\d+\b",
               "Thân bài 1, câu minh họa", s)
    s = re.sub(r"\bB[12]_synthesis_c\b", "câu tổng hợp thân bài 2", s)
    s = re.sub(r"\bB[12][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+\b",
               "câu thân bài", s)
    s = s.replace("illustration_extension", "minh họa mở rộng")
    s = re.sub(r"Thân bài ([12])/primary", r"Thân bài \1", s)
    s = s.replace("(minh họa, không có primary)", "(minh họa)")
    s = s.replace("(không có primary)", "")
    s = s.replace("Chuỗi primary:", "Chuỗi lập luận:")
    s = re.sub(r"\bsynthesis\b", "tổng hợp", s, flags=re.I)
    s = re.sub(r"\bintegrated\b", "tích hợp", s, flags=re.I)
    s = re.sub(r"\blimitation\b", "giới hạn/điều kiện", s, flags=re.I)
    s = s.replace("lập trường (default)", "lập trường")
    s = s.replace("theo lập trường default", "theo lập trường bài mẫu")
    s = re.sub(r"\bdefault\b", "bài mẫu", s, flags=re.I)
    s = re.sub(r"\bprimary\b", "chính", s, flags=re.I)
    s = s.replace("kết bài bài", "kết bài")
    s = re.sub(r"\s*→\s*", " → ", s)
    s = s.replace("lập trường mặc định", "lập trường bài mẫu")
    s = s.replace("mặc định theo bài mẫu", "theo bài mẫu")
    # machine format: intro/-/intro2 → body1/<route>/b1s1: code — ...
    s = re.sub(r"\bintro/-/intro1\b", "Mở bài, câu 1", s)
    s = re.sub(r"\bintro/-/intro2\b", "Mở bài, câu lập trường", s)
    s = re.sub(r"\bconclusion/-/conclusion\b", "Kết bài", s)
    s = re.sub(r"\bbody([12])/[^/\s]+/b[12]s(\d+)[A-Za-z0-9_]*\b",
               r"Thân bài \1, câu \2", s)
    s = re.sub(r"\bbody([12])/[^/\s]+/[A-Za-z0-9_]+\b",
               r"Thân bài \1", s)
    s = re.sub(r"\b[Bb]ody([12])\b", r"Thân bài \1", s)
    s = re.sub(r"\bbody([12])/[^/\s]+/b([12])_(?:six_p_)?"
               r"(branch|detail|result)\b",
               lambda m: f"Thân bài {m.group(1)}, " + {
                   "branch": "minh họa", "detail": "cụ thể hóa",
                   "result": "hệ quả"}[m.group(3)], s)
    for code, label in RELATION_CODES.items():
        s = s.replace(f"{code} —", f"{label} —")
    # slot codes in prose chains
    s = re.sub(r"\bb([12])s(\d+)\b", r"thân \1 câu \2", s)
    s = re.sub(r"\bb([12])_(?:six_p_)?(branch|detail|result)\b",
               lambda m: f"thân {m.group(1)} " + {
                   "branch": "minh họa", "detail": "cụ thể hóa",
                   "result": "hệ quả"}[m.group(2)], s)
    s = re.sub(r"\bb([12])\b", r"thân bài \1", s)
    s = re.sub(r"\bintro1\b", "mở bài câu 1", s)
    s = re.sub(r"\bintro2\b", "mở bài câu lập trường", s)
    s = re.sub(r"\bconclusion\b", "kết bài", s)
    s = re.sub(r"\s*\((?:primary|alternative)\)", "", s)
    s = re.sub(r"\s*\([a-z][a-z0-9]*(?:_[a-z0-9]+)+\)", "", s)
    s = re.sub(r"/[a-z][a-z0-9]*(?:_[a-z0-9]+)+", "", s)
    s = re.sub(r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+){2,}\b", "minh họa", s)
    s = re.sub(r"\bIntro/-/([^:\s]+)", r"Mở bài, \1", s)
    s = re.sub(r"\b(kết bài|mở bài câu \d|mở bài câu lập trường)/-/[^:\s]+",
               r"\1", s)
    s = re.sub(r"\bbranch\b", "minh họa", s)
    s = re.sub(r"\bdetail\b", "cụ thể hóa", s)
    s = re.sub(r"\bresult\b", "hệ quả", s)
    return s


def clean_text(text, kind="prose"):
    if not text:
        return text
    s = EXACT.get(text, text)
    if s != text:
        return s
    if kind == "chain":
        s = clean_chain(s)
    # audit tags / parentheticals
    s = re.sub(r"\s*\((?:finding\s+)?(?:P[012](?:\s+gốc)?|F\d+)"
               r"(?:\s*,\s*(?:P[012]|F\d+|mẫu lặp ở [^)]*))?\)", "", s)
    s = re.sub(r"\s*\(finding [^)]*\)", "", s)
    s = re.sub(r"\s*\(lỗi gốc\)", "", s)
    s = re.sub(r"\s*\(xem (?:pilot )?(?:tab2|PILOT\.md)\)", "", s)
    s = re.sub(r"\s*\(theo pilot\)", "", s)
    s = re.sub(r"\s*\(đã sửa(?: VI)?\)", "", s)
    s = re.sub(r"\s*\(sửa [^)]*\)", "", s)
    s = re.sub(r", sửa P[012]\b.*$", "", s)
    s = re.sub(r"\s*\([^)]*\bP[012]\b[^)]*\)",
               lambda m: (" (đảo lập trường)"
                          if "đảo lập trường" in m.group(0) else ""), s)
    s = re.sub(r"\(sửa cue\)", "", s)
    # old-IPA / eSpeak notes in vocabulary conditions
    s = re.sub(r"\s*IPA cũ[^.;]*[.;]\s*", " ", s)
    s = re.sub(r"\s*VI cũ[^.;]*[.;]\s*", " ", s)
    s = re.sub(r"\s*IPA cũ[^.]*\.\s*$", "", s)
    s = re.sub(r"\s*VI cũ[^.]*\.\s*$", "", s)
    # sau vá / đã sửa bookkeeping
    s = re.sub(r"^Sau vá:\s*", "", s)
    s = s.replace(" sau vá", "").replace("Sau vá ", "")
    s = s.replace("không còn nhãn", "không mang nhãn")
    s = s.replace("không còn giả định", "không giả định")
    s = s.replace("không còn restatement", "không lặp lại ý cũ")
    s = s.replace("không còn Overall", "không dùng Overall")
    s = s.replace("đã sửa", "")
    # stance keys / jargon -> learner wording (prose fields only)
    if kind in ("prose", "chain", "label", "position", "task"):
        for key, label in STANCE_KEYS:
            s = re.sub(rf"\b{key}\b",
                       lambda m, lab=label: lab.capitalize()
                       if m.group(0)[:1].isupper() else lab,
                       s, flags=re.I)
        s = re.sub(r"\bview ([AB]) stronger\b", r"quan điểm \1 mạnh hơn", s)
        s = re.sub(r"\bview ([AB])\b", r"quan điểm \1", s)
        s = re.sub(r"\bView ([AB])\b", r"Quan điểm \1", s)
        s = re.sub(r"\bstance\b", "lập trường", s, flags=re.I)
        s = s.replace("Lập trường phải", "Lập trường phải")
        s = re.sub(r"\balternative route\b", "hướng lập luận thay thế",
                   s, flags=re.I)
        s = re.sub(r"\bprimary route\b", "hướng lập luận chính", s,
                   flags=re.I)
        s = re.sub(r"\broute (?:alternative|alt)\b",
                   "hướng lập luận thay thế", s, flags=re.I)
        s = re.sub(r"\broutes\b", "các hướng lập luận", s, flags=re.I)
        s = re.sub(r"\broute\b", "hướng lập luận", s, flags=re.I)
        s = re.sub(r"\bprimary và alternative\b", "chính và thay thế", s)
        s = re.sub(r"\bprimary\b(?=\s+(?:và|khép))", "chính", s)
        s = re.sub(r"\bPosition C\b", "vị trí tích hợp", s)
        s = re.sub(r"\bwords cue\b", "cụm từ then chốt", s, flags=re.I)
        s = re.sub(r"\bcue words\b", "cụm từ then chốt", s, flags=re.I)
        s = re.sub(r"\bcue\b", "cụm từ then chốt", s, flags=re.I)
        s = re.sub(r"\bslot\b", "câu", s, flags=re.I)
        s = re.sub(r"\bwords rỗng\b", "cụm từ then chốt rỗng", s)
        s = re.sub(r"\bVI gốc\b", "Bản dịch", s)
        s = re.sub(r"\bVI cũ\b", "Bản dịch", s)
        s = re.sub(r"\btopic pair\b", "cặp cụm chủ đề", s, flags=re.I)
        s = re.sub(r"\btab cấu trúc\b", "phần cấu trúc câu", s)
        s = re.sub(r"\btab từ vựng\b", "phần từ vựng", s)
        s = re.sub(r"\btab2\b", "phần từ vựng", s)
        s = re.sub(r"\bbody của chính mình\b", "thân bài của chính mình", s)
        s = re.sub(r"\bBody ([12])\b", r"Thân bài \1", s)
        s = re.sub(r"\bbody ([12])\b", r"thân bài \1", s)
        s = re.sub(r"\bintro–conclusion\b", "mở bài–kết bài", s)
        s = re.sub(r"\bintro2/conclusion\b",
                   "mở bài câu lập trường/kết bài", s)
        s = re.sub(r"\bintro2\b", "mở bài câu lập trường", s, flags=re.I)
        s = re.sub(r"\bintro1\b", "mở bài câu 1", s, flags=re.I)
        s = re.sub(r"\bb([12])s(\d+)\b", r"thân \1 câu \2", s,
                   flags=re.I)
        s = re.sub(r"\bb([12])\b", r"thân bài \1", s, flags=re.I)
        s = re.sub(r"\bconclusion\b", "kết bài", s, flags=re.I)
        s = re.sub(r"\bConclusion\b", "Kết bài", s)
        s = re.sub(r"\bthesis\b", "luận điểm chính", s)
        s = re.sub(r"\bforecast\b", "báo trước", s, flags=re.I)
        s = re.sub(r"\btopic sentence\b", "câu chủ đề", s)
        s = re.sub(r"\blabel ghi rõ\b", "ghi nhãn rõ", s)
        s = re.sub(r"\blabel\b", "nhãn", s)
        s = re.sub(r"\bkey giữ\b", "giữ nguyên", s)
        if kind in ("chain", "label", "position", "task"):
            s = re.sub(r"\bsynthesis\b", "tổng hợp", s, flags=re.I)
            s = re.sub(r"\bintegrated\b", "tích hợp", s, flags=re.I)
            s = re.sub(r"\bkey default\b", "bài mẫu", s, flags=re.I)
            s = re.sub(r"\bdefault\b", "bài mẫu", s, flags=re.I)
            s = re.sub(r"^Intro:\s*", "Mở bài: ", s)
            s = s.replace("mainly negative", "chủ yếu tiêu cực")
            s = s.replace("mainly positive", "chủ yếu tích cực")
            s = s.replace("largely negative", "chủ yếu tiêu cực")
            s = s.replace("largely positive", "chủ yếu tích cực")
            s = s.replace("targeted restrictions", "giới hạn chọn lọc")
            s = s.replace("alternatives mặc định",
                          "hình phạt thay thế là mặc định")
            s = s.replace("kết bài occasional",
                          "kết bài: thỉnh thoảng")
            s = s.replace("elite cần", "vận động viên ưu tú cần")
            s = s.replace(
                "parents primary responsibility for ordinary journeys",
                "trách nhiệm chính của cha mẹ trong hành trình thường ngày")
            s = s.replace("safe travel", "di chuyển an toàn")
    if kind == "structure":
        s = s.replace("; cue:", " — cụm then chốt:")
        s = re.sub(r"\bcue:\s*", "cụm then chốt: ", s)
        s = re.sub(r"\bintro2\b", "lập trường mở bài", s, flags=re.I)
        s = re.sub(r"\bintro1\b", "mở bài câu 1", s, flags=re.I)
    # tidy spacing/punctuation left by removals
    s = re.sub(r"\s{2,}", " ", s)
    s = re.sub(r"\s+([,.;:])", r"\1", s)
    s = s.replace(" .", ".").strip()
    s = re.sub(r"\.\s*\.", ".", s)
    if s and s[0].islower() and kind in ("prose", "chain"):
        s = s[0].upper() + s[1:]
    return s


DE95_OLD = ("lợi ích của thói quen lành mạnh mang tính xác suất chứ "
            "không thể thiếu.")
DE95_NEW = ("lợi ích của thói quen lành mạnh mang tính xác suất chứ "
            "không phải là điều không thể thiếu.")


def main():
    path = ROOT / "academic-v2.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    changed = 0

    def set_field(obj, key, value):
        nonlocal changed
        if obj.get(key) != value:
            obj[key] = value
            changed += 1

    for prompt in data["prompts"]:
        year, pid = prompt["year"], prompt["id"]
        if (year, pid) in TASK_TYPE_REPLACEMENTS:
            set_field(prompt, "task_type",
                      TASK_TYPE_REPLACEMENTS[(year, pid)])
        else:
            set_field(prompt, "task_type",
                      clean_text(prompt.get("task_type", ""), "task"))
        tab1 = prompt["tab1_paraphrase"]
        for para in tab1.get("paraphrases", []):
            set_field(para, "note", clean_text(para.get("note", "")))
        for i, line in enumerate(tab1.get("analysis", [])):
            replacement = (ANALYSIS_REPLACEMENTS.get((year, pid, i))
                           or ANALYSIS_GUIDANCE.get((year, pid, i)))
            tab1["analysis"][i] = replacement or clean_text(line)
            if tab1["analysis"][i] != line:
                changed += 1
        for i, line in enumerate(tab1.get("pitfalls", [])):
            tab1["pitfalls"][i] = clean_text(line)
            if tab1["pitfalls"][i] != line:
                changed += 1
        guided = prompt.get("guided") or {}
        gtab1 = guided.get("tab1_paraphrase") or {}
        for para in gtab1.get("paraphrases", []):
            set_field(para, "note", clean_text(para.get("note", "")))
        for key in ("analysis", "pitfalls"):
            for i, line in enumerate(gtab1.get(key, [])):
                gtab1[key][i] = clean_text(line)
                if gtab1[key][i] != line:
                    changed += 1
        for vocab in guided.get("tab2_vocabulary", []):
            set_field(vocab, "near_synonym_conditions",
                      clean_text(vocab.get("near_synonym_conditions", "")))
            if vocab.get("example_en") == DE1_VOCAB_OLD:
                set_field(vocab, "example_en", DE1_VOCAB_NEW)
        for vocab in prompt.get("tab2_vocabulary", []):
            set_field(vocab, "near_synonym_conditions",
                      clean_text(vocab.get("near_synonym_conditions", "")))
            if vocab.get("example_en") == DE1_VOCAB_OLD:
                set_field(vocab, "example_en", DE1_VOCAB_NEW)
        pair = prompt.get("topic_pair_correction") or {}
        if pair:
            set_field(pair, "near_synonym_conditions",
                      clean_text(pair.get("near_synonym_conditions", "")))
        for stance_id, stance in prompt["stances"].items():
            label = stance.get("label", "")
            if (year, pid) in LABEL_BY_PROMPT and "xem position" in label:
                label = LABEL_BY_PROMPT[(year, pid)]
            label = LABEL_BY_STANCE.get((year, pid, stance_id), label)
            label = LABEL_REPLACEMENTS.get(label, label)
            set_field(stance, "label",
                      clean_text(clean_label(label), "label"))
            set_field(stance, "position",
                      clean_text(stance.get("position", ""), "position"))
            for slot in stance["slots"]:
                if slot.get("en") in DE95_REPLACEMENTS:
                    en, vi, idea = DE95_REPLACEMENTS[slot["en"]]
                    set_field(slot, "en", en)
                    set_field(slot, "vi", vi)
                    set_field(slot, "idea", idea)
                set_field(slot, "idea", clean_text(slot.get("idea", "")))
                set_field(slot, "structure",
                          clean_text(slot.get("structure", ""), "structure"))
                if DE95_OLD in (slot.get("vi") or ""):
                    set_field(slot, "vi",
                              slot["vi"].replace(DE95_OLD, DE95_NEW))
            slots = {s["slot"]: s for s in stance["slots"]}
            for entry in stance.get("tab3_sentence_structure", []):
                if entry.get("formula"):
                    set_field(entry, "formula",
                              slots[entry["slot"]]["structure"])
            stance["tab4_argument_chain"] = [
                clean_text(c, "chain")
                for c in stance.get("tab4_argument_chain", [])]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n",
                    encoding="utf-8")

    # 2025 de95 negation in the source bank too
    source_path = ROOT / "2025.json"
    source = json.loads(source_path.read_text(encoding="utf-8"))
    n_source = 0
    for stance in source["de95"]["stances"].values():
        for section in ("intro", "conclusion"):
            for rec in stance.get(section, {}).values():
                if rec.get("en") in DE95_REPLACEMENTS:
                    en, vi, idea = DE95_REPLACEMENTS[rec["en"]]
                    rec["en"], rec["vi"], rec["idea"] = en, vi, idea
                    n_source += 1
                if DE95_OLD in (rec.get("vi") or ""):
                    rec["vi"] = rec["vi"].replace(DE95_OLD, DE95_NEW)
                    n_source += 1
    source_path.write_text(
        json.dumps(source, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print(f"learner meta cleanup: academic fields changed {changed}, "
          f"2025.json de95 VI fixed {n_source}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
