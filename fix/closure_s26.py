#!/usr/bin/env python3
"""Language Lab PR#1 CLASS-CLOSURE slice S26 (2026 source + guided).

Owner confirmation verbatim: "Xác nhận, cứ xử lý repo Language Lab
tiếp đi" — authorised. Base a1362dca29167793c15c8d48063b5cc65bf4db2d,
branch fix/language-lab-academic-v2. Method (Owner): freeze classes
(C01-C11, C28-C31, C34 guided per ~/workspace/.classinv/classes.md;
this slice owns the 2026+guided instances: C01-C10, C28-C31, C34),
whole-corpus candidate scans, hand-read all candidates, hand-edit
confirmed defects only, guard per class below, final independent
sample later (NOT claimed here). Owns ONLY 2026.json +
handwriting.json. No 2025/overlay/JS, no commit/merge/deploy.
Idempotent, exact-keyed. Scratch: ~/workspace/.closure-s26/.

Hand-read universes: all 339 stances (question + intro1/intro2 +
primary body topic sentences + conclusion, sibling-compared);
all 702 alt-route labels + branch sentences; all 28 guided records.
Candidate pools (pre-fix, from scratch scans): C01 257 sibling pairs
(103 integrated~stronger / largely~completely same-direction);
C02 1 marker hit; C03 171 keyword-absence; C04 26 quantifier-missing;
C05 1 verdict-marker-absent; C06 52 degree-marker (intro2/concl) +
6 whole-corpus degree mismatches; C07 33 attribution-absent/high
overlap intro1; C08 5 conclusion-contains-intro2-sentence;
C09 257 title-marker-absent (235 Minh hoa branch-by-design, 10 Can
trong luong, 6 So sanh, 4 Gioi han, 2 other); C10 0 truncation;
C28 90 verb/ditransitive/modifier-final + 75 adj-comp/noun-of/ends
(2,518 det-before rejected as normal NP-head cues); C29 6 structure
subsequence (all apostrophe/em-dash tokenisation artefacts);
C30 1 low-containment label; C31 870 alt-EN-verbatim-from-sibling
(shared concession/topic slots by design; alt s1 == primary s1 in
702/702 routes); C34 28 guided records / 50 cues.

Confirmed defects hand-edited below (all other candidates hand-read
and rejected as paraphrase equivalents, mirrored opposite stances,
shared-slot design, optional-PP cues, or defensible titles):
- C07 de65/de120/de128 intro1 (2 stance copies each): agree/disagree
  proposition asserted unattributed -> attribution added EN/VI/idea/
  structure (de65/de120 "Some argue that..."; de128 "It is predicted
  that... will fall").
- C06 de26 largely_disagree intro2 VI: "largely disagree" weakened
  to "nghieng ve phan doi" -> "phan lon khong dong y" (vi+idea).
- C08 de27 completely_agree conclusion: second sentence verbatim
  intro2 -> hand-rewritten verdict sentence. de17 completely_agree
  conclusion: same proposition stated twice -> merged into one
  completely-agree sentence; de70/de87/de90 largely_disagree
  conclusions opened with the intro2 stance sentence verbatim
  (>90 chars) -> hand-reworded verdict sentence keeping the degree.
  (Short stance restatement de127 kept.)
- C28 cue fragments completed (13 records): de37 "Within the limits"
  x3, de53 "successive grants", de69 "extend well" x2, de131
  "timely care" (body2 copy only; intro2 copy is a complete NP),
  de109 "an incomplete account" x2, de147 "give readers a fuller
  account", de94 "absent from a public account" x3.
- C30 de27 largely_agree body2 alternative label truncated gist
  (missing "that employees/residents cannot maintain separately")
  -> completed to match branch/sibling label.
Mirror notes for overlay integrator (NOT edited here): de65/de120/
de128 intro1, de26 intro2 VI, de17/de27/de70/de87/de90 conclusions, de27 route
label and the 13 cue completions must mirror into academic-v2.json
Tab1/Tab3/Tab4/route menu on sync; guided handwriting unchanged
(stance-consistent: positive mainly-positive, negative
mainly-negative, causes shared, detail title Cu the hoa correct).
"""
import itertools
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "2026.json").read_text())
H = json.loads((ROOT / "handwriting.json").read_text())
changes, missing, touched = [], [], []


