#!/usr/bin/env python3
"""CONFIRM11 C15 (2026 de58 + 2025 de50 printed books): model
conclusion dùng "need device-independent access" với nghĩa không
cần thiết bị, mâu thuẫn Tab 2 của chính đề (device-independent =
dùng cùng văn bản trên phone/tablet/computer, vẫn cần một thiết
bị; không phải device-free). Ý câu kết là truy cập không cần
thiết bị (intro2/b2s1: access that does not depend on a device;
bản in dùng được khi thiết bị/tài khoản không còn dùng được), và
2025 de50 cùng hình (Tab 2 dạy device-free, câu kết dùng
device-independent). Quét toàn corpus: 45 Tab 2 term có điều kiện
"không phải …" đối chiếu câu mẫu cùng đề, đọc tay — chỉ cụm này
sai; mọi bản sao device-independent/device-free ở source/overlay/
fragments đã kiểm. Sửa: câu mẫu + VI/idea/chain -> device-free
access / tiếp cận không cần thiết bị; Tab 2 de58-2026 đổi term
thành device-free access (near-synonym device-independent access
kèm điều kiện phân biệt ngược lại) để usage_kind in_sentence vẫn
đúng nguyên văn. Fragments batch-K còn giữ điều kiện Tab 2 sai cũ
("nhấn không cần máy/tài khoản") nên sửa cả lớp fragments.
Chạy không tham số để áp; --check chỉ kiểm trạng thái đã sửa.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

TAB2_OLD = {
    "academic-v2.json": [
        ('"term": "device-independent access"',
         '"term": "device-free access"'),
        ('"ipa_br": "/dɪˈvaɪs ˌɪndɪˈpendənt ˈækses/"',
         '"ipa_br": "/dɪˈvaɪs friː ˈækses/"'),
        ('"vi": "truy cập không phụ thuộc thiết bị"',
         '"vi": "tiếp cận không cần thiết bị"'),
        ('"near_synonym": "free access"',
         '"near_synonym": "device-independent access"'),
        ('"near_synonym_conditions": "Free access là miễn phí; '
         'device-independent là không phụ thuộc một thiết bị cụ thể '
         '— vẫn có thể cần một thiết bị nào đó — không phải không '
         'cần thiết bị (device-free), và không nói về tài khoản hay '
         'chi phí."',
         '"near_synonym_conditions": "Device-independent access là '
         'dùng cùng một văn bản trên điện thoại, máy tính bảng hoặc '
         'máy tính — vẫn cần một thiết bị nào đó; device-free '
         'access là tiếp cận không cần thiết bị nào, như sách in. '
         'Free access là miễn phí, không nói về thiết bị."'),
        ('"example_en": "Device-independent access lets readers use '
         'the same text on a phone, tablet or computer."',
         '"example_en": "Printed books offer device-free access '
         'on a train or in a village without power."'),
        ('"example_vi": "Truy cập không phụ thuộc thiết bị cho phép '
         'người đọc dùng cùng một văn bản trên điện thoại, máy tính '
         'bảng hoặc máy tính."',
         '"example_vi": "Sách in cho phép tiếp cận không cần thiết '
         'bị trên tàu hoặc ở nơi không có điện."'),
        ('"source_url": "https://dictionary.cambridge.org/dictionary'
         '/english/independent"',
         '"source_url": "https://dictionary.cambridge.org/dictionary'
         '/english/device"'),
        ('"source_name": "Cambridge Dictionary (UK) — component/'
         'lemma headword: independent"',
         '"source_name": "Cambridge Dictionary (UK) — component/'
         'lemma headword: device"'),
    ],
    "fragments/batch-K.json": [
        ('"term": "device-independent access"',
         '"term": "device-free access"'),
        ('"ipa_br": "/dɪˈvaɪs ˌɪndɪˈpendənt ˈækses/"',
         '"ipa_br": "/dɪˈvaɪs friː ˈækses/"'),
        ('"vi": "truy cập không phụ thuộc thiết bị"',
         '"vi": "tiếp cận không cần thiết bị"'),
        ('"near_synonym": "free access"',
         '"near_synonym": "device-independent access"'),
        ('"near_synonym_conditions": "Free access là miễn phí; '
         'device-independent nhấn không cần máy/tài khoản."',
         '"near_synonym_conditions": "Device-independent access là '
         'dùng cùng một văn bản trên điện thoại, máy tính bảng hoặc '
         'máy tính — vẫn cần một thiết bị nào đó; device-free '
         'access là tiếp cận không cần thiết bị nào, như sách in. '
         'Free access là miễn phí, không nói về thiết bị."'),
        ('"example_en": "Print offers device-independent access."',
         '"example_en": "Printed books offer device-free access '
         'on a train or in a village without power."'),
        ('"example_vi": "Sách in đem lại truy cập không phụ thuộc '
         'thiết bị."',
         '"example_vi": "Sách in cho phép tiếp cận không cần thiết '
         'bị trên tàu hoặc ở nơi không có điện."'),
        ('"source_url": "https://dictionary.cambridge.org/dictionary'
         '/english/independent"',
         '"source_url": "https://dictionary.cambridge.org/dictionary'
         '/english/device"'),
    ],
}

GENERIC = [
    ("need device-independent access", "need device-free access"),
    ("need device-independent [nội dung]",
     "need device-free [nội dung]"),
    # words cue nguyên văn (dòng riêng trong mảng words) và tóm
    # tắt structure/formula fragments; không đụng near_synonym +
    # điều kiện phân biệt Tab 2 vừa ghi ở trên.
    ('\n        "device-independent access"',
     '\n        "device-free access"'),
    ('\n              "device-independent access"',
     '\n              "device-free access"'),
    ("device-independent access …", "device-free access …"),
    ("cần sử dụng không phụ thuộc thiết bị",
     "cần tiếp cận không cần thiết bị"),
    ("khả năng tiếp cận không phụ thuộc thiết bị",
     "khả năng tiếp cận không cần thiết bị"),
    ("không phụ thuộc thiết bị/tài khoản",
     "không cần thiết bị/tài khoản"),
]

FILES = ["2025.json", "2026.json", "academic-v2.json",
         "fragments/batch-K.json"]
# device-independent (thường) còn lại duy nhất: near_synonym
# Tab 2 de58-2026 (overlay + fragments batch-K); điều kiện phân
# biệt viết hoa đầu câu "Device-independent access là …".
EXPECTED_REMAINING = {"2025.json": 0, "2026.json": 0,
                      "academic-v2.json": 1,
                      "fragments/batch-K.json": 1}


def check():
    bad = []
    for fn in FILES:
        text = (ROOT / fn).read_text(encoding="utf-8")
        if text.count("device-independent") != EXPECTED_REMAINING[fn]:
            bad.append(f"{fn}: device-independent x"
                       f"{text.count('device-independent')} != "
                       f"{EXPECTED_REMAINING[fn]}")
        if "không phụ thuộc thiết bị" in text:
            bad.append(f"{fn}: còn 'không phụ thuộc thiết bị'")
        if "need device-free access" not in text:
            bad.append(f"{fn}: thiếu 'need device-free access'")
    for fn in TAB2_OLD:
        text = (ROOT / fn).read_text(encoding="utf-8")
        if '"term": "device-free access"' not in text:
            bad.append(f"{fn}: Tab 2 term chưa đổi")
    if bad:
        print("confirm11_c15 CHECK FAIL:", "; ".join(bad))
        return 1
    print("confirm11_c15 CHECK OK: device-free access ở câu mẫu "
          "2025 de50 + 2026 de58 mọi lớp; device-independent chỉ "
          "còn trong điều kiện phân biệt Tab 2")
    return 0


def apply():
    for fn in FILES:
        path = ROOT / fn
        text = path.read_text(encoding="utf-8")
        # Tab 2 replacements scoped to the de58 vocab block:
        # several field values (source_url …/independent,
        # near_synonym "free access") recur in other prompts.
        anchor = text.find('"term": "device-independent access"')
        for old, new in TAB2_OLD.get(fn, []):
            assert anchor >= 0, (fn, "anchor")
            pos = text.find(old, anchor)
            assert 0 <= pos < anchor + 3000, (fn, old, pos)
            text = text[:pos] + new + text[pos + len(old):]
        for old, new in GENERIC:
            text = text.replace(old, new)
        path.write_text(text, encoding="utf-8")
        print(fn, "patched")
    return check()


if __name__ == "__main__":
    sys.exit(check() if "--check" in sys.argv else apply())
