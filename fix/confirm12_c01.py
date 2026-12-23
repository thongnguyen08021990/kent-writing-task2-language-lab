#!/usr/bin/env python3
"""CONFIRM12 C01/C08/C11 (Tab 1 định nghĩa integrated): analysis
2026 de94 định nghĩa ý kiến tích hợp là phân cấp mục tiêu/phương
tiện (giáo dục là mục tiêu, kể chuyện/tương tác là phương tiện)
= view_b_stronger, mâu thuẫn stance integrated ngang phần của
chính đề (label/position/intro2/conclusion: giáo dục và thưởng
thức chia sẻ mục đích, mỗi bên một phần đáng kể). Quét toàn
corpus: 65 đề có stance integrated, 70 dòng analysis/pitfalls
Tab 1 nhắc tích hợp đối chiếu label/position integrated từng
đề, đọc tay. Chỉ de94-2026 sụp stance ở lớp academic; cùng
định nghĩa phân cấp còn ở fragments batch-M (de94: analysis +
label + position) và batch-C (2025 de41: analysis; lớp academic
de41 đã đúng ngang hàng). Một mâu thuẫn cùng lớp: 2025 de63
analysis/pitfalls đòi integrated phán đoán yếu tố mạnh hơn theo
điều kiện, trong khi stance integrated đã ship là không yếu tố
nào mạnh hơn nói chung + phân vai cơ chế (như đề chị em
2026 de84); fragments batch-E còn label cũ "nội dung mạnh hơn
ở cùng thời lượng". Sửa Tab 1/fragments khớp stance đã ship,
không đổi stance/câu mẫu; slot_patches/chain lịch sử trong fragments batch-E giữ nguyên (bản vá cũ, không phải bề mặt học viên), chỉ analysis/pitfalls/label định nghĩa được sync. Chạy không tham số để áp; --check
chỉ kiểm trạng thái đã sửa (guard trong check.js gọi --check).
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

EDITS = {
    "academic-v2.json": [
        ("Ý kiến tích hợp: giáo dục là mục tiêu, kể chuyện/tương "
         "tác là phương tiện tiếp cận bằng chứng.",
         "Ý kiến tích hợp: giáo dục và thưởng thức chia sẻ mục "
         "đích, mỗi bên một phần đáng kể; không mục tiêu nào chỉ "
         "là phương tiện của mục tiêu kia."),
        ("Ý kiến tích hợp vẫn phải phán đoán so sánh, không chỉ "
         "nói both matter.",
         "Ý kiến tích hợp: không yếu tố nào mạnh hơn nói chung; "
         "nội dung định hình hành vi trẻ bắt chước, thời lượng "
         "quyết định mức củng cố và hoạt động bị lấn át."),
        ("Both matter mà không nói yếu tố nào mạnh hơn ở điều "
         "kiện nào là chưa trả lời greater influence.",
         "Chỉ nói cả hai đều quan trọng mà không phân vai nội "
         "dung/thời lượng là chưa trả lời greater influence: "
         "phải nói rõ mỗi yếu tố quyết định phần nào."),
    ],
    "fragments/batch-M.json": [
        ("Integrated: giáo dục là mục tiêu, kể chuyện/tương tác "
         "là phương tiện tiếp cận bằng chứng.",
         "Integrated: giáo dục và thưởng thức chia sẻ mục đích, "
         "mỗi bên một phần đáng kể; không mục tiêu nào chỉ là "
         "phương tiện của mục tiêu kia."),
        ('"label": "Tích hợp: giáo dục là mục tiêu, hấp dẫn là '
         'phương tiện"',
         '"label": "Tích hợp: giáo dục và thưởng thức chia sẻ '
         'mục đích"'),
        ("intro2/conclusion đặt giáo dục trung tâm, kể chuyện, "
         "tương tác giúp tiếp cận bằng chứng.",
         "intro2/conclusion cho giáo dục và thưởng thức mỗi bên "
         "một phần đáng kể của mục đích, không mục tiêu nào "
         "nuốt mục tiêu kia."),
    ],
    "fragments/batch-C.json": [
        ("Integrated: giáo dục là lõi, trưng bày hấp dẫn là "
         "phương tiện.",
         "Integrated: giải trí và giáo dục ngang hàng, phân chia "
         "không gian và tiêu chuẩn đánh giá; không mục đích nào "
         "chỉ là phương tiện của mục đích kia."),
    ],
    "fragments/batch-E.json": [
        ("Integrated vẫn phải phán đoán so sánh, không chỉ nói "
         "both matter.",
         "Integrated: không yếu tố nào mạnh hơn nói chung; nội "
         "dung định hình hành vi bắt chước, thời lượng quyết "
         "định mức củng cố/lấn át."),
        ("Both matter mà không nói yếu tố nào mạnh hơn ở điều "
         "kiện nào là chưa trả lời greater influence.",
         "Chỉ nói cả hai đều quan trọng mà không phân vai nội "
         "dung/thời lượng là chưa trả lời greater influence: "
         "phải nói rõ mỗi yếu tố quyết định phần nào."),
        ("Tích hợp có phán đoán: nội dung mạnh hơn ở cùng thời "
         "lượng, thời lượng đặt mức tiếp xúc",
         "Tích hợp: nội dung và thời lượng tác động cùng nhau, "
         "không yếu tố nào mạnh hơn nói chung"),
    ],
}

OLD_ABSENT = [
    "giáo dục là mục tiêu, kể chuyện/tương tác là phương tiện",
    "giáo dục là mục tiêu, hấp dẫn là phương tiện",
    "giáo dục là lõi, trưng bày hấp dẫn là phương tiện",
    "đặt giáo dục trung tâm",
    "vẫn phải phán đoán so sánh, không chỉ nói both matter",
    "mà không nói yếu tố nào mạnh hơn ở điều kiện nào",
    "Tích hợp có phán đoán: nội dung mạnh hơn ở cùng thời lượng",
]
# Định nghĩa integrated dạng phân cấp mục tiêu/phương tiện hoặc
# lõi/phương tiện trong dòng Tab 1: lớp lỗi C01/C08 không tái xuất.
HIERARCHY = re.compile(
    r"(tích hợp|integrated)[^.\n]*"
    r"(là mục tiêu|là lõi|là trung tâm)[^.\n]*phương tiện",
    re.IGNORECASE)


def check():
    bad = []
    acad = json.loads((ROOT / "academic-v2.json")
                      .read_text(encoding="utf-8"))
    prompts = acad["prompts"]
    integrated = [p for p in prompts if "integrated" in p["stances"]]
    if len(integrated) != 65:
        bad.append(f"integrated prompts {len(integrated)} != 65")
    mention = 0
    for p in prompts:
        tab1 = p["tab1_paraphrase"]
        for field in ("analysis", "pitfalls"):
            for line in tab1.get(field, []):
                if "tích hợp" in line.lower():
                    mention += 1
                if HIERARCHY.search(line):
                    bad.append(f"{p['year']}-{p['id']} {field}: {line}")
    if mention != 70:
        bad.append(f"dòng Tab 1 nhắc tích hợp {mention} != 70")
    by_key = {f"{p['year']}-{p['id']}": p for p in prompts}
    pins = {
        "2026-de94": "giáo dục và thưởng thức chia sẻ mục đích, "
                     "mỗi bên một phần đáng kể",
        "2025-de41": "giải trí và giáo dục ngang hàng",
        "2025-de63": "không yếu tố nào mạnh hơn nói chung; nội "
                     "dung định hình hành vi trẻ bắt chước",
    }
    for key, pin in pins.items():
        lines = by_key[key]["tab1_paraphrase"]["analysis"]
        if not any(pin in line for line in lines):
            bad.append(f"{key} analysis thiếu pin: {pin}")
    for fn in ["academic-v2.json"] + sorted(
            str(p.relative_to(ROOT))
            for p in (ROOT / "fragments").glob("*.json")):
        text = (ROOT / fn).read_text(encoding="utf-8")
        for old in OLD_ABSENT:
            if old in text:
                bad.append(f"{fn}: còn '{old}'")
    for fn, pin in [
            ("fragments/batch-M.json",
             "Tích hợp: giáo dục và thưởng thức chia sẻ mục đích"),
            ("fragments/batch-C.json",
             "Integrated: giải trí và giáo dục ngang hàng"),
            ("fragments/batch-E.json",
             "không yếu tố nào mạnh hơn nói chung; nội dung định "
             "hình hành vi bắt chước")]:
        if pin not in (ROOT / fn).read_text(encoding="utf-8"):
            bad.append(f"{fn}: thiếu pin '{pin}'")
    if bad:
        print("confirm12_c01 CHECK FAIL:", "; ".join(bad))
        return 1
    print("confirm12_c01 CHECK OK: Tab 1 integrated de94-2026/"
          "de41-2025 ngang phần, de63-2025 không bên nào mạnh "
          "hơn nói chung + phân vai; 65 đề integrated/70 dòng "
          "nhắc tích hợp, 0 định nghĩa phân cấp mục tiêu/phương "
          "tiện ở academic + fragments")
    return 0


def apply():
    for fn, edits in EDITS.items():
        path = ROOT / fn
        text = path.read_text(encoding="utf-8")
        for old, new in edits:
            assert text.count(old) == 1, (fn, old, text.count(old))
            text = text.replace(old, new)
        path.write_text(text, encoding="utf-8")
        print(fn, f"patched {len(edits)}")
    return check()


if __name__ == "__main__":
    sys.exit(check() if "--check" in sys.argv else apply())