def _set(path, rec, field, new):
    if rec.get(field) != new:
        rec[field] = new
        changes.append(f"{path} [{field}]")


def _rec(de, st, sec, rt, slot):
    s = D[de]["stances"][st]
    if rt is None:
        return f"{de}/{st}/{sec}/{slot}", s[sec][slot]
    return f"{de}/{st}/{sec}/{rt}/{slot}", s[sec][rt][slot]


def all_recs():
    for pid, p in D.items():
        for st, s in p["stances"].items():
            for slot, r in s["intro"].items():
                yield pid, st, "intro", None, slot, r
            for sec in ("body1", "body2"):
                for rt, rv in s[sec].items():
                    for slot, r in rv.items():
                        yield pid, st, sec, rt, slot, r
            for slot, r in s["conclusion"].items():
                yield pid, st, "conclusion", None, slot, r


def R(de, st, sec, rt, slot, **fields):
    path, rec = _rec(de, st, sec, rt, slot)
    for f, v in fields.items():
        _set(path, rec, f, v)
    touched.append((path, rec))


def CUE(de, st, sec, rt, slot, old, new):
    path, rec = _rec(de, st, sec, rt, slot)
    if old in rec["words"]:
        w = list(rec["words"]); w[w.index(old)] = new
        _set(path, rec, "words", w)
    elif new not in rec["words"]:
        missing.append(f"{path} cue {old!r} not found")
    touched.append((path, rec))


# --- C07 intro1 attribution (de65, de120, de128; both stances) ---
for st in ("largely_agree", "largely_disagree"):
    R("de65", st, "intro", None, "intro1",
      en="Some argue that the international community must act at "
         "once to make sure every nation cuts its consumption of "
         "fossil fuels such as gas and oil.",
      vi="Một số người cho rằng cộng đồng quốc tế phải hành động "
         "ngay để bảo đảm mọi quốc gia cắt giảm tiêu thụ nhiên "
         "liệu hóa thạch như khí đốt và dầu.",
      idea="Diễn đạt lại đề: Một số người cho rằng cộng đồng quốc "
           "tế phải hành động ngay để bảo đảm mọi quốc gia cắt "
           "giảm tiêu thụ nhiên liệu hóa thạch như khí đốt và dầu "
           "(ý chính)",
      structure="Some argue that the international [nội dung] must "
                "act at once to make sure every [nội dung] cuts its "
                "[nội dung] of [nội dung] fuels such as gas and "
                "[nội dung].")
    R("de120", st, "intro", None, "intro1",
      en="Some argue that because university education benefits "
         "the individual graduate rather than society as a whole, "
         "students should pay the full cost of their degree "
         "themselves.",
      vi="Một số người cho rằng vì giáo dục đại học mang lại lợi "
         "ích cho cá nhân người tốt nghiệp chứ không phải cho xã "
         "hội nói chung, sinh viên nên tự trả toàn bộ chi phí tấm "
         "bằng của mình.",
      idea="Diễn đạt lại đề: Một số người cho rằng vì giáo dục đại "
           "học mang lại lợi ích cho cá nhân người tốt nghiệp chứ "
           "không phải cho xã hội nói chung, sinh viên nên tự trả "
           "toàn bộ chi phí tấm bằng của mình.",
      structure="Some argue that because university education "
                "benefits the individual [nội dung] rather than "
                "society as a whole, students should pay the full "
                "[nội dung] of their degree themselves.")
    R("de128", st, "intro", None, "intro1",
      en="It is predicted that as technology makes it easier to "
         "prevent and solve crimes, crime rates will fall.",
      vi="Người ta dự báo rằng khi công nghệ giúp việc phòng ngừa "
         "và phá án trở nên dễ dàng hơn, tỷ lệ tội phạm sẽ giảm.",
      idea="Diễn đạt lại đề: Người ta dự báo rằng khi công nghệ "
           "giúp việc phòng ngừa và phá án trở nên dễ dàng hơn, "
           "tỷ lệ tội phạm sẽ giảm",
      structure="It is predicted that as [nội dung] makes it easier "
                "to prevent and solve crimes, crime rates will fall.")

