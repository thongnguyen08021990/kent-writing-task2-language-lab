#!/usr/bin/env python3
"""Round-38 HAND-EDIT fixes, source-2026 + handwriting only.

Owner order: rules scan for candidates only; final content is
hand-written per record.  No generation logic: every replacement
below is an exact hand-written value for a named record or an
exact hand-read sentence/cue, applied to every identical copy.
Owns ONLY 2026.json + handwriting.json (+ this script).  No
overlay/2025/JS/docs, no commit/push.  Idempotent.  Every cue of
every touched record asserted verbatim (word-boundary) in its EN.

Scope (reader reports .r32b2 manifest/batches + .r32e/report.md,
base 80354c4):
(1) B blocking, source stance scope: de146 integrated ranked
Earth first / search second (= view_b_stronger) -> rewritten as
two substantial separately-judged shares (intro2, conclusion,
body1/body2 topic sentences both routes, alt body2 result);
de131 largely_agree narrowed to "additional money / protect
baseline" -> asserts prevention more important than treatment /
larger share (intro2, conclusion); de8 view_b_stronger ranked
security only for dependants/few alternatives (= integrated
subgroup) -> general ranking (intro2, conclusion); de46
completely_disagree narrowed to "dissatisfaction alone /
tolerable job" -> rejects the full proposition (intro2,
conclusion); de7 largely_agree beat only "income alone" while
conceding household responsibilities -> beats any other single
factor incl. income + household responsibilities (body2 s1 both
routes, conclusion); de120 intro1 both stances weakened
"benefits individuals rather than society" to "chiefly rewards
... rather than the wider community" -> negation scope restored.
(de61 Tab1 "ensure" is overlay, not this slice.)
(2) E blocking 2026: de6 cue "fit childcare" completed with
coordinated object + "around work"; de19 structure no longer
collapses "producer access", VI b2s1 added "Tuy nhiên" removed
(both routes; garbled cue "cultural contact is largely" fixed
on all 3 copies); de9 cues "time and freedom people" and
"takes time away" completed with mandatory complements (all
copies, incl. largely_disagree copy of the latter).
(3) B minors source-owned: de90 conclusion VI truncated
"vi du lap" completed; de98 intro1 "a shift said to hurt" ->
explicit "a change that is said to harm", "home-grown dishes"
-> "traditional dishes" (both stances); de102 "children" ->
"young people" EN/VI/idea (proposition is young people/youth);
de20 intro1 "produce grown nearby" -> "food produced locally";
de29 intro1 "elsewhere in the universe / far too risky" ->
"on other planets / too dangerous" (3 stances); de76 intro2
named English/global-language proposition instead of generic
"shared international language" + detached local-language
sentence; de112 intro2 VI "va" -> "hoac" matching EN "or".
(4) E minors 2026: de43 idea b1s2 restored everyday-forms half
(both routes) + possessive retained in structure; de72
possessive retained, two cues completed; de154 cue restored
"public" head, structure retains "then" (both stance copies);
de132 possessive retained, two cues completed; de2 two cues
completed; de54 structure retains "Over time", two cues
completed; de74 cues completed ("best way...", "long gaps
since licensing" both copies); de66 idea restored "policies",
cue completed; de137 cue completed with "and services" (3
copies), VI redundant "cung ... giong het nhau" trimmed (all
copies).  Guided handwriting: positive intro2 overlapping cues
and negative b2s1 duplicate-subset cues de-duplicated.
(5) Corpus scans 2026, hand-read every candidate:
- integrated one-way ranking: all 39 integrated intro2 +
  conclusion read against view_a/view_b intro2; only de146
  ranked one side first unconditionally (fixed in (1)).
  Borderline conditional/split integrations (de23, de24, de29,
  de59, de104, de137, de142, de144, de150) hand-read as genuine
  splits/conditions distinct from both stronger stances,
  rejected.
- largely/completely narrowing markers (tolerable/alone/
  additional/baseline/only when/for some) in intro2/conclusion:
  20 hits read; only de7/de46/de131 narrowed the proposition
  (fixed).  "Alone" hits de5/de17/de26/de61/de77/de106/de117/
  de131-completely_disagree rebut a sole/best-factor claim that
  is itself the proposition; de49/de106 largely exceptions,
  de143 suitable-sites qualifier, de148 many-markets qualifier
  retain the general claim; all rejected.
- stronger-only-subgroup markers in view_a/view_b intro2/
  conclusion: 7 hits read; only de8 subgroup-ranked (fixed).
  de96/de103 general ranking, de138 general rule, de144/de150
  general claim with exceptions; rejected.
- intro1 chiefly/mainly/primarily/mostly/largely: 3 unique
  (de86, de94, de120); only de120 weakened a negation scope
  (fixed).  de86 "mainly harms" mirrors "negatively affects"
  vs "more opportunities than problems"; de94 "primarily serve"
  mirrors "purpose is to educate"; rejected.
- VI discourse marker without EN marker (Tuy nhien/Nguc lai/
  Trong khi do/Mat khac/Trai lai sentence-initial or after a
  full stop, EN without however/whereas/although/but/...):
  exactly 1 unique sentence, de19 b2s1 x2 copies (fixed).
- Cue missing coordinated object / mandatory complement:
  (a) verb cue followed by or/and + NP + preposition, 52 unique
  read; true cuts de6 (fixed) + de27 "provide shared sports"
  and de89 "keep useful leads" (completed below); the rest are
  complete first conjuncts of VP coordination, rejected.
  (b) cue ending bare subject before a cut relative clause /
  particle before cut from/of complement / bare verb: 20 unique
  read; true cuts de9 x2 (fixed) + de23, de44, de62, de138,
  de76, de143, de46 (completed below); complete NP/relative
  cues (de27, de37, de94, de110, de117, de120, de1, de116,
  de35, de99, de153) rejected.
  (c) cue ending dangling adjective before its head noun:
  ~90 hits read, almost all predicative-complete; only de39
  "common idea of modern" cut its head "dress" (completed).
- Structure collapsing head + complement (ditransitive
  give/offer/... frames): candidates read; true collapses
  de19 (fixed) + de4 "give an unlicensed [ ] to do it"
  (person+permission), de55 "give [ ] and help" (effort+
  direction), de66 "give [ ] of who" (little indication),
  de121 "give [ ]." (immediate feedback) -- head noun retained
  below.  Frames masking only the direct object with the
  indirect object retained (give X a [ ] to..., give [ ] to X
  = priority) are sound, rejected.  Possessive masking is a
  systemic minor outside the blocking class; fixed only where
  the E reader named it (de43/de72/de132), not corpus-wide.
OVERLAY NOTES (for integrator, NOT edited here): overlay slots
mirroring the changed source sentences/cues/VI need the usual
mechanical sync -- de146 integrated intro2/conclusion/b1s1/
b2s1 + alt b2 result, de131 largely_agree intro2/conclusion,
de8 view_b_stronger intro2/conclusion, de46
completely_disagree intro2/conclusion, de7 largely_agree b2s1/
conclusion, de120 intro1 (both stances), de19 b2s1 VI +
b2_six_a_branch structure, de6/de9/de27/de89/de23/de44/de62/
de138/de76/de143/de46/de39 cue completions, de4/de55/de66/
de121 structure heads, and the minor/E records in (3)-(4).
Overlay position/label gist for de146 integrated, de131
largely_agree, de8 view_b_stronger, de46 completely_disagree
and de7 largely_agree must be re-checked against the new
source scope (old gist may still say first/additional/
subgroup/tolerable/income-alone).  de61 Tab1 "ensure" remains
an overlay-owned item from the B report.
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


def SENT(old_en, **fields):
    """Hand-written replacement for one exact sentence, all copies."""
    new_en = fields.get("en", old_en)
    hits = [(p, r) for p, r in _all_recs() if r["en"] in (old_en, new_en)]
    if not hits:
        missing.append(f"SENT not found: {old_en[:70]!r}")
        return
    for path, r in hits:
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


def SUB(de, field, old, new):
    """Exact hand-read substring fix inside one field of one topic."""
    hits = 0
    for path, r in _all_recs(de):
        if old in r.get(field, ""):
            _set(path, r, field, r[field].replace(old, new))
            touched.append((path, r))
            hits += 1
        elif new in r.get(field, ""):
            touched.append((path, r))
            hits += 1
    if not hits:
        missing.append(f"SUB not found: {de} {field} {old[:50]!r}")


def STR(old, new):
    hits = 0
    for path, r in _all_recs():
        if r.get("structure") == old:
            _set(path, r, "structure", new)
            touched.append((path, r))
            hits += 1
        elif r.get("structure") == new:
            touched.append((path, r))
            hits += 1
    if not hits:
        missing.append(f"STR not found: {old[:70]!r}")


# ================================================================
# (1) B blocking: stance scope
# ================================================================
# de146 integrated: ranking -> two substantial shares.
R("de146", "integrated", "intro", None, "intro2",
  en="Neither claim should swallow the other: urgent Earth-based "
     "services and the search for life beyond Earth should each "
     "hold a substantial share of public spending, judged by what "
     "each share achieves rather than by which claim comes first.",
  vi="Không phía nào nên nuốt phía kia: dịch vụ cấp thiết trên "
     "Trái Đất và việc tìm kiếm sự sống ngoài Trái Đất mỗi bên "
     "nên giữ một phần đáng kể trong chi tiêu công, được đánh giá "
     "theo điều mỗi phần đạt được chứ không theo phía nào đến trước.",
  idea="Tích hợp: hai phía mỗi bên một phần đáng kể, đánh giá "
       "theo kết quả, không xếp trước/sau",
  words=["Neither claim should swallow the other",
         "each hold a substantial share of public spending"],
  structure="Neither claim should swallow the other: urgent "
            "Earth-based services and the search for life beyond "
            "Earth should each hold a substantial [nội dung] of "
            "public spending, judged by what each share achieves "
            "rather than by which claim comes [nội dung].")
R("de146", "integrated", "conclusion", None, "conclusion",
  en="Overall, Earth-based needs and the search for life each "
     "deserve a substantial, separately justified share: protecting "
     "people from preventable harm and answering fundamental "
     "scientific questions are distinct public purposes, and "
     "neither is merely what remains after the other is funded.",
  vi="Nhìn chung, nhu cầu trên Trái Đất và việc tìm kiếm sự sống "
     "mỗi bên xứng đáng một phần đáng kể, được biện minh riêng: "
     "bảo vệ con người khỏi tổn hại có thể phòng tránh và trả lời "
     "câu hỏi khoa học cơ bản là những mục đích công khác nhau, và "
     "không bên nào chỉ là phần còn lại sau khi bên kia được cấp vốn.",
  idea="Khép tích hợp: mỗi bên một phần đáng kể biện minh riêng, "
       "không bên nào là phần còn lại",
  words=["each deserve a substantial, separately justified share",
         "neither is merely what remains after the other is funded"],
  # Integrator structure-collapse fix folded in: funded
  # retained, purposes masked instead of share/funded.
  structure="Overall, Earth-based needs and the search for life "
            "each deserve a substantial, separately justified "
            "share: protecting people from preventable harm and "
            "answering fundamental scientific questions are "
            "distinct public [nội dung], and neither is merely "
            "what remains after the other is funded.")
SENT("A modest search can carry a limited share of spending "
     "because it addresses fundamental scientific questions and "
     "advances useful technology.",
     en="The search for life beyond Earth deserves a substantial "
        "share of public spending because it addresses fundamental "
        "scientific questions and advances useful technology.",
     vi="Việc tìm kiếm sự sống ngoài Trái Đất xứng đáng một phần "
        "đáng kể trong chi tiêu công vì nó xử lý câu hỏi khoa học "
        "cơ bản và thúc đẩy công nghệ hữu ích.",
     idea="Tích hợp phía A: tìm kiếm xứng đáng phần đáng kể",
     words=["deserves a substantial share of public spending",
            "advances useful technology"],
     structure="The search for life beyond Earth deserves a "
               "substantial [nội dung] of public spending because "
               "it addresses fundamental scientific questions and "
               "advances useful [nội dung].")
# Only the integrated copies carry this exact EN with the
# integrated idea; view_a/view_b copies share the EN, so scope
# the body2 topic sentence by path instead.
for rt in ("primary", "editorial_2026_alternative"):
    R("de146", "integrated", "body2", rt, "b2s1",
      en="Urgent Earth-based problems likewise deserve a "
         "substantial share of public spending because basic "
         "needs and preventable harms remain underfunded.",
      vi="Vấn đề cấp thiết trên Trái Đất cũng xứng đáng một phần "
         "đáng kể trong chi tiêu công vì nhu cầu cơ bản và tổn "
         "hại có thể phòng tránh vẫn thiếu ngân sách.",
      idea="Tích hợp phía B: vấn đề Trái Đất xứng đáng phần đáng kể",
      words=["likewise deserve a substantial share of public spending",
             "remain underfunded"],
      # Integrator structure-collapse fix: underfunded kept.
      structure="Urgent Earth-based [nội dung] likewise deserve "
                "a substantial share of public spending because "
                "basic needs and preventable harms remain "
                "underfunded.")
R("de146", "integrated", "body2", "editorial_2026_alternative",
  "b2_six_a_result",
  en="That measurability is how the Earth-based share should be "
     "judged, just as the search share should be judged by the "
     "evidence its missions produce.",
  vi="Khả năng đo lường đó là cách phần dành cho Trái Đất nên "
     "được đánh giá, cũng như phần tìm kiếm nên được đánh giá "
     "bằng chứng cứ các sứ mệnh tạo ra.",
  idea="Hệ quả: mỗi phần đánh giá theo thước đo riêng, đo lường "
       "được và chứng cứ sứ mệnh",
  words=["how the Earth-based share should be judged",
         "judged by the evidence its missions produce"],
  structure="That measurability is how the Earth-based "
            "[nội dung] should be judged, just as the search "
            "share should be judged by the [nội dung] its "
            "missions produce.")

# de131 largely_agree: additional/baseline -> more important.
R("de131", "largely_agree", "intro", None, "intro2",
  en="Although treating existing illness remains essential, I "
     "largely agree that promoting healthy lifestyles is more "
     "important than treatment in public spending, because "
     "prevention can reduce avoidable disease and future demand "
     "for care across the whole population.",
  vi="Dù điều trị bệnh hiện có vẫn thiết yếu, tôi phần lớn đồng "
     "ý rằng thúc đẩy lối sống lành mạnh quan trọng hơn điều trị "
     "trong chi tiêu công, vì phòng ngừa có thể giảm bệnh tránh "
     "được và nhu cầu chăm sóc tương lai trên toàn dân số.",
  idea="Lập trường phần lớn đồng ý: phòng ngừa quan trọng hơn "
       "điều trị, điều trị vẫn thiết yếu",
  words=["promoting healthy lifestyles is more important than treatment",
         "reduce avoidable disease and future demand for care"],
  structure="Although treating existing illness remains "
            "[nội dung], I largely agree that promoting healthy "
            "lifestyles is more important than treatment in public "
            "spending, because prevention can reduce avoidable "
            "disease and future demand for [nội dung].")
R("de131", "largely_agree", "conclusion", None, "conclusion",
  en="I largely agree that prevention is more important than "
     "treatment in public spending: promoting healthy lifestyles "
     "should receive the larger share, because each illness "
     "prevented also removes the treatment that illness would "
     "have required.",
  vi="Tôi phần lớn đồng ý rằng phòng ngừa quan trọng hơn điều "
     "trị trong chi tiêu công: thúc đẩy lối sống lành mạnh nên "
     "nhận phần lớn hơn, vì mỗi bệnh được phòng tránh cũng loại "
     "bỏ việc điều trị mà bệnh đó lẽ ra cần.",
  idea="Khép phần lớn đồng ý: phòng ngừa quan trọng hơn, nhận "
       "phần lớn hơn",
  words=["prevention is more important than treatment",
         "should receive the larger share"],
  structure="I largely agree that prevention is more important "
            "than [nội dung] in public spending: promoting healthy "
            "lifestyles should receive the larger [nội dung], "
            "because each illness prevented also removes the "
            "treatment that illness would have required.")

# de8 view_b_stronger: subgroup -> general ranking.
R("de8", "view_b_stronger", "intro", None, "intro2",
  en="Although enjoyable work supports motivation, I give greater "
     "weight to job security in general, because a reliable "
     "income protects essential living needs, whereas satisfaction "
     "can be rebuilt by changing tasks or employers without first "
     "losing that income.",
  vi="Dù công việc thú vị hỗ trợ động lực, tôi coi sự ổn định "
     "việc làm quan trọng hơn nói chung, vì thu nhập đáng tin cậy "
     "bảo vệ các nhu cầu sống thiết yếu, trong khi sự hài lòng có "
     "thể được xây lại bằng cách đổi nhiệm vụ hoặc nơi làm mà "
     "không phải mất thu nhập đó trước.",
  idea="Lập trường B: an ninh việc làm quan trọng hơn nói chung",
  words=["give greater weight to job security in general",
         "a reliable income protects essential living needs"],
  structure="Although enjoyable work supports motivation, I give "
            "greater [nội dung] to job [nội dung] in general, "
            "because a reliable income protects essential living "
            "needs, whereas satisfaction can be rebuilt by "
            "changing tasks or employers without first losing "
            "that [nội dung].")
R("de8", "view_b_stronger", "conclusion", None, "conclusion",
  en="Job satisfaction is valuable, but job security deserves "
     "priority in general: a permanent job protects essential "
     "living needs and gives workers a stable base from which "
     "to seek more satisfying work.",
  vi="Sự hài lòng trong công việc có giá trị, nhưng sự ổn định "
     "việc làm cần được ưu tiên nói chung: việc làm lâu dài bảo "
     "vệ nhu cầu sống thiết yếu và cho người lao động nền tảng "
     "ổn định để tìm công việc thỏa mãn hơn.",
  idea="Khép lập luận B: an ninh việc làm ưu tiên nói chung, "
       "nền tảng tìm việc thỏa mãn hơn",
  words=["job security deserves priority in general",
         "a stable base from which to seek more satisfying work"],
  structure="Job satisfaction is valuable, but job "
            "[nội dung] deserves priority in general: a permanent "
            "[nội dung] protects essential living needs and gives "
            "workers a stable base from which to seek more "
            "satisfying work.")

# de46 completely_disagree: tolerable/alone -> full proposition.
R("de46", "completely_disagree", "intro", None, "intro2",
  en="I completely disagree that many people would rather remain "
     "unemployed than do a job they do not enjoy, because even a "
     "job they dislike preserves income, routine and professional "
     "contacts while they look for another role.",
  vi="Tôi hoàn toàn không đồng ý rằng nhiều người thà thất "
     "nghiệp còn hơn làm công việc họ không thích, vì ngay cả "
     "công việc họ không thích vẫn giữ thu nhập, nếp sinh hoạt "
     "và quan hệ nghề nghiệp trong khi họ tìm vai trò khác.",
  idea="Lập trường hoàn toàn không đồng ý: bác bỏ toàn bộ mệnh "
       "đề thà thất nghiệp",
  words=["completely disagree that many people would rather remain unemployed",
         "even a job they dislike preserves income"],
  # Integrator structure-collapse fix: unemployed retained.
  structure="I completely disagree that many people would rather "
            "remain unemployed than do a job they do not enjoy, "
            "because even a job they dislike preserves income, "
            "routine and professional contacts while they look "
            "for another [nội dung].")
R("de46", "completely_disagree", "conclusion", None, "conclusion",
  en="I completely disagree that many workers would rather remain "
     "unemployed than stay in a job they do not enjoy. Even an "
     "unsatisfying role can provide income, routine and social "
     "contact while the worker looks for a better fit.",
  vi="Tôi hoàn toàn không đồng ý rằng nhiều người lao động thà "
     "thất nghiệp còn hơn ở lại công việc họ không thích. Ngay "
     "cả vai trò không thỏa mãn vẫn có thể cho thu nhập, nếp "
     "sinh hoạt và tiếp xúc xã hội trong khi người lao động tìm "
     "công việc phù hợp hơn.",
  idea="Khép hoàn toàn không đồng ý: bác bỏ thà thất nghiệp, "
       "việc không thỏa mãn vẫn cho thu nhập/nếp/tiếp xúc",
  words=["completely disagree that many workers would rather remain unemployed",
         "Even an unsatisfying role can provide income"],
  # Integrator structure-collapse fix: unemployed and
  # unsatisfying retained, role masked.
  structure="I completely disagree that many workers would "
            "rather remain unemployed than stay in a job they do "
            "not enjoy. Even an unsatisfying [nội dung] can "
            "provide income, routine and social contact while "
            "the worker looks for a better fit.")

# de7 largely_agree: income alone -> any other single factor.
SENT("On the same measures of what people buy, how often they "
     "shop and where they shop, age group usually predicts "
     "recurring habits more reliably than income alone, because "
     "life stages set needs, routines and preferred channels "
     "together.",
     en="On the same measures of what people buy, how often they "
        "shop and where they shop, age group usually predicts "
        "recurring habits more reliably than any other single "
        "factor, including income and household responsibilities, "
        "because life stages set needs, routines and preferred "
        "channels together.",
     vi="Trên cùng các thước đo họ mua gì, mua sắm thường xuyên "
        "đến đâu và mua ở đâu, nhóm tuổi thường dự đoán thói quen "
        "lặp lại đáng tin cậy hơn bất kỳ yếu tố đơn lẻ nào khác, "
        "kể cả thu nhập và trách nhiệm gia đình, vì các giai đoạn "
        "cuộc đời cùng đặt ra nhu cầu, nếp sinh hoạt và kênh ưa thích.",
     idea="Thân chính: trên cùng thước đo mua gì, tần suất và nơi "
          "mua, nhóm tuổi dự đoán tốt hơn mọi yếu tố đơn lẻ khác",
     words=["On the same measures of what people buy",
            "more reliably than any other single factor"],
     structure="On the same measures of what [nội dung] buy, how "
               "often they shop and where they shop, [nội dung] "
               "usually predicts recurring habits more reliably "
               "than any other single [nội dung], including income "
               "and household responsibilities, because "
               "[nội dung] stages set needs, routines and "
               "preferred channels together.")
R("de7", "largely_agree", "conclusion", None, "conclusion",
  en="Age group is not the only influence, but I largely agree "
     "that it is often the strongest influence on shopping "
     "habits: judged by what people buy, how often they shop and "
     "where they shop, it predicts recurring habits more reliably "
     "than any other single factor, including income and "
     "household responsibilities, because it shapes needs and "
     "preferred channels across life stages.",
  vi="Nhóm tuổi không phải yếu tố duy nhất, nhưng tôi phần lớn "
     "đồng ý rằng nó thường là yếu tố ảnh hưởng mạnh nhất đến "
     "thói quen mua sắm: xét theo họ mua gì, mua sắm thường "
     "xuyên đến đâu và mua ở đâu, nó dự đoán thói quen lặp lại "
     "đáng tin cậy hơn bất kỳ yếu tố đơn lẻ nào khác, kể cả thu "
     "nhập và trách nhiệm gia đình, vì nó định hình nhu cầu và "
     "kênh ưa thích qua các giai đoạn cuộc đời.",
  idea="Kết đồng ý phần lớn: xét mua gì, tần suất và nơi mua, "
       "nhóm tuổi mạnh nhất, hơn mọi yếu tố đơn lẻ khác",
  words=["strongest influence on shopping habits",
         "more reliably than any other single factor"],
  structure="[nội dung] is not the only influence, but I largely "
            "agree that it is often the strongest influence on "
            "shopping habits: judged by what [nội dung] buy, how "
            "often they shop and where they shop, it predicts "
            "recurring habits more reliably than any other single "
            "[nội dung], including income and household "
            "responsibilities, because it shapes needs and "
            "preferred channels across [nội dung] stages.")

# de120 intro1 both stances: restore negation scope.
SENT("Because a degree chiefly rewards the graduate personally "
     "rather than the wider community, undergraduates ought to "
     "meet the entire expense themselves.",
     en="Because university education benefits the individual "
        "graduate rather than society as a whole, students should "
        "pay the full cost of their degree themselves.",
     vi="Vì giáo dục đại học mang lại lợi ích cho cá nhân người "
        "tốt nghiệp chứ không phải cho xã hội nói chung, sinh "
        "viên nên tự trả toàn bộ chi phí tấm bằng của mình.",
     idea="Diễn đạt lại đề: Vì giáo dục đại học mang lại lợi ích "
          "cho cá nhân người tốt nghiệp chứ không phải cho xã hội "
          "nói chung, sinh viên nên tự trả toàn bộ chi phí tấm "
          "bằng của mình.",
     words=["benefits the individual graduate rather than society as a whole",
            "pay the full cost of their degree"],
     structure="Because university education benefits the "
               "individual [nội dung] rather than society as a "
               "whole, students should pay the full [nội dung] "
               "of their degree themselves.")

# ================================================================
# (2) E blocking 2026
# ================================================================
CUE("fit childcare",
    "fit childcare or other responsibilities around work")
STR("[nội dung] can give a local [nội dung] to customers beyond "
    "a [tính từ bổ nghĩa] domestic market.",
    "[nội dung] can give a local producer access to customers "
    "beyond a [tính từ bổ nghĩa] domestic market.")
SUB("de19", "vi", "Tuy nhiên, tôi tin tăng cường",
    "Tôi tin tăng cường")
CUE("cultural contact is largely",
    "increased business and cultural contact")
CUE("time and freedom people",
    "reduce the time and freedom people have to enjoy daily life")
CUE("takes time away",
    "takes time away from rest or relationships")

# ================================================================
# (3) B minors, source-owned
# ================================================================
SUB("de90", "vi", "Gia đình cho ví dụ lặp, còn trường",
    "Gia đình đưa ra những ví dụ lặp đi lặp lại, còn trường")
SENT("Across numerous nations, home-grown dishes are giving way "
     "to fast food from abroad, a shift said to hurt both "
     "households and the wider community.",
     en="Across numerous nations, traditional dishes are giving "
        "way to international fast food, a change that is said "
        "to harm both families and the wider community.",
     vi="Ở nhiều quốc gia, món ăn truyền thống đang nhường chỗ "
        "cho đồ ăn nhanh quốc tế, một thay đổi được cho là gây "
        "hại cho cả gia đình lẫn cộng đồng rộng hơn.",
     idea="Diễn đạt lại đề: Ở nhiều quốc gia, món ăn truyền "
          "thống đang nhường chỗ cho đồ ăn nhanh quốc tế, một "
          "thay đổi được cho là gây hại cho cả gia đình lẫn cộng "
          "đồng rộng hơn.",
     words=["traditional dishes are giving way to international fast food",
            "said to harm both families and the wider community"],
     structure="Across numerous nations, [nội dung] dishes are "
               "giving way to international fast [nội dung], a "
               "change that is said to harm both families and "
               "the wider [nội dung].")
# de102: proposition is young people/youth, not children.
SUB("de102", "en", "without ranking children against each other",
    "without ranking young people against each other")
SUB("de102", "en", "making some children anxious",
    "making some young people anxious")
SUB("de102", "en", "can make some children anxious",
    "can make some young people anxious")
SUB("de102", "en", "while allowing children to learn",
    "while allowing young people to learn")
SUB("de102", "vi", "không xếp hạng trẻ với nhau",
    "không xếp hạng người trẻ với nhau")
SUB("de102", "vi", "khiến một số trẻ lo âu",
    "khiến một số người trẻ lo âu")
SUB("de102", "vi", "đồng thời cho trẻ học",
    "đồng thời cho người trẻ học")
SUB("de102", "idea", "khiến một số trẻ lo âu",
    "khiến một số người trẻ lo âu")
CUE("without ranking children", "without ranking young people")
CUE("hostile coaching can make some children anxious",
    "hostile coaching can make some young people anxious")
CUE("can make some children anxious",
    "can make some young people anxious")
SENT("Shoppers increasingly pick food brought in from abroad "
     "over produce grown nearby.",
     en="Food brought in from abroad is increasingly chosen over "
        "food produced locally.",
     vi="Thực phẩm đưa từ nước ngoài về ngày càng được chọn thay "
        "vì thực phẩm sản xuất tại địa phương.",
     idea="Diễn đạt lại đề: Thực phẩm đưa từ nước ngoài về ngày "
          "càng được chọn thay vì thực phẩm sản xuất tại địa phương.",
     words=["Food brought in from abroad",
            "chosen over food produced locally"],
     structure="Food brought in from [nội dung] is increasingly "
               "chosen over food produced [nội dung].")
SENT("Transmitting signals towards possible intelligent beings "
     "elsewhere in the universe attracts some researchers, while "
     "others regard making contact as far too risky.",
     en="Sending messages to intelligent life on other planets "
        "attracts some scientists, while others regard making "
        "contact as too dangerous.",
     vi="Việc gửi thông điệp tới sự sống thông minh trên các "
        "hành tinh khác thu hút một số nhà khoa học, trong khi "
        "người khác coi việc liên lạc là quá nguy hiểm.",
     idea="Diễn đạt lại đề: Việc gửi thông điệp tới sự sống "
          "thông minh trên các hành tinh khác thu hút một số nhà "
          "khoa học, trong khi người khác coi việc liên lạc là "
          "quá nguy hiểm.",
     words=["Sending messages to intelligent life on other planets",
            "regard making contact as too dangerous"],
     structure="Sending messages to intelligent life on other "
               "[nội dung] attracts some scientists, while others "
               "regard making [nội dung] as too dangerous.")
R("de76", "largely_agree", "intro", None, "intro2",
  en="I largely agree that the advantages of English spreading "
     "as a global language will continue to outweigh its "
     "disadvantages, because a shared language can keep reducing "
     "communication costs across borders, even though local "
     "languages should still be learned and used alongside English.",
  vi="Tôi phần lớn đồng ý rằng lợi ích của việc tiếng Anh lan "
     "rộng như một ngôn ngữ toàn cầu sẽ tiếp tục lớn hơn bất lợi "
     "của nó, vì một ngôn ngữ chung vẫn có thể giảm chi phí giao "
     "tiếp xuyên biên giới, dù ngôn ngữ địa phương vẫn nên được "
     "học và sử dụng song song với tiếng Anh.",
  idea="Lập trường của bài: Phần lớn đồng ý lợi ích tiếng Anh "
       "toàn cầu tiếp tục lớn hơn bất lợi; ngôn ngữ địa phương "
       "vẫn được giữ song song",
  words=["advantages of English spreading as a global language",
         "continue to outweigh its disadvantages",
         "communication costs"],
  structure="I largely agree that the advantages of English "
            "spreading as a global [nội dung] will continue to "
            "outweigh its disadvantages, because a shared "
            "language can keep reducing [nội dung] costs across "
            "borders, even though local languages should still "
            "be learned and used alongside English.")
SUB("de112", "vi",
    "chi phí không cần thiết cho hộ gia đình và môi trường",
    "chi phí không cần thiết cho hộ gia đình hoặc môi trường")

# ================================================================
# (4) E minors 2026 + guided
# ================================================================
# de43: idea restored everyday-forms half, both routes.
for rt in ("primary", "alternative"):
    R("de43", "default", "body1", rt, "b1s2",
      idea="Lý do trực tiếp: Khả năng đọc viết hạn chế làm thu hẹp "
           "cơ hội việc làm và khiến biểu mẫu, biển báo, hóa đơn "
           "và hướng dẫn sức khỏe hằng ngày khó sử dụng nếu không "
           "có trợ giúp.")
STR("This can make [nội dung] depend on another [nội dung] "
    "availability and force the applicant to disclose details "
    "they would prefer to keep private.",
    "This can make [nội dung] depend on another person's "
    "availability and force the applicant to disclose details "
    "they would prefer to keep private.")
# de72
STR("A social [nội dung] outside work is important because "
    "relying mainly on colleagues can blur professional "
    "boundaries and narrow a [nội dung] identity.",
    "A social [nội dung] outside work is important because "
    "relying mainly on colleagues can blur professional "
    "boundaries and narrow a person's identity.")
CUE("team loyalties",
    "consider team loyalties or future decisions at work")
CUE("office hierarchy", "shaped by the office hierarchy")
# de154
CUE("transport, local services or food distribution",
    "public transport, local services or food distribution")
STR("Each [nội dung] serves a practical [nội dung] that a "
    "[nội dung] with better local connections might meet "
    "another [nội dung].",
    "Each [nội dung] then serves a practical [nội dung] that a "
    "[nội dung] with better local connections might meet "
    "another [nội dung].")
# de132
STR("Those [tính từ bổ nghĩa] expenses do not necessarily "
    "appear in the [nội dung] accounts or in the [nội dung] "
    "of the goods.",
    "Those [tính từ bổ nghĩa] expenses do not necessarily "
    "appear in the factory's accounts or in the [nội dung] "
    "of the goods.")
CUE("extra expenses",
    "extra expenses do not necessarily appear in the factory's accounts")
CUE("recorded production", "increase in recorded production")
# de2
CUE("visual choice", "why a visual choice works")
CUE("ordinary classrooms", "teach large groups in ordinary classrooms")
# de54
STR("Over [nội dung], those repeated tasks may build "
    "relationships that a [nội dung] event would be less "
    "likely to sustain.",
    "Over time, those repeated tasks may build relationships "
    "that a [nội dung] event would be less likely to sustain.")
CUE("share tools", "share tools, water the beds on different days")
CUE("build relationships",
    "build relationships that a one-off community event would "
    "be less likely to sustain", de="de54")
# de74
CUE("way to make road transport safer",
    "best way to make road transport safer")
CUE("long gaps", "long gaps since licensing")
# de66
R("de66", "view_b_stronger", "body2", "editorial_2026_alternative",
  "b2s2",
  idea="Lý do trực tiếp: Chính sách, biên giới và thái độ xã hội "
       "hình thành giúp con người giải thích vì sao điều kiện "
       "hiện tại khác nhau giữa các xã hội")
CUE("policy makers", "gives today's policy makers a concrete reason")
# de137
CUE("expands access to reliable goods",
    "expands access to reliable goods and services")
SUB("de137", "vi",
    "cùng các cửa hàng và sản phẩm giống hệt nhau",
    "các cửa hàng và sản phẩm giống nhau")
# Guided handwriting de-duplication.
_set("handwriting.json/positive/intro2", H["positive"]["intro2"],
     "words", ["see this shift as mainly positive",
               "saves time in study, administration and teamwork"])
touched.append(("handwriting.json/positive/intro2",
                H["positive"]["intro2"]))
_set("handwriting.json/negative/b2s1", H["negative"]["b2s1"],
     "words", ["This decline is mainly negative",
               "supports fine motor skills and some forms of learning"])
touched.append(("handwriting.json/negative/b2s1",
                H["negative"]["b2s1"]))

# ================================================================
# (5) Corpus-scan hand fixes (see docstring scan ledger)
# ================================================================
CUE("provide shared sports",
    "provide shared sports and meeting space for local groups")
CUE("keep useful leads",
    "keep useful leads or advice to themselves")
CUE("in-person support residents",
    "in-person support residents need most")
CUE("associations and criteria people",
    "associations and criteria people use when they judge a product")
CUE("argue that university students",
    "university students can reasonably pay part of the cost")
CUE("select reports that fit",
    "select reports that fit the concepts already being taught")
CUE("without good English teaching are locked out",
    "without good English teaching are locked out of opportunities")
CUE("carry water away", "carry water away from nearby streets")
CUE("budgeted period away", "budgeted period away from work")
CUE("common idea of modern",
    "common idea of modern and practical dress")
STR("[nội dung] can help a licensed [nội dung] explain or "
    "coordinate the work, but it cannot give an unlicensed "
    "[nội dung] to do it.",
    "[nội dung] can help a licensed [nội dung] explain or "
    "coordinate the work, but it cannot give an unlicensed "
    "person permission to do it.")
STR("[nội dung] matters greatly for [nội dung] because demanding "
    "goals can give [nội dung] and help [nội dung] persist "
    "through setbacks. It remains a mainly positive "
    "[nội dung], because personal progress usually respects "
    "the interests and contributions of others.",
    "[nội dung] matters greatly for [nội dung] because demanding "
    "goals can give [nội dung] direction and help [nội dung] "
    "persist through setbacks. It remains a mainly positive "
    "[nội dung], because personal progress usually respects "
    "the interests and contributions of others.")
STR("When a [nội dung] moves some teaching [nội dung], records "
    "of [nội dung] in physical classrooms give [nội dung] of "
    "who can study effectively at [nội dung].",
    "When a [nội dung] moves some teaching [nội dung], records "
    "of [nội dung] in physical classrooms give little "
    "indication of who can study effectively at [nội dung].")
STR("Animations, [nội dung] demonstrations, educational games "
    "and [nội dung] can make [nội dung] material more "
    "[nội dung] and give [nội dung].",
    "Animations, [nội dung] demonstrations, educational games "
    "and [nội dung] can make [nội dung] material more "
    "[nội dung] and give immediate feedback.")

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
    print("round38_hand2026: FAILED checks")
    for b in bad + missing:
        print(" ", b)
    sys.exit(1)
for fn in FILES:
    if not DRY:
        (ROOT / fn).write_text(
            json.dumps(DATA[fn], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")
print(f"round38_hand2026: {len(changes)} field changes, "
      f"{len(seen)} records touched"
      + (" (dry-run)" if DRY else ""))
for c in changes:
    print(" ", c)
