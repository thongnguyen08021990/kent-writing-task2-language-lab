#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN3 integrator sync (source <-> overlay).

Base 2f9aaeee9e68bdf9884b738438de68d86ffb16bf, branch
fix/language-lab-academic-v2. Owner confirmation verbatim:
"Xác nhận, cứ xử lý repo Language Lab tiếp đi" — authorised.
Blocking only; no commit/push/merge/deploy. Idempotent,
exact-keyed. Pipeline order: reopen3_source.py ->
reopen3_ovb.py -> reopen3_sync.py.

Sync job: mirror every reopen3_source C28 cue / C29 idea edit
into overlay academic-v2.json slots carrying the same record
(same EN anchor + old cue/idea). Alt-only records have no
overlay slot; shared b1s1/b1s2-type records do. Overlay copy
counts are pinned exact per edit below (0 = alt-only, declared).
Tab3/Tab4 carry no cue/idea copy (formula/example_en/VI chain),
so no Tab3/Tab4 sync. Fragment batches (fragments/*.json) carry
primary-route copies of some records and are mirrored the same
way, preserving each file's indent/newline format.

--check: no writes; exit 1 if any old cue/idea remains in
overlay or fragments, if any new cue/idea overlay/fragment
count drifts from its pin, or if a new cue is not verbatim in
its slot/record EN.
"""
import glob
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "reopen3_source", Path(__file__).resolve().parent / "reopen3_source.py")
_src = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_src)
CUE_EDITS = _src.CUE_EDITS
IDEA_EDITS = _src.IDEA_EDITS

# Pinned overlay / fragment copy counts per edit, keyed by old
# string (0 = alt-only, no overlay/fragment copy).
OVERLAY_CUE_PINS = {
    'verification support innovation': 0,
    'philosophy develop critical thinking': 2,
    'social pressure often': 1,
    'occupations actually require': 0,
    'informal support students': 0,
    'Reporting improvement need': 0,
    'practice in punctuality, turn-taking and completing': 0,
    'rehearse shoulder': 0,
    'working product seem outdated': 0,
    'basic need governments': 1,
    'imported product cheaper': 0,
    'the local need clearer': 0,
    'turn a genuine university': 0,
    'come to view improvement': 0,
    'treat repeated on-screen interactions': 0,
    'present every credit card': 0,
    'treats unkind': 0,
    'present a branded toy': 0,
    'interpret the recommendation': 0,
    'use major international events': 1,
    'treating an automated match': 0,
    'treating all commercial information': 0,
    'treating routine overtime': 0,
    'leave minor behavioural problems': 0,
    'keep its stories and memories': 0,
    'leave users': 0,
    'may keep a population': 0,
    'find the advert': 1,
    'leave essential tasks': 0,
    'found a particular pair of shoes': 0,
    'leaves the risk of delay': 0,
    'reduces daily pressure and makes planning meals': 0,
}
OVERLAY_IDEA_PINS = {
    'Huấn luyện, khoa học thể thao, địa điểm thi đấu chuyên dụng': 3,
    'Tiếp cận cơ sở, chuyên gia': 0,
    'Quan điểm B phía đối lập: giáo dục, truyền di sản': 1,
    'Nhu cầu năng lượng tái tạo, công trình tiết kiệm, nông nghiệp chống chịu': 3,
    'Nghiện, thiếu kỹ năng, khó khăn tài chính': 3,
    'Thân chính: y học, vệ sinh, giáo dục, bảo đảm vật chất': 1,
    'Áp lực ngoài công việc: tài chính, chăm sóc, đi lại': 0,
    'Quan điểm A phía đối lập: mẫu hành động, lời nói để sao chép': 1,
    'Nhượng bộ: công nghệ tăng văn bản tiếp xúc, tạo ra': 1,
    'Công nghệ tăng văn bản tiếp xúc, tạo ra': 1,
    'Cơ sở dữ liệu lớn: rủi ro riêng tư, giám sát, bảo mật': 1,
    'Nhượng bộ phía đồng ý: tài trợ bền vững, tuyến đêm quy hoạch': 1,
    'Áp lực ngay lên nhà, giao thông, dịch vụ thiết yếu': 1,
    'Phụ thuộc xe cá nhân: ùn tắc, ô nhiễm, đất đường/đỗ': 1,
    'Giao thông thường xuyên, đi bộ/xe đạp an toàn, phí đỗ/ùn tắc': 1,
    'Luận điểm tài chính của tài trợ': 1,
    'Chuẩn bị hệ thống + văn bằng': 0,
    'Hai động lực chính của trì hoãn': 1,
    'Trang đặt + thu nhập khả dụng': 1,
    'Tin nóng nhiều góc nhìn mọi lúc': 2,
    'Cơ hội tập trung': 1,
    'Nhượng bộ phía đồng ý: thêm người không quy hoạch': 1,
}

FRAGMENT_CUE_PINS = {
    'verification support innovation': 0,
    'philosophy develop critical thinking': 2,
    'social pressure often': 0,
    'occupations actually require': 0,
    'informal support students': 0,
    'Reporting improvement need': 0,
    'practice in punctuality, turn-taking and completing': 0,
    'rehearse shoulder': 0,
    'working product seem outdated': 0,
    'basic need governments': 0,
    'imported product cheaper': 0,
    'the local need clearer': 0,
    'turn a genuine university': 0,
    'come to view improvement': 0,
    'treat repeated on-screen interactions': 0,
    'present every credit card': 0,
    'treats unkind': 0,
    'present a branded toy': 0,
    'interpret the recommendation': 0,
    'use major international events': 0,
    'treating an automated match': 0,
    'treating all commercial information': 0,
    'treating routine overtime': 0,
    'leave minor behavioural problems': 0,
    'keep its stories and memories': 0,
    'leave users': 0,
    'may keep a population': 0,
    'find the advert': 0,
    'leave essential tasks': 0,
    'found a particular pair of shoes': 0,
    'leaves the risk of delay': 0,
    'reduces daily pressure and makes planning meals': 0,
}
FRAGMENT_IDEA_PINS = {
    'Huấn luyện, khoa học thể thao, địa điểm thi đấu chuyên dụng': 0,
    'Tiếp cận cơ sở, chuyên gia': 0,
    'Quan điểm B phía đối lập: giáo dục, truyền di sản': 0,
    'Nhu cầu năng lượng tái tạo, công trình tiết kiệm, nông nghiệp chống chịu': 3,
    'Nghiện, thiếu kỹ năng, khó khăn tài chính': 3,
    'Thân chính: y học, vệ sinh, giáo dục, bảo đảm vật chất': 2,
    'Áp lực ngoài công việc: tài chính, chăm sóc, đi lại': 0,
    'Quan điểm A phía đối lập: mẫu hành động, lời nói để sao chép': 0,
    'Nhượng bộ: công nghệ tăng văn bản tiếp xúc, tạo ra': 1,
    'Công nghệ tăng văn bản tiếp xúc, tạo ra': 1,
    'Cơ sở dữ liệu lớn: rủi ro riêng tư, giám sát, bảo mật': 1,
    'Nhượng bộ phía đồng ý: tài trợ bền vững, tuyến đêm quy hoạch': 1,
    'Áp lực ngay lên nhà, giao thông, dịch vụ thiết yếu': 1,
    'Phụ thuộc xe cá nhân: ùn tắc, ô nhiễm, đất đường/đỗ': 1,
    'Giao thông thường xuyên, đi bộ/xe đạp an toàn, phí đỗ/ùn tắc': 1,
    'Luận điểm tài chính của tài trợ': 2,
    'Chuẩn bị hệ thống + văn bằng': 0,
    'Hai động lực chính của trì hoãn': 1,
    'Trang đặt + thu nhập khả dụng': 1,
    'Tin nóng nhiều góc nhìn mọi lúc': 2,
    'Cơ hội tập trung': 0,
    'Nhượng bộ phía đồng ý: thêm người không quy hoạch': 1,
}


def load(fn):
    return json.loads((ROOT / fn).read_text(encoding="utf-8"))


def save(fn, data, indent):
    (ROOT / fn).write_text(
        json.dumps(data, ensure_ascii=False, indent=indent) + "\n",
        encoding="utf-8")


def overlay_slots(acad):
    for prompt in acad["prompts"]:
        for sid, stance in prompt["stances"].items():
            for slot in stance["slots"]:
                yield prompt, sid, slot


def fragment_files():
    return sorted(glob.glob(str(ROOT / "fragments" / "*.json")))


def fragment_records(node, out):
    if isinstance(node, dict):
        if "en" in node and ("words" in node or "idea" in node):
            out.append(node)
        for value in node.values():
            fragment_records(value, out)
    elif isinstance(node, list):
        for value in node:
            fragment_records(value, out)
    return out


def save_preserving_format(path, data):
    raw = Path(path).read_text(encoding="utf-8")
    for indent in (1, 2, 4):
        for newline in ("", "\n"):
            if raw == json.dumps(data, ensure_ascii=False,
                                  indent=indent) + newline:
                return  # unchanged under its own format; no write
    # Changed: re-detect format from the original text shape.
    for indent in (1, 2, 4):
        for newline in ("", "\n"):
            candidate = json.dumps(json.loads(raw), ensure_ascii=False,
                                   indent=indent) + newline
            if candidate == raw:
                Path(path).write_text(
                    json.dumps(data, ensure_ascii=False, indent=indent)
                    + newline, encoding="utf-8")
                return
    raise AssertionError(f"unknown JSON format: {path}")


def apply_sync():
    acad = load("academic-v2.json")
    changed = []
    for prompt, sid, slot in overlay_slots(acad):
        where = (f"academic-v2.json {prompt['year']}/{prompt['id']}/"
                 f"{sid}/{slot.get('section')}/{slot.get('route')}/"
                 f"{slot.get('slot')}")
        for _cls, old, new, anchor, _pin in CUE_EDITS:
            if anchor in slot.get("en", "") and old in slot.get("words", []):
                words = slot["words"]
                words[words.index(old)] = new
                slot["words"] = words
                changed.append(f"{where}.words {old!r} -> {new!r}")
        for old, new, anchor, _pin in IDEA_EDITS:
            if anchor in slot.get("en", "") and slot.get("idea") == old:
                slot["idea"] = new
                changed.append(f"{where}.idea {old!r} -> {new!r}")
    if changed:
        save("academic-v2.json", acad, indent=1)
    for fn in fragment_files():
        data = load(Path(fn).relative_to(ROOT))
        frag_changed = []
        for rec in fragment_records(data, []):
            for _cls, old, new, anchor, _pin in CUE_EDITS:
                if anchor in rec.get("en", "") and old in rec.get("words", []):
                    words = rec["words"]
                    words[words.index(old)] = new
                    rec["words"] = words
                    frag_changed.append(f"{Path(fn).name} words {old!r} -> {new!r}")
            for old, new, anchor, _pin in IDEA_EDITS:
                if anchor in rec.get("en", "") and rec.get("idea") == old:
                    rec["idea"] = new
                    frag_changed.append(f"{Path(fn).name} idea {old!r} -> {new!r}")
        if frag_changed:
            save_preserving_format(fn, data)
            changed.extend(frag_changed)
    return changed


def walk_strings(node):
    if isinstance(node, dict):
        for value in node.values():
            yield from walk_strings(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk_strings(value)
    elif isinstance(node, str):
        yield node


def check():
    problems = []
    acad = load("academic-v2.json")
    cue_counts = {}
    idea_counts = {}
    new_cues = {new for _c, _o, new, _a, _p in CUE_EDITS}
    for _prompt, _sid, slot in overlay_slots(acad):
        for cue in slot.get("words", []):
            cue_counts[cue] = cue_counts.get(cue, 0) + 1
            if cue in new_cues and cue not in slot.get("en", ""):
                problems.append(f"overlay new cue not verbatim: {cue!r}")
        idea_counts[slot.get("idea")] = idea_counts.get(slot.get("idea"), 0) + 1
    for _cls, old, new, _anchor, _pin in CUE_EDITS:
        if cue_counts.get(old, 0):
            problems.append(f"overlay old cue remains x{cue_counts[old]}: {old!r}")
        pin = OVERLAY_CUE_PINS.get(old)
        if pin is not None and cue_counts.get(new, 0) != pin:
            problems.append(
                f"overlay new cue count {cue_counts.get(new, 0)} != pin {pin}: {new!r}")
    for old, new, _anchor, _pin in IDEA_EDITS:
        if idea_counts.get(old, 0):
            problems.append(f"overlay old idea remains x{idea_counts[old]}: {old!r}")
        pin = OVERLAY_IDEA_PINS.get(old)
        if pin is not None and idea_counts.get(new, 0) != pin:
            problems.append(
                f"overlay new idea count {idea_counts.get(new, 0)} != pin {pin}: {new!r}")
    old_strings = {old for _c, old, _n, _a, _p in CUE_EDITS} | {
        old for old, _n, _a, _p in IDEA_EDITS}
    frag_cue_counts = {}
    frag_idea_counts = {}
    for fn in fragment_files():
        data = load(Path(fn).relative_to(ROOT))
        hits = [s for s in walk_strings(data) if s in old_strings]
        if hits:
            problems.append(f"{fn}: old strings remain {hits!r}")
        for rec in fragment_records(data, []):
            for cue in rec.get("words", []):
                frag_cue_counts[cue] = frag_cue_counts.get(cue, 0) + 1
                if cue in new_cues and cue not in rec.get("en", ""):
                    problems.append(f"fragment new cue not verbatim: {cue!r}")
            frag_idea_counts[rec.get("idea")] = \
                frag_idea_counts.get(rec.get("idea"), 0) + 1
    for _cls, old, new, _anchor, _pin in CUE_EDITS:
        pin = FRAGMENT_CUE_PINS.get(old)
        if pin is not None and frag_cue_counts.get(new, 0) != pin:
            problems.append(
                f"fragment new cue count {frag_cue_counts.get(new, 0)} "
                f"!= pin {pin}: {new!r}")
    for old, new, _anchor, _pin in IDEA_EDITS:
        pin = FRAGMENT_IDEA_PINS.get(old)
        if pin is not None and frag_idea_counts.get(new, 0) != pin:
            problems.append(
                f"fragment new idea count {frag_idea_counts.get(new, 0)} "
                f"!= pin {pin}: {new!r}")
    counts = {
        "cue_new_total": sum(cue_counts.get(new, 0)
                             for _c, _o, new, _a, _p in CUE_EDITS),
        "idea_new_total": sum(idea_counts.get(new, 0)
                              for _o, new, _a, _p in IDEA_EDITS),
        "fragment_cue_new_total": sum(
            frag_cue_counts.get(new, 0) for _c, _o, new, _a, _p in CUE_EDITS),
        "fragment_idea_new_total": sum(
            frag_idea_counts.get(new, 0) for _o, new, _a, _p in IDEA_EDITS),
    }
    return problems, counts


def main(argv):
    if argv[1:] == ["--check"]:
        problems, counts = check()
        print(f"reopen3_sync guard: counts={counts} problems={len(problems)}")
        for problem in problems:
            print("FAIL", problem)
        return 1 if problems else 0
    changed = apply_sync()
    problems, counts = check()
    assert not problems, problems
    print(f"reopen3_sync changed: {len(changed)} overlay fields")
    for line in changed:
        print(" ", line)
    print(f"reopen3_sync post counts={counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