# --- C06 VI degree (de26 largely_disagree intro2) ---
R("de26", "largely_disagree", "intro", None, "intro2",
  vi="Dù thu hẹp chênh lệch thu nhập quá lớn có thể giảm khó "
     "khăn, tôi phần lớn không đồng ý rằng đây là cách tốt nhất "
     "để xã hội hạnh phúc hơn. Dịch vụ công đáng tin cậy, sự an "
     "toàn và các mối quan hệ xã hội đáp ứng những nhu cầu mà việc "
     "chỉ so sánh thu nhập không giải quyết được.",
  idea="Lập trường của bài: Dù thu hẹp chênh lệch thu nhập quá "
       "lớn có thể giảm khó khăn, tôi phần lớn không đồng ý rằng "
       "đây là cách tốt nhất để xã hội hạnh phúc hơn. Dịch vụ "
       "công đáng tin cậy, sự an toàn và các mối quan hệ xã hội "
       "đáp ứng những nhu cầu mà việc chỉ so sánh thu nhập không "
       "giải quyết được")

# --- C08 duplicated conclusion content (de27, de17 completely_agree) ---
R("de27", "completely_agree", "conclusion", None, "conclusion",
  en="Large companies should provide local sports and social "
     "facilities because such investment can strengthen community "
     "relationships and staff retention. I completely agree with "
     "this provision for local communities, since the same "
     "facilities can also help attract and retain employees.",
  vi="Các công ty lớn nên cung cấp cơ sở thể thao và sinh hoạt "
     "xã hội tại địa phương vì khoản đầu tư như vậy có thể củng "
     "cố quan hệ cộng đồng và việc giữ chân nhân viên. Tôi hoàn "
     "toàn đồng ý với việc cung cấp này cho cộng đồng địa "
     "phương, vì những cơ sở đó cũng có thể giúp thu hút và giữ "
     "chân nhân viên.",
  idea="Khép lập luận: Các công ty lớn nên cung cấp cơ sở thể "
       "thao và sinh hoạt xã hội tại địa phương vì khoản đầu tư "
       "như vậy có thể củng cố quan hệ cộng đồng và việc giữ "
       "chân nhân viên. Tôi hoàn toàn đồng ý với việc cung cấp "
       "này cho cộng đồng địa phương, vì những cơ sở đó cũng có "
       "thể giúp thu hút và giữ chân nhân viên (ý chính)",
  structure="[tính từ bổ nghĩa] companies should provide local "
            "sports and social facilities because such investment "
            "can strengthen [nội dung] relationships and [nội "
            "dung]. I completely agree with this provision for "
            "local communities, since the same facilities can "
            "also help attract and retain employees.")
R("de17", "completely_agree", "conclusion", None, "conclusion",
  en="I completely agree that international relationships matter "
     "more than ever because tightly connected trade, public "
     "health and environmental systems expose countries to "
     "simultaneous problems that isolated action cannot "
     "adequately address.",
  vi="Tôi hoàn toàn đồng ý rằng quan hệ quốc tế quan trọng hơn "
     "bao giờ hết vì các hệ thống thương mại, y tế công cộng và "
     "môi trường gắn kết chặt chẽ khiến các nước đối mặt đồng "
     "thời với những vấn đề mà hành động riêng lẻ không thể xử "
     "lý đầy đủ.",
  idea="Khép lập luận: Tôi hoàn toàn đồng ý rằng quan hệ quốc "
       "tế quan trọng hơn bao giờ hết vì các hệ thống thương "
       "mại, y tế công cộng và môi trường gắn kết chặt chẽ khiến "
       "các nước đối mặt đồng thời với những vấn đề mà hành động "
       "riêng lẻ không thể xử lý đầy đủ",
  structure="I completely agree that international relationships "
            "matter more than ever because tightly connected [nội "
            "dung], public [nội dung] and environmental systems "
            "expose countries to simultaneous problems that "
            "isolated [nội dung] cannot adequately address.")

