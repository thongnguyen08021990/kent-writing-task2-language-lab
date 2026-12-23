#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN2 slice: C03/C11 task_type + C31 pairing.

Owner confirmation verbatim: "Xác nhận, cứ xử lý repo Language Lab
tiếp đi" — authorised. Base
00b4d0c93623f91b468a73d03fd5142835bc33c2, branch
fix/language-lab-academic-v2. Blocking only, corpus-wide candidate
scan per class, hand-read all candidates, hand-edit confirmed,
guard per class (below, run on every execution). Owns ONLY
academic-v2.json task_type fields, 2025.json/2026.json
(route_guidance) and index.html FORBIDDEN_COMBOS pairing locks.
No commit/merge/deploy. Idempotent, exact-keyed (old-or-new
asserted). Scratch scans: ~/workspace/.reopen2-src/.
Confirmation samples: .confirm-b (de86-2026 task_type residual),
.confirm-e (de113-2025 largely_agree pairing).

C03/C11 task_type vs question + Tab1 note: all 270 overlay
task_type values scanned. (1) Comparative/scope/verdict trigger
words (outweigh/hơn/mainly/chỉ/mọi/best/most/rather than/so
sánh/ưu tiên/phải/không hỏi...) = 111 candidates, hand-read
against question: comparative/scope present in the question in
110 (incl. guard-worded task_types that restate the Tab1
prohibition, e.g. de64-2025 "chỉ đất nước của mình, không phải
ưu tiên", de113-2025 "importance, không phải funding
priority/amount"); confirmed 1: de86-2026 defined view B as
"tạo NHIỀU cơ hội hơn (so sánh với mặt hại)", contradicting its
Tab1 note ("More opportunities là thêm cơ hội, không phải cơ hội
nhiều hơn vấn đề") on the same learner screen (task_type renders
as taskNoteVi). (2) Remaining 159 task_types hand-read against
question: shorthand labels only, no added comparative/scope.
(3) Tab1 negation notes (không phải/biến/thêm/mở rộng/thu hẹp/
hỏi + comparative/scope word) = 50 prompts, hand-read: task_type
aligns with the prohibition in 49, contradicts only de86.
(4) Task-type classification vs question instruction
(discuss/outweigh/positive-negative/agree; "extent;" = agree
shorthand): 0 mismatches. Shorthand omissions of a comparative
that Tab1 keeps explicitly (de81/de84-2026 view labels) assert
nothing opposite: minor residual, not edited (blocking only).
Fix: de86 task_type -> "...quan điểm B = tạo thêm cơ hội kinh
doanh" (fragments/batch-M.json copy already carries this
reading; overlay was the sole remaining "so sánh với mặt hại"
copy in source/overlay/fragments; 2025/2026.json carry no
task_type field). Guard: exact de86 value, no task_type carries
"so sánh với mặt hại"/"NHIỀU cơ hội hơn", classification matches
question for all 270.