for _de, _en, _vi, _idea, _st in (
    ("de70",
     "I largely disagree with a universal automatic entitlement "
     "to time off when a child is born. Flexible arrangements "
     "agreed with employers can help many fathers be at home "
     "without imposing a universal entitlement on firms with "
     "very different capacity.",
     "Tôi phần lớn không đồng ý với quyền nghỉ tự động phổ quát "
     "khi con sinh. Thỏa thuận linh hoạt với chủ lao động có thể "
     "giúp nhiều người cha ở nhà mà không áp quyền phổ quát lên "
     "doanh nghiệp năng lực rất khác nhau.",
     "Khép lập luận: Tôi phần lớn không đồng ý với quyền nghỉ tự "
     "động phổ quát khi con sinh. Thỏa thuận linh hoạt với chủ "
     "lao động có thể giúp nhiều người cha ở nhà mà không áp "
     "quyền phổ quát lên doanh nghiệp năng lực rất khác nhau",
     "I largely disagree with a universal automatic entitlement "
     "to time off when a [nội dung] is born. Flexible arrangements "
     "agreed with employers can help many fathers be at [nội "
     "dung] without imposing a universal entitlement on firms "
     "with very different [nội dung]."),
    ("de87",
     "I largely disagree with limiting detailed reporting of "
     "crimes in newspapers and on TV. Standards-based disclosure "
     "with safeguards can protect victims and restrain unverified "
     "allegations while still publishing the detail that holds "
     "institutions to account and alerts people to a risk.",
     "Tôi phần lớn không đồng ý với việc giới hạn đưa tin chi "
     "tiết về tội phạm trên báo và truyền hình. Việc công bố "
     "theo chuẩn mực kèm biện pháp bảo đảm có thể bảo vệ nạn "
     "nhân và kiềm chế cáo buộc chưa kiểm chứng mà vẫn đăng chi "
     "tiết buộc các tổ chức chịu trách nhiệm và cảnh báo nguy "
     "cơ cho mọi người.",
     "Khép lập luận: công bố theo chuẩn mực kèm biện pháp bảo "
     "đảm bảo vệ nạn nhân mà vẫn đăng chi tiết phục vụ giám sát "
     "và cảnh báo nguy cơ",
     "I largely disagree with limiting detailed reporting of "
     "[nội dung] in newspapers and on TV. Standards-based "
     "disclosure with safeguards can protect victims and "
     "restrain unverified [nội dung] while still publishing the "
     "detail that holds institutions to account and alerts "
     "people to a risk."),
    ("de90",
     "I largely disagree that teaching good behaviour, as well "
     "as providing formal education, is mainly schools' "
     "responsibility. Families provide the repeated examples "
     "that shape how children behave generally, while schools "
     "teach the listening and cooperation routines needed in a "
     "shared classroom without replacing parents' main "
     "responsibility.",
     "Tôi phần lớn không đồng ý rằng dạy trẻ cư xử tốt, bên cạnh "
     "giáo dục chính quy, chủ yếu là trách nhiệm của nhà trường. "
     "Gia đình mang lại những tấm gương lặp đi lặp lại định "
     "hình cách trẻ cư xử nói chung, trong khi trường học dạy "
     "nếp nghe và hợp tác cần thiết trong lớp học chung mà "
     "không thay thế trách nhiệm chính của cha mẹ.",
     "Khép lập luận: Tôi phần lớn không đồng ý rằng dạy trẻ cư "
     "xử tốt, bên cạnh giáo dục chính quy, chủ yếu là trách "
     "nhiệm của nhà trường. Gia đình mang lại những tấm gương "
     "lặp đi lặp lại định hình cách trẻ cư xử nói chung, trong "
     "khi trường học dạy nếp nghe và hợp tác cần thiết trong "
     "lớp học chung mà không thay thế trách nhiệm chính của "
     "cha mẹ.",
     "I largely disagree that teaching good behaviour, as well "
     "as providing formal [nội dung], is mainly schools' "
     "responsibility. Families provide the repeated examples "
     "that shape how [nội dung] behave generally, while schools "
     "teach the listening and [danh từ bổ nghĩa] routines needed in a "
     "shared [nội dung] without replacing [nội dung] main [nội "
     "dung].")):
    R(_de, "largely_disagree", "conclusion", None, "conclusion",
      en=_en, vi=_vi, idea=_idea, structure=_st)

# --- C28 cue fragment completions (exact-keyed, 13 records) ---
for st, sec in (("view_b_stronger", "body2"), ("view_a_stronger", "body1"),
                ("integrated", "body2")):
    slot = "b2s2" if sec == "body2" else "b1s2"
    CUE("de37", st, sec, "primary", slot, "Within the limits",
        "Within the limits of their resources and circumstances")
CUE("de53", "largely_agree", "body2", "primary", "b2_six_p_detail",
    "successive grants",
    "successive grants for essentially the same procedure")
for st, sec in (("largely_agree", "body2"), ("largely_disagree", "body1")):
    slot = "b2_six_p_result" if sec == "body2" else "b1_six_p_result"
    CUE("de69", st, sec, "primary", slot, "extend well",
        "extend well beyond the work of the person who makes the decision")
CUE("de131", "largely_disagree", "body2", "primary", "b2s1",
    "timely care", "timely care for people already ill")
for st, sec in (("advantages_outweigh", "body1"),
                ("disadvantages_outweigh", "body2")):
    slot = "b1_six_a_detail" if sec == "body1" else "b2_six_a_detail"
    CUE("de109", st, sec, "editorial_2026_alternative", slot,
        "an incomplete account",
        "an incomplete account of when the product works")
CUE("de147", "default", "body2", "alternative", "b2_six_a_result",
    "give readers a fuller account",
    "give readers a fuller account of the event and its consequences")
for st, sec in (("view_a_stronger", "body1"), ("view_b_stronger", "body2"),
                ("integrated", "body2")):
    slot = "b1_six_a_detail" if sec == "body1" else "b2_six_a_detail"
    CUE("de94", st, sec, "alternative", slot,
        "absent from a public account",
        "absent from a public account of the period")

# --- C30 truncated alt label gist (de27 largely_agree body2) ---
lab = D["de27"]["stances"]["largely_agree"]["route_labels"]["body2"]
new_lab = ("Thay thế — công ty lớn cung cấp cơ sở thể thao và sinh "
           "hoạt xã hội mà nhân viên và cư dân không thể tự duy "
           "trì riêng lẻ")
if lab.get("alternative") != new_lab:
    lab["alternative"] = new_lab
    changes.append("de27/largely_agree/body2/alternative [route_label]")

# ================= guards (post-scan, per class) =================
STOP = set("the a an and or of to in for on with is are be should "
           "can could would this that it as by from at not no more "
           "most than then their they people".split())


def toks(t):
    return [w for w in re.findall(r"[a-z']+", t.lower())
            if w not in STOP and len(w) > 2]


def jac(a, b):
    A, B = set(toks(a)), set(toks(b))
    return len(A & B) / max(1, len(A | B))


fails = []
# C01: integrated~stronger / largely~completely pairs stay distinct.
n01 = 0
for pid, p in D.items():
    for (s1, a), (s2, b) in itertools.combinations(p["stances"].items(), 2):
        if not ("integrated" in (s1, s2) or
                (s1.split("_")[-1] == s2.split("_")[-1] and
                 {s1.split("_")[0], s2.split("_")[0]} ==
                 {"largely", "completely"})):
            continue
        n01 += 1
        j = jac(a["intro"]["intro2"]["en"] + " " +
                a["conclusion"]["conclusion"]["en"],
                b["intro"]["intro2"]["en"] + " " +
                b["conclusion"]["conclusion"]["en"])
        if j >= 0.40:
            fails.append(f"C01 {pid} {s1}~{s2} jac={j:.2f}")