C31 pairing (alt-B1 concession + primary-B2 concession, and
symmetric alt-B2 concession + primary-B1 concession, freely
selectable arguing the same side twice): all 628 stances /
2,822 routes scanned three ways. (1) Structural: alt topic
sentence differs from primary topic sentence in BOTH bodies
(role-swap signal) = 11 stances, hand-read all: de40-2025
integrated, de84-2025 largely_agree, de107/de111/de114-2025
default are same-role paraphrases (cross pairing coherent);
de110-2025 default concession+main in both pairings;
de108-2025 largely_disagree alt-B1 concession pairs coherently
with primary-B2 main (already locked for other combos);
de112-2025 largely_* confirmed earlier, already locked;
de113-2025 largely_agree confirmed (.confirm-e) and
largely_disagree confirmed symmetric-by-role: alt-B1 prevention
concession ("Supporters of investment in healthy lifestyles
argue...") + primary-B2 prevention concession ("Promoting a
healthy lifestyle still matters...") argues prevention twice,
treatment core claim left to ordering assertions in B2 s3-s5 —
exact parallel to largely_agree (treatment twice, prevention
core unsupported). (2) Marker scan: alt-B1 concession-start
(Admittedly/Supporters/Critics...) with non-concession primary
B1 = 8 routes (de108/de112 locked-or-coherent, de110 coherent,
de113 x2 confirmed); symmetric alt-B2 = 0. (3) Broad concession
markers (although/nevertheless/still matters/deserves/...) in
alt route vs same-body primary + other-body primary = 9 routes,
adds only de42-2025 view_a_stronger (alt-B2 main belief with
although-clause; pairing coherent, rejected). Alt-B2
main-rebuttal starts (More importantly/However, I...) = 192
routes: outside the candidates above, primary B1 is itself the
concession and alt topic sentences match primary, so cross
pairings stay concession+main.
Fix (existing de112 mechanism): FORBIDDEN_COMBOS locks in
index.html for 2025/de113/largely_agree and largely_disagree
(body1 g7_9_alt x body2 primary forbidden; main+main
primary+alt stays selectable, as in de112) + route_guidance on
both stances in 2025.json (rendered from source topic stance).
Guard: candidate stance set from scans (1)+(3) must equal the
hand-read set below (a new candidate fails until hand-read),
de112/de113 locks present in index.html, de113 guidance present
in source.

Mirror notes for integrator (NOT edited here):
- Wire `python3 fix/reopen2_source.py --check` into check.js
  guard list (check.js not owned by this slice).
- Overlay academic-v2.json de113 stances carry no
  route_guidance (only de112 does, older wording, not the
  rendered copy); mirror de113 guidance there if overlay parity
  is required. No slot text changed, so no Tab3/Tab4 sync.
- Minor residuals: de81/de84-2026 task_type view labels omit
  the comparative Tab1 keeps; main+main cross pairing
  (primary B1 + alt B2) remains selectable in de112/de113 by
  design of the existing lock.
NOT complete/merge-ready; final independent sample still required.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
changed = []

DE86_OLD = ("discuss both views + opinion; quan điểm A = tác động "
            "tiêu cực tới kinh doanh, quan điểm B = tạo NHIỀU cơ "
            "hội hơn (so sánh với mặt hại)")
DE86_NEW = ("discuss both views + opinion; quan điểm A = tác động "
            "tiêu cực tới kinh doanh, quan điểm B = tạo thêm cơ "
            "hội kinh doanh")

GUIDANCE = {
    "largely_agree": (
        "Cách ghép hai thân bài: dùng hướng Chính ở cả hai thân "
        "bài, hoặc mở đầu bằng hướng Thay thế nhượng bộ ở thân "
        "bài 1 (chăm sóc người đang bệnh là nghĩa vụ đạo đức và "
        "xã hội) rồi dùng hướng Thay thế ở thân bài 2 (chương "
        "trình dinh dưỡng và vận động giảm gánh nặng bệnh tật). "
        "Tránh ghép hướng Thay thế ở thân bài 1 với hướng Chính "
        "ở thân bài 2, vì cả hai đều nói về điều trị người đang "
        "bệnh và bài sẽ thiếu lập luận vì sao khuyến khích lối "
        "sống lành mạnh quan trọng hơn."),
    "largely_disagree": (
        "Cách ghép hai thân bài: dùng hướng Chính ở cả hai thân "
        "bài, hoặc mở đầu bằng hướng Thay thế nhượng bộ ở thân "
        "bài 1 (đầu tư vào lối sống lành mạnh có thể giảm gánh "
        "nặng bệnh) rồi dùng hướng Thay thế ở thân bài 2 (phần "
        "lớn phản đối việc coi khuyến khích lối sống quan trọng "
        "hơn điều trị). Tránh ghép hướng Thay thế ở thân bài 1 "
        "với hướng Chính ở thân bài 2, vì cả hai đều nói về "
        "khuyến khích lối sống lành mạnh và bài sẽ thiếu lập "
        "luận vì sao điều trị người đang bệnh quan trọng hơn."),
}

INDEX_OLD = """// route_guidance pairing locks (corpus scan: only de108/de112 2025
// carry route_guidance; de108/de112 completely_* guidance allows
// every pairing, so only the largely_* stances below are locked)."""
INDEX_NEW = """// route_guidance pairing locks (corpus scan: only de108/de112/
// de113 2025 carry route_guidance; de108/de112 completely_*
// guidance allows every pairing, so only the largely_* stances
// below are locked)."""
LOCKS_OLD = """  '2025/de108/largely_agree': ["""
LOCKS_NEW = """  '2025/de113/largely_agree': [{
    body1: ['g7_9_alt'], body2: ['primary'],
    reason: 'cả hai đều nói về chăm sóc và điều trị người đang bệnh, bài sẽ thiếu lập luận vì sao khuyến khích lối sống lành mạnh quan trọng hơn',
  }],
  '2025/de113/largely_disagree': [{
    body1: ['g7_9_alt'], body2: ['primary'],
    reason: 'cả hai đều nói về khuyến khích lối sống lành mạnh, bài sẽ thiếu lập luận vì sao điều trị người đang bệnh quan trọng hơn',
  }],
  '2025/de108/largely_agree': ["""


def load(fn):
    return json.loads((ROOT / fn).read_text(encoding="utf-8"))


def save(fn, data, indent):
    (ROOT / fn).write_text(
        json.dumps(data, ensure_ascii=False, indent=indent) + "\n",
        encoding="utf-8")


def fix_task_type():
    acad = load("academic-v2.json")
    prompt = next(p for p in acad["prompts"]
                  if p["year"] == 2026 and p["id"] == "de86")
    cur = prompt["task_type"]
    if cur != DE86_NEW:
        assert cur == DE86_OLD, f"de86 task_type unexpected {cur!r}"
        prompt["task_type"] = DE86_NEW
        changed.append("academic-v2.json 2026/de86 task_type")
        save("academic-v2.json", acad, indent=1)


def fix_guidance():
    data = load("2025.json")
    dirty = False
    for sid, text in GUIDANCE.items():
        stance = data["de113"]["stances"][sid]
        cur = stance.get("route_guidance")
        if cur != text:
            assert cur is None, f"de113/{sid} guidance {cur!r}"
            # Keep key order like de112: before route_labels.
            rebuilt = {}
            for key, value in stance.items():
                if key == "route_labels":
                    rebuilt["route_guidance"] = text
                rebuilt[key] = value
            data["de113"]["stances"][sid] = rebuilt
            changed.append(f"2025.json de113/{sid} route_guidance")
            dirty = True
    if dirty:
        save("2025.json", data, indent=2)


def fix_index():
    path = ROOT / "index.html"
    text = path.read_text(encoding="utf-8")
    for old, new, where in (
            (INDEX_OLD, INDEX_NEW, "index.html lock comment"),
            (LOCKS_OLD, LOCKS_NEW, "index.html de113 locks")):
        if new in text:
            continue
        assert old in text, f"{where}: anchor missing"
        text = text.replace(old, new, 1)
        changed.append(where)
    if changed and any(c.startswith("index.html") for c in changed):
        path.write_text(text, encoding="utf-8")


# ------------------------------------------------------------- guards
def guard_task_type():
    acad = load("academic-v2.json")
    assert len(acad["prompts"]) == 270
    for p in acad["prompts"]:
        tt = p["task_type"]
        assert "so sánh với mặt hại" not in tt, (p["year"], p["id"])
        assert "NHIỀU cơ hội hơn" not in tt, (p["year"], p["id"])
        q = p["question"].lower()
        low = tt.lower()
        if "discuss both" in q:
            assert "discuss" in low, (p["year"], p["id"], tt)
        elif "outweigh" in q:
            assert "outweigh" in low or "lớn hơn bất lợi" in low, \
                (p["year"], p["id"], tt)
        elif "positive or negative" in q:
            assert "positive" in low, (p["year"], p["id"], tt)
        elif "agree or disagree" in q:
            assert "agree" in low or low.startswith("extent"), \
                (p["year"], p["id"], tt)
    de86 = next(p for p in acad["prompts"]
                if p["year"] == 2026 and p["id"] == "de86")
    assert de86["task_type"] == DE86_NEW, de86["task_type"]
    return 270


CONC = re.compile(
    r"\b(admittedly|supporters of|critics|opponents|argue that|"
    r"although|nevertheless|still (matters|deserves|remains|"
    r"important|necessary|valuable|plays)|deserves|remains "
    r"(important|necessary|valuable|essential)|cannot be "
    r"neglected|should not, however|does have some|certainly "
    r"(plays|offers|contributes|remains)|undoubtedly)\b", re.I)
MAIN = re.compile(r"^(More importantly|However, I|Nevertheless, I)",
                  re.I)
# Hand-read candidate stances (scans 1+3): confirmed-locked
# de112/de113, coherent/rejected the rest. A new candidate must
# be hand-read and added here deliberately, never silently.
KNOWN_CANDIDATES = {
    ("2025", "de40", "integrated"),
    ("2025", "de42", "view_a_stronger"),
    ("2025", "de84", "largely_agree"),
    ("2025", "de107", "default"),
    ("2025", "de108", "largely_disagree"),
    ("2025", "de110", "default"),
    ("2025", "de111", "default"),
    ("2025", "de112", "largely_agree"),
    ("2025", "de112", "largely_disagree"),
    ("2025", "de113", "largely_agree"),
    ("2025", "de113", "largely_disagree"),
    ("2025", "de114", "default"),
}


def guard_pairing():
    candidates = set()
    stances = 0
    for yr in ("2025", "2026"):
        data = load(f"{yr}.json")
        for de, prompt in data.items():
            for sid, stance in prompt["stances"].items():
                stances += 1

                def first(body, route, stance=stance):
                    recs = stance[body].get(route)
                    return list(recs.values())[0]["en"] if recs else ""

                if ("primary" not in stance["body1"]
                        or "primary" not in stance["body2"]):
                    continue
                alt_diff = [
                    any(r != "primary"
                        and first(body, r) != first(body, "primary")
                        for r in stance[body])
                    for body in ("body1", "body2")]
                if all(alt_diff):
                    candidates.add((yr, de, sid))
                for body, other in (("body1", "body2"),
                                    ("body2", "body1")):
                    for route in stance[body]:
                        if route == "primary":
                            continue
                        if (CONC.search(first(body, route))
                                and not CONC.search(
                                    first(body, "primary"))
                                and (CONC.search(
                                        first(other, "primary"))
                                     or any(
                                        r != "primary" and MAIN.search(
                                            first(other, r))
                                        for r in stance[other]))):
                            candidates.add((yr, de, sid))
    assert candidates == KNOWN_CANDIDATES, (
        f"new/unread C31 candidates: "
        f"{sorted(candidates - KNOWN_CANDIDATES)}; "
        f"vanished: {sorted(KNOWN_CANDIDATES - candidates)}")
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    for key in ("2025/de112/largely_agree",
                "2025/de112/largely_disagree",
                "2025/de113/largely_agree",
                "2025/de113/largely_disagree"):
        assert f"'{key}'" in index, f"lock missing {key}"
    assert index.count("body1: ['g7_9_alt'], body2: ['primary']") == 2
    data25 = load("2025.json")
    for sid, text in GUIDANCE.items():
        assert data25["de113"]["stances"][sid].get(
            "route_guidance") == text, f"guidance missing de113/{sid}"
    return stances


def main():
    check_only = "--check" in sys.argv[1:]
    if not check_only:
        fix_task_type()
        fix_guidance()
        fix_index()
    n_tt = guard_task_type()
    n_st = guard_pairing()
    print(f"reopen2_source: changed={changed or 'none'} "
          f"guards ok (task_type {n_tt}, stances {n_st}, "
          f"C31 candidates {len(KNOWN_CANDIDATES)} hand-read, "
          f"de113 locks+guidance present)")


if __name__ == "__main__":
    main()