# C02: completely stances carry no conditional narrowing.
for pid, p in D.items():
    for st, s in p["stances"].items():
        if st.startswith("completely"):
            t = s["intro"]["intro2"]["en"] + " " + \
                s["conclusion"]["conclusion"]["en"]
            if re.search(r"\b(only if|only when|provided that|"
                         r"as long as|depends on|unless)\b", t, re.I):
                fails.append(f"C02 {pid} {st}")
# C05: stronger/outweigh stances deliver a verdict marker.
for pid, p in D.items():
    for st, s in p["stances"].items():
        t = (s["intro"]["intro2"]["en"] + " " +
             s["conclusion"]["conclusion"]["en"]).lower()
        if "stronger" in st and not re.search(
                r"more|greater|priority|favour|favor|prefer|weight|"
                r"main|better|stronger|lead|normal|default|only|"
                r"should|believe|consider|regard|allow|oppose", t):
            fails.append(f"C05 {pid} {st}")
        if "outweigh" in st and "outweigh" not in t and \
                "greater" not in t:
            fails.append(f"C05 {pid} {st}")
# C06: VI degree matches EN degree (whole corpus).
for pid, st, sec, rt, slot, r in all_recs():
    for pat, need in ((r"\blargely (agree|disagree)\b", "phần lớn"),
                      (r"\bcompletely (agree|disagree)\b", "hoàn toàn"),
                      (r"\bmainly (positive|negative)\b", "chủ yếu")):
        if re.search(pat, r["en"], re.I) and need not in r["vi"]:
            fails.append(f"C06 {pid}/{st}/{sec}/{rt}/{slot}")
    if "hầu hết" in r["vi"] and not re.search(
            r"\b(most|almost all|nearly all)\b", r["en"], re.I):
        fails.append(f"C06-hauhet {pid}/{st}/{sec}/{rt}/{slot}")
# C07: fixed intro1 carry attribution; pool does not grow.
for pid in ("de65", "de120"):
    for st, s in D[pid]["stances"].items():
        if not s["intro"]["intro1"]["en"].startswith("Some argue"):
            fails.append(f"C07 {pid} {st}")
for st, s in D["de128"]["stances"].items():
    if not s["intro"]["intro1"]["en"].startswith("It is predicted"):
        fails.append(f"C07 de128 {st}")
# C08/C10: no long intro2 sentence verbatim in conclusion; final punct.
for pid, p in D.items():
    for st, s in p["stances"].items():
        i, c = s["intro"]["intro2"]["en"], s["conclusion"]["conclusion"]["en"]
        for sent in re.split(r"(?<=[.!?])\s+", i):
            if len(sent) > 90 and sent.strip() in c:
                fails.append(f"C08 {pid} {st}")
        if not re.search(r"[.!?][\"']?$", c.strip()) or \
                not re.search(r"[.!?][\"']?$", i.strip()):
            fails.append(f"C10 {pid} {st}")
# C09: title-marker candidate pool does not grow past frozen count.
TITLE_MARK = {
    "So sánh": r"\b(more|less|than|better|worse|greater|rather|"
               r"instead|compared|whereas|while|contrast)\b",
    "Cân trọng lượng": r"\b(outweigh|greater|more|balance|priority|"
                       r"weight|overall|mainly|largely|stronger|"
                       r"clearer|depends)\b",
    "Giới hạn/điều kiện": r"\b(if|when|only|unless|provided|depends|"
                          r"where|although|however|but|must|threshold)\b"}
n09 = sum(1 for *_, r in all_recs()
          if r["title"] in TITLE_MARK and
          not re.search(TITLE_MARK[r["title"]], r["en"], re.I))
if n09 > 12:
    fails.append(f"C09 pool grew: {n09}")
# C28: every cue verbatim in EN; fixed fragments gone.
for pid, st, sec, rt, slot, r in all_recs():
    for cue in r["words"]:
        if cue.lower() not in r["en"].lower():
            fails.append(f"C28 cue-not-in-en {pid}/{st}/{sec}/{rt}/{slot} {cue!r}")
for frag in ("Within the limits", "successive grants", "extend well",
             "an incomplete account", "absent from a public account"):
    if any(frag in r["words"] for *_, r in all_recs()):
        fails.append(f"C28 fragment remains {frag!r}")
# C29: structure words subsequence of EN (tokenisation artefacts <=7);
# no meta text in idea.
def _norm(w):
    return w.lower().replace("’", "'").strip(".,;:!?()\"")
bad29 = 0
for *_, r in all_recs():
    swords = [_norm(w) for w in
              re.sub(r"\[[^\]]+\]", " ", r["structure"]).split()
              if _norm(w)]
    ewords = [_norm(w) for w in r["en"].split()]
    it = iter(ewords)
    if not all(any(w == x for x in it) for w in swords):
        bad29 += 1
    if re.search(r"\b(TODO|debug|note:)\b", r["idea"], re.I):
        fails.append("C29 meta idea")
if bad29 > 7:
    fails.append(f"C29 structure pool grew: {bad29}")
# C30: labels non-truncated, sibling labels distinct.
for pid, p in D.items():
    for st, s in p["stances"].items():
        for sec, rr in s["route_labels"].items():
            if len(set(rr.values())) != len(rr):
                fails.append(f"C30 dup label {pid} {st} {sec}")
            for rt, l in rr.items():
                if len(l) < 25 or l.rstrip()[-1:] in ",;:—-(":
                    fails.append(f"C30 label {pid} {st} {sec} {rt}")
# C31: every alt route keeps primary s1 (shared topic sentence).
n31 = 0
for pid, p in D.items():
    for st, s in p["stances"].items():
        for sec in ("body1", "body2"):
            pk = [k for k in s[sec]["primary"] if k.endswith("s1")][0]
            for rt, rv in s[sec].items():
                if rt == "primary":
                    continue
                n31 += 1
                ak = [k for k in rv if k.endswith("s1")]
                if not ak or rv[ak[0]]["en"] != s[sec]["primary"][pk]["en"]:
                    fails.append(f"C31 alt s1 drift {pid} {st} {sec} {rt}")
# C34 guided: stance consistency + cues in EN + titles sane.
if "mainly positive" not in H["positive"]["intro2"]["en"] or \
        "mainly a positive" not in H["positive"]["conclusion"]["en"]:
    fails.append("C34 guided positive stance")
if "mainly a negative" not in H["negative"]["intro2"]["en"] or \
        "mainly negative" not in H["negative"]["conclusion"]["en"]:
    fails.append("C34 guided negative stance")
for stance, recs in H.items():
    for slot, r in recs.items():
        for cue in r["words"]:
            if cue.lower() not in r["en"].lower():
                fails.append(f"C34 cue {stance}/{slot} {cue!r}")
# Touched records: every cue verbatim in EN.
for path, r in touched:
    for cue in r["words"]:
        if cue.lower() not in r["en"].lower():
            fails.append(f"touched cue {path} {cue!r}")

if missing or fails:
    print("MISSING:", missing)
    print("GUARD FAILS:", fails[:40], f"({len(fails)})")
    sys.exit(1)

if "--check" in sys.argv:
    # Guard mode (wired into check.js): no write; pending hand
    # edits or guard fails mean the class closure regressed.
    print(f"closure_s26 --check: {len(changes)} pending changes")
    for c in changes:
        print(" ", c)
    sys.exit(1 if changes else 0)
for fn, data in (("2026.json", D), ("handwriting.json", H)):
    (ROOT / fn).write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n")
nrec = sum(1 for _ in all_recs())
ncue = sum(len(r["words"]) for *_, r in all_recs())
print(f"S26 closure: prompts={len(D)} stances="
      f"{sum(len(p['stances']) for p in D.values())} records={nrec} "
      f"cues={ncue} alt_routes={n31} C01_pairs_checked={n01} "
      f"C09_pool={n09} C29_pool={bad29}")
print(f"field changes this run: {len(changes)}")
for c in changes:
    print(" ", c)
print("guards: C01 C02 C05 C06 C07 C08 C09 C10 C28 C29 C30 C31 C34 OK")
