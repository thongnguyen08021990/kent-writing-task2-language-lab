#!/usr/bin/env python3
"""Round-30 SOURCE-2026 fixes (Owner confirmed 2026-12-21).

Owns ONLY 2026.json + handwriting.json (+ this script).  No overlay
(academic-v2.json), JS, check.js, docs/reports, commit/push/merge/
deploy: the integrator syncs overlay slots from the EN/VI/idea/
title/label/words/structure paths printed here.  IDs/slot names
preserved.  handwriting.json scanned, no guided-source change needed.

Named Round-24 B blocking (14 prompts), stance coherence EN+VI+idea:
de2 intro1 comparison restored (art vs other subjects) in a genuine
paraphrase; de19 integrated verdict made conjunctive (embrace contact
AND protect local culture) with idea carrying both halves, not a
'provided' condition; de50 view_a criterion aligned everywhere
(prohibition only where serious risk to others persists despite
enforceable safeguards: intro/body head/conclusion); de64 largely_agree
conclusion un-shrunk from unproductive-study-only back to the general
less-study/more-activity verdict; de78 deterministic aptitude claims
softened to defensible frequency/return claims throughout agree stance
(heads, tails, intro, conclusion) and the alternative route label's
invented test-prep removed; de79 conditional-positive body head and
degree drift fixed (mainly positive throughout); de86 view_b intro
niche-to-general scope jump fixed (general business claim in intro as
in body/conclusion); de87 largely_disagree strawman 'general limit'
rewritten as disagreement with limiting detail itself (accuracy/
privacy standards are not a limit on detail), largely_agree conclusion
VI 'should remain possible' corrected (not 'can thuc hien'); de89
'positive only when' conditional verdict rewritten as mainly-positive
with bounded competition as mechanism; de90 teach/reinforce evasion
and dropped 'alongside formal education' qualifier fixed in
largely_disagree; de95 premise redefinition removed (useful functions
admitted, ban argued because they can be met non-commercially and
persuasion harms outweigh); de96 main-to-subset narrowing fixed
(view_a main claim in body head and conclusion) and integrated/view_b
attribution restored to 'main problem', not 'major'; de102 universal
stress/hostile-coaching-as-inherent softened (stress risk from public
ranking for many young people; hostile coaching is an aggravator, not
the inherent mechanism); de128 empirical overclaim hedged (displacement
may offset gains; no shrinking-targets/faster-than-offenders certainty).

Corpus scans (all 155 prompts):
- Conditional verdicts (positive/beneficial/worthwhile only-when,
  provided, positive-when): tautological/conditional trend verdicts
  fixed at de39, de42, de55, de93 (both stances), de59 view_a
  conclusion duplicate conditional removed; integrated criterion
  stances (de24, de59 integrated) retained -- the criterion IS the
  integrated answer and idea carries both halves.  de106/de12/de31
  'justified when' are scoped criteria consistent with intro/
  conclusion, retained.
- Deterministic absolutes: only de78 carried false deterministic
  claims; other always/never hits are negated, hypothetical or
  scoped (not always, may never, cannot guarantee), retained.
- Idea dropping condition halves: de19 (above), de59 view_a, de87
  largely_agree conclusion; scan of intro2/conclusion conditional EN
  vs idea found no other dropped half.
- intro1 near-verbatim vs question, ALL 155: near-verbatim defined as
  content-word cover >=0.70 AND longest copied token run >=8 (the
  'Whether ... remains a subject of debate' / 'Some argue that'
  wrapper around the question's own wording).  50 prompts matched and
  are rewritten as genuine paraphrases (EN+VI+idea+words, all
  stances); de2 rewritten additionally for the comparison restore.
- Severed words cues (cue ends mid-phrase: adjective severed from its
  noun, incl. comma-severed): de104 'benefit from specialist',
  de75 'digital resources allow flexible', plus corpus finds de29
  'transmitting a distinctive', de62 'share costs through affordable'
  -- all completed to the full phrase in every route/stance.

EN-changed slots get words cues inside the new EN and a regenerated
structure frame (round25 machinery, read-only import).  Idempotent:
set-by-slot / exact replacement; run twice, second run 0 changes.
"""
import collections
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "round25_source", Path(__file__).resolve().parent /
    "round25_source.py")
_r25 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_r25)  # structure machinery only; no writes

FILES = ["2026.json", "handwriting.json"]
DATA = {fn: json.loads((ROOT / fn).read_text(encoding="utf-8"))
        for fn in FILES}
D = DATA["2026.json"]
H = DATA["handwriting.json"]
counts = collections.Counter()
changes = []          # (path, field) for overlay/report sync
warnings = []
DRY = "--dry-run" in sys.argv
ALT = ["alternative"]
EALT = ["editorial_2026_alternative"]
PRI = ["primary"]


def records(de=None):
    for d, dv in D.items():
        if de and d != de:
            continue
        for st, sv in dv["stances"].items():
            for sec, val in sv.items():
                if sec in ("intro", "conclusion"):
                    for slot, r in val.items():
                        yield (f"2026.json/{d}/stances/{st}/{sec}/{slot}",
                               st, sec, "-", slot, r)
                elif isinstance(val, dict):
                    for rt, slots in val.items():
                        if isinstance(slots, dict):
                            for slot, r in slots.items():
                                if isinstance(r, dict) and "en" in r:
                                    yield (f"2026.json/{d}/stances/{st}/"
                                           f"{sec}/{rt}/{slot}",
                                           st, sec, rt, slot, r)


def _set(path, rec, field, new):
    if rec.get(field) == new:
        return
    rec[field] = new
    changes.append((path, field))
    counts[f"changed_{field}"] += 1


def S(de, st, sec, slot, en=None, vi=None, idea=None, title=None,
      words=None, routes=None):
    sv = D[de]["stances"][st]
    targets = []
    if sec in ("intro", "conclusion"):
        targets.append((f"2026.json/{de}/stances/{st}/{sec}/{slot}",
                        sv[sec][slot]))
    else:
        for rt, slots in sv[sec].items():
            if slot in slots and (routes is None or rt in routes):
                targets.append((f"2026.json/{de}/stances/{st}/{sec}/"
                                f"{rt}/{slot}", slots[slot]))
    if not targets:
        warnings.append(f"missing {de} {st} {sec} {slot} {routes}")
        return
    for path, rec in targets:
        for field, new in (("en", en), ("vi", vi), ("idea", idea),
                           ("title", title)):
            if new is not None:
                _set(path, rec, field, new)
        if words is not None and rec["words"] != list(words):
            rec["words"] = list(words)
            changes.append((path, "words"))
            counts["changed_words"] += 1


def label(de, st, sec, route, new):
    labels = D[de]["stances"][st]["route_labels"][sec]
    if labels.get(route) != new:
        labels[route] = new
        changes.append((f"2026.json/{de}/stances/{st}/route_labels/"
                        f"{sec}/{route}", "label"))
        counts["changed_label"] += 1


def W(de, old, new):
    """Complete a severed words cue wherever it occurs in de."""
    for path, st, sec, rt, slot, r in records(de):
        if old in r["words"]:
            r["words"] = [new if w == old else w for w in r["words"]]
            changes.append((path, "words"))
            counts["changed_words"] += 1


# ---------------------------------------------------------------- guards
STOP = set("the a an and or of to in for on is are be should would "
           "can could do does did what extent agree disagree discuss "
           "both views give your opinion whether people think some "
           "others more than this that it its as at by from with "
           "without".split())


def _toks(s):
    return re.findall(r"[a-z']+", s.lower().replace("\u2019", "'"))


def intro1_near_verbatim():
    """Prompts whose intro1 copies the question: content cover>=0.70
    and longest copied token run>=8."""
    out = []
    for de, dv in D.items():
        q = re.sub(r"(To what extent.*|Discuss both views.*|Do you "
                   r"agree.*|What are.*|How does.*|Is this a positive.*|"
                   r"Do the advantages.*|Why.*|What problems.*|What "
                   r"measures.*)$", "", dv["question"], flags=re.I)
        qt = _toks(q)
        qc = {t for t in qt if t not in STOP}
        seen = set()
        for sv in dv["stances"].values():
            en = sv["intro"]["intro1"]["en"]
            if en in seen:
                continue
            seen.add(en)
            it = _toks(en)
            ic = {t for t in it if t not in STOP}
            cover = len(qc & ic) / max(1, len(ic))
            best = 0
            for i in range(len(it)):
                for j in range(len(qt)):
                    k = 0
                    while (i + k < len(it) and j + k < len(qt)
                           and it[i + k] == qt[j + k]):
                        k += 1
                    best = max(best, k)
            if cover >= 0.70 and best >= 8:
                out.append(de)
    return sorted(set(out), key=lambda x: int(x[2:]))


SEVERED = [("de104", "benefit from specialist"),
           ("de75", "digital resources allow flexible"),
           ("de29", "Actually transmitting a distinctive"),
           ("de62", "reasonably share costs through affordable")]


def guards():
    g = {"intro1_near_verbatim_prompts": len(intro1_near_verbatim())}
    pats = [
        ("positive_only_when", None,
         r"\b(positive|beneficial) only when\b"),
        ("positive_when_verdict", None,
         r"\b(trend|development) is (generally |mainly )?positive when\b"
         r"|\bpositive quality when\b|\bpositive when (it|people|the)\b"),
        ("de19_provided", "de19", r"provided countries also protect"),
        ("de64_unproductive_only", "de64",
         r"replace some unproductive study time"),
        ("de78_deterministic", "de78",
         r"however (hard|much)|cannot supply the missing|"
         r"no realistic route to fluency|(?<!often )cannot give a pupil"),
        ("de86_niche_intro", "de86",
         r"opportunities it creates for businesses that can help"),
        ("de87_general_limit", "de87", r"general limit"),
        ("de87_vi_can_thuc_hien", "de87", r"vẫn cần được thực hiện"),
        ("de90_teach_evasion", "de90",
         r"largely disagree that schools should teach standards"),
        ("de95_premise_redefine", "de95",
         r"no useful purpose that requires commercial persuasion"),
        ("de96_major_attribution", "de96",
         r"species loss is a major environmental problem"),
        ("de102_inherent", "de102", r"is inherent in competing|"
         r"hostile coaching can make children"),
        ("de128_overclaim", "de128",
         r"shrinking number of unprotected|faster than offenders can|"
         r"unlikely to reverse it"),
        ("de2_intro1_no_comparison", "de2",
         r"given their importance to a child's development"),
    ]
    for name, de, pat in pats:
        g[name] = sum(1 for _, _, _, _, _, r in records(de)
                      if re.search(pat, " ".join(
                          [r["en"], r["vi"], r["idea"]]), re.I))
    g["severed_cues"] = sum(
        1 for de, cue in SEVERED
        for _, _, _, _, _, r in records(de) if cue in r["words"])
    # handwriting guided source: same severed/conditional scan
    hw = json.dumps(H, ensure_ascii=False)
    g["handwriting_severed_or_conditional"] = len(re.findall(
        r"benefit from specialist\"|allow flexible\"|positive only when",
        hw))
    return g


def exacts():
    # ---------------------------------------------------------- de19
    # Integrated: conjunctive verdict, idea carries both halves.
    vi = ("Các quốc gia nên đón nhận tiếp xúc thương mại và văn hóa "
          "ngày càng tăng vì lợi ích kinh tế và xã hội của nó, đồng "
          "thời chủ động bảo vệ ngôn ngữ, truyền thống và các thiết "
          "chế văn hóa địa phương khỏi sự mai một có thể tránh được.")
    S("de19", "integrated", "intro", "intro2", vi=vi,
      idea=f"Lập trường của bài: {vi}")
    vi = ("Tiếp xúc thương mại và văn hóa ngày càng tăng nên được đón "
          "nhận vì lợi ích kinh tế và xã hội, đồng thời các quốc gia "
          "cần bảo vệ ngôn ngữ, truyền thống và thể chế văn hóa địa "
          "phương khỏi sự mai một có thể tránh được.")
    S("de19", "integrated", "conclusion", "conclusion",
      en="Increasing business and cultural contact should be welcomed "
         "for its economic and social gains, and countries should at "
         "the same time protect local languages, traditions and "
         "cultural institutions from avoidable loss.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["welcomed for its economic and social gains",
             "protect local languages"])

    # ---------------------------------------------------------- de50
    # view_a criterion: prohibition where serious risk to others
    # persists despite enforceable safeguards -- body head aligned.
    vi = ("Tôi ủng hộ cấm thể thao nguy hiểm hoặc mạo hiểm khi hoạt "
          "động vẫn khiến người cứu hộ hoặc người khác gặp nguy hiểm "
          "nghiêm trọng dù đã có biện pháp an toàn có thể thực thi, "
          "vì tai nạn nghiêm trọng khi đó tạo chi phí và nguy hiểm "
          "vượt ra ngoài cá nhân tham gia.")
    S("de50", "view_a_stronger", "body2", "b2s1",
      en="I favour banning dangerous or extreme sports when they "
         "still expose rescuers or other people to serious danger "
         "despite enforceable safeguards, because severe accidents "
         "then impose costs and danger beyond the individual "
         "participant.",
      vi=vi, idea=f"Luận điểm chính: {vi}",
      words=["despite enforceable safeguards",
             "expose rescuers or other people to serious danger"])
    vi = ("Tôi ủng hộ cấm khi hoạt động vẫn tạo rủi ro nghiêm trọng "
          "cho người khác dù đã có biện pháp an toàn có thể thực "
          "thi. Ở nơi các biện pháp ấy giữ được rủi ro ở mức hợp lý, "
          "có cơ sở để người lớn được tự quyết định.")
    S("de50", "view_a_stronger", "conclusion", "conclusion",
      en="I favour prohibition where an activity still imposes a "
         "serious risk on others despite enforceable safeguards. "
         "Where those safeguards can keep the risk within reasonable "
         "bounds, adults have a reasonable case for being allowed to "
         "make the choice themselves.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["despite enforceable safeguards",
             "keep the risk within reasonable bounds"])

    # ---------------------------------------------------------- de64
    # largely_agree conclusion: general verdict, not unproductive-only.
    vi = ("Tôi phần lớn đồng ý rằng cha mẹ nói chung nên khuyến khích "
          "trẻ dành ít thời gian học hơn và nhiều thời gian hơn cho "
          "hoạt động thể chất. Sự thay đổi này hợp lý nhất khi trẻ giữ "
          "luyện tập tập trung thực sự cần cho nhu cầu học thiết yếu "
          "và nhận vận động đều đặn từ thời gian được giải phóng.")
    S("de64", "largely_agree", "conclusion", "conclusion",
      en="I largely agree that parents should generally encourage "
         "children to spend less time studying and more time on "
         "physical activities. The change makes most sense when "
         "children retain the focused practice they genuinely need "
         "for essential learning and gain regular movement from the "
         "time released.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["less time studying and more time on physical activities",
             "focused practice they genuinely need"])

    # ---------------------------------------------------------- de78
    # Deterministic aptitude claims softened (agree stance, all routes).
    vi = ("Tôi đồng ý trường không nên ép trẻ thiếu năng khiếu ngôn ngữ "
          "học ngoại ngữ, vì với nhiều em như vậy, tiến bộ thường chậm "
          "và kỹ năng dùng được thu lại thường ít so với thời gian bỏ "
          "ra, ngay cả khi có hỗ trợ thêm.")
    S("de78", "agree", "intro", "intro2",
      en="I agree that schools should not force children who lack a "
         "natural aptitude for languages to study a foreign language, "
         "because for many such pupils progress is often slow and "
         "the usable skill gained is often small relative to the "
         "time spent, even with extra support.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["progress is often slow",
             "small relative to the time spent"])
    vi = ("Trẻ thiếu năng khiếu ngôn ngữ tự nhiên thường tiến bộ chậm "
          "hơn nhiều so với bạn học dù nỗ lực đáng kể, nên ép các em "
          "học ngoại ngữ thường mang lại ít kỹ năng dùng được so với "
          "thời gian bỏ ra.")
    S("de78", "agree", "body1", "b1s1",
      en="Children who lack a natural aptitude for languages often "
         "progress much more slowly than classmates despite "
         "considerable effort, so forcing them to study a foreign "
         "language often yields little usable skill for the time "
         "spent.",
      vi=vi, idea=f"Luận điểm chính: {vi}",
      words=["progress much more slowly than classmates",
             "little usable skill for the time spent"])
    vi = ("Hỗ trợ thêm thường không bù được hoàn toàn năng khiếu còn "
          "thiếu: nhiều học sinh như vậy vẫn ghi nhớ từ và âm chậm "
          "hơn bạn học đáng kể.")
    S("de78", "agree", "body2", "b2s1",
      en="Extra support often cannot fully compensate for the missing "
         "aptitude: many such pupils still memorise words and sounds "
         "considerably more slowly than classmates.",
      vi=vi, idea=f"Luận điểm chính: {vi}",
      words=["cannot fully compensate for the missing aptitude",
             "considerably more slowly than classmates"])
    vi = ("Bài học bắt buộc vì vậy có thể liên tục đặt các em trước "
          "kết quả yếu ở môn mà năng khiếu của các em ít phù hợp, "
          "trong khi cơ hội đạt sự trôi chảy thường thấp.")
    S("de78", "agree", "body2", "b2s2",
      en="Compulsory lessons can therefore repeatedly leave these "
         "pupils with weak results in a subject their aptitude suits "
         "poorly, while their chance of reaching fluency is often "
         "low.",
      vi=vi, idea=f"Lý do trực tiếp: {vi}",
      words=["weak results in a subject",
             "chance of reaching fluency is often low"])
    # tails: primary body1 detail/result, alternative body1 detail,
    # primary body2 branch/detail/result, alternative body2 branch/
    # detail/result -- same softening, no invented test-prep.
    vi = ("Thất bại lặp lại như vậy dùng số giờ có thể dành cho môn "
          "học mà học sinh phù hợp hơn.")
    S("de78", "agree", "body1", "b1_six_p_detail", routes=PRI,
      en="That repeated lack of progress uses hours that could build "
         "a subject the pupil is better suited to.",
      vi=vi, idea=f"Cụ thể hóa: {vi}",
      words=["repeated lack of progress", "better suited to"])
    vi = ("Nỗ lực như vậy thường chỉ tạo khả năng nhớ mong manh, vì "
          "hạn chế nằm ở năng khiếu nhiều hơn ở thời gian luyện tập.")
    S("de78", "agree", "body1", "b1_six_a_detail", routes=ALT,
      en="The effort often produces only fragile recall, because the "
         "limitation lies more in aptitude than in practice time.",
      vi=vi, idea=f"Cụ thể hóa: {vi}",
      words=["only fragile recall", "more in aptitude than in practice time"])
    vi = ("Ngay cả khi giáo viên nghe riêng học sinh đó, âm và mẫu "
          "câu thường khó ở lại trong trí nhớ như với học sinh có "
          "năng khiếu.")
    S("de78", "agree", "body2", "b2_six_p_branch", routes=PRI,
      en="Even when a teacher hears such a pupil individually, the "
         "sounds and patterns often do not stay in memory as readily "
         "as they do for pupils with aptitude.",
      vi=vi, idea=f"Minh họa: {vi}",
      words=["do not stay in memory as readily"])
    vi = ("Sửa lỗi liên tục như vậy có thể tạo cảm giác xấu hổ nhiều "
          "hơn là một ngoại ngữ dùng được.")
    S("de78", "agree", "body2", "b2_six_p_detail", routes=PRI,
      en="Correction after correction can thus produce embarrassment "
         "more readily than a usable foreign language.",
      vi=vi, idea=f"Cụ thể hóa: {vi}",
      words=["produce embarrassment more readily"])
    vi = ("Bỏ bắt buộc với học sinh thiếu năng khiếu tránh được phần "
          "lớn thất bại dễ đoán đó mà không hạ thấp khóa học cho mọi "
          "người khác.")
    S("de78", "agree", "body2", "b2_six_p_result", routes=PRI,
      en="Removing the compulsion for pupils without aptitude avoids "
         "much of that predictable failure without lowering the "
         "course for everyone else.",
      vi=vi, idea=f"Hệ quả: {vi}",
      words=["avoids much of that predictable failure"])
    vi = ("Ngay cả dạy kèm cá nhân cũng thường không cho học sinh khả "
          "năng nghe âm và trí nhớ từ vựng ngang mức năng khiếu tự "
          "nhiên mang lại.")
    S("de78", "agree", "body2", "b2_six_a_branch", routes=ALT,
      en="Even individual tuition often cannot give a pupil the same "
         "ear for sounds and memory for words that natural aptitude "
         "provides.",
      vi=vi, idea=f"Minh họa: {vi}",
      words=["often cannot give a pupil the same ear for sounds"])
    vi = ("Cho môn học thành tự chọn với học sinh thiếu năng khiếu vì "
          "vậy thừa nhận một giới hạn thực tế, thay vì coi đó chỉ là "
          "vấn đề hỗ trợ.")
    S("de78", "agree", "body2", "b2_six_a_detail", routes=ALT,
      en="Making the subject optional for pupils who lack aptitude "
         "therefore recognises a real limitation instead of treating "
         "it as only a support problem.",
      vi=vi, idea=f"Cụ thể hóa: {vi}",
      words=["recognises a real limitation", "only a support problem"])
    label("de78", "agree", "body1", "alternative",
          "Thay thế — học sinh thiếu năng khiếu ngôn ngữ có thể dành "
          "gần hết buổi tối ghi nhớ từ mà bạn có năng khiếu nhớ sau "
          "một lần nghe")
    label("de78", "agree", "body2", "alternative",
          "Thay thế — ngay cả dạy kèm cá nhân cũng thường không cho "
          "học sinh khả năng nghe âm và trí nhớ từ vựng ngang mức "
          "năng khiếu tự nhiên mang lại")
    vi = ("Tôi đồng ý rằng trường không nên ép học sinh thiếu năng "
          "khiếu ngôn ngữ học ngoại ngữ, vì tiến bộ của các em thường "
          "chậm và kỹ năng thu được thường ít so với thời gian bỏ ra, "
          "nên thời gian đó thường có ích hơn ở nơi các em có thể "
          "tiến bộ đều.")
    S("de78", "agree", "conclusion", "conclusion",
      en="I agree that schools should not force pupils without a "
         "natural aptitude for languages to study a foreign language, "
         "because their progress is often slow and the skill gained "
         "is often small for the time spent, so that time is usually "
         "better used where they can make steady progress.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["progress is often slow", "make steady progress"])

    # ---------------------------------------------------------- de79
    # Conditional positive + degree drift: mainly positive throughout.
    vi = ("Tôi xem giới hạn pháp lý đối với số giờ doanh nghiệp có thể "
          "yêu cầu người lao động làm là một xu hướng chủ yếu tích "
          "cực, vì nó bảo vệ người lao động trước áp lực khiến tăng ca "
          "gần như bắt buộc và giảm hệ quả của sự mệt mỏi đối với cả "
          "nhóm.")
    S("de79", "default", "intro", "intro2",
      en="I regard legal limits on the hours employers can demand as "
         "a mainly positive development because they protect workers "
         "from pressures that can make overtime effectively "
         "compulsory and reduce the cost of fatigue for the whole "
         "team.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["mainly positive development",
             "make overtime effectively compulsory"])
    vi = ("Xu hướng này chủ yếu tích cực vì giới hạn vẫn có thể cho "
          "doanh nghiệp linh hoạt trong những đợt cao điểm thực sự "
          "ngắn hạn, đồng thời yêu cầu ghi nhận toàn bộ giờ làm để "
          "luật ngăn được tình trạng làm việc quá sức kéo dài.")
    S("de79", "default", "body2", "b2s1",
      en="The trend is mainly positive because limits can still allow "
         "employers flexibility during genuinely temporary peaks "
         "while requiring all hours worked to be recorded, so the "
         "law can prevent chronic overwork.",
      vi=vi, idea=f"Luận điểm chính: {vi}",
      words=["mainly positive because limits can still allow",
             "prevent chronic overwork"])

    # ---------------------------------------------------------- de86
    # view_b intro: general claim, as in body/conclusion (no niche).
    vi = ("Dù biến đổi khí hậu gây rủi ro nghiêm trọng, tôi coi trọng "
          "hơn những cơ hội nó tạo ra cho doanh nghiệp nói chung: nhu "
          "cầu đối với sản phẩm và dịch vụ giúp khách hàng tránh gián "
          "đoạn hoặc giảm chi phí năng lượng định kỳ có thể lớn hơn "
          "tổn thất mà doanh nghiệp phải đối mặt.")
    S("de86", "view_b_stronger", "intro", "intro2",
      en="Although climate change creates serious risks, I give more "
         "weight to the opportunities it creates for business "
         "generally: demand for products and services that help "
         "customers avoid disruption or reduce recurring energy "
         "costs can exceed the losses firms face.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["opportunities it creates for business generally",
             "reduce recurring energy costs"])

    # ---------------------------------------------------------- de87
    # largely_agree conclusion VI: remain possible, idea both halves.
    vi = ("Tôi phần lớn đồng ý rằng đưa tin chi tiết về tội phạm trên "
          "báo và truyền hình nên bị giới hạn bằng một quy tắc chung "
          "có tính ràng buộc, giữ lại chi tiết làm lộ danh tính nạn "
          "nhân và cáo buộc chưa kiểm chứng. Việc đưa tin làm rõ một "
          "xu hướng vì lợi ích công chúng hoặc cảnh báo nguy cơ vẫn "
          "có thể được thực hiện.")
    S("de87", "largely_agree", "conclusion", "conclusion", vi=vi,
      idea=f"Khép lập luận: {vi}")
    # largely_disagree: disagree with limiting detail itself, not a
    # strawman 'general limit'; accuracy/privacy standards govern how
    # detail is reported, they do not reduce the detail reported.
    vi = ("Tôi phần lớn không đồng ý rằng đưa tin chi tiết về tội phạm "
          "trên báo và truyền hình nên bị giới hạn. Chi tiết về tội "
          "phạm và hoạt động cảnh sát nên vẫn được đưa đầy đủ, với "
          "chuẩn mực chính xác và riêng tư chi phối cách đưa tin: "
          "không làm lộ danh tính nạn nhân và không khiến cáo buộc "
          "chưa kiểm chứng được chú ý quá mức.")
    S("de87", "largely_disagree", "intro", "intro2",
      en="I largely disagree that detailed reporting of crimes in "
         "newspapers and on TV should be limited. Detail about crime "
         "and policing should still be reported in full, with "
         "accuracy and privacy standards governing how it is "
         "reported: victims should not be identified, and unverified "
         "allegations should not be given undue prominence.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["should still be reported in full",
             "accuracy and privacy standards"])
    vi = ("Phải thừa nhận rằng chi tiết gây sốc về cách thức thực hiện "
          "tội phạm có thể gây hại nạn nhân hoặc ảnh hưởng bất lợi "
          "tới xét xử, nhưng đó là lý do để áp dụng chuẩn mực chính "
          "xác và riêng tư cho cách đưa tin, không phải để giới hạn "
          "mức độ chi tiết được đưa.")
    S("de87", "largely_disagree", "body1", "b1s1",
      en="Admittedly, graphic details about how a crime was committed "
         "can harm victims or prejudice trials, but that is a reason "
         "for accuracy and privacy standards governing how detail is "
         "reported, not for limiting how much detail is reported.",
      vi=vi, idea=f"Nhượng bộ phía không đồng ý: {vi}",
      words=["accuracy and privacy standards",
             "not for limiting how much detail is reported"])
    vi = ("Hạn chế mức độ chi tiết là rủi ro vì giám sát công khai đối "
          "với tội phạm và hoạt động cảnh sát quan trọng cho trách "
          "nhiệm giải trình.")
    S("de87", "largely_disagree", "body2", "b2s1",
      en="Restricting how much detail is reported is risky because "
         "public scrutiny of crime and policing is important for "
         "accountability.",
      vi=vi, idea=f"Luận điểm chính: {vi}",
      words=["Restricting how much detail is reported",
             "public scrutiny of crime and policing"])
    vi = ("Tôi phần lớn không đồng ý rằng đưa tin chi tiết về tội phạm "
          "trên báo và truyền hình nên bị giới hạn. Chuẩn mực chính "
          "xác và riêng tư có thể bảo vệ nạn nhân và kiềm chế cáo "
          "buộc chưa kiểm chứng mà không cắt giảm chi tiết, giữ lại "
          "việc đưa tin buộc các tổ chức chịu trách nhiệm và cảnh báo "
          "nguy cơ cho mọi người.")
    S("de87", "largely_disagree", "conclusion", "conclusion",
      en="I largely disagree that detailed reporting of crimes in "
         "newspapers and on TV should be limited. Accuracy and "
         "privacy standards can protect victims and restrain "
         "unverified allegations without cutting the detail "
         "reported, preserving reporting that holds institutions to "
         "account and alerts people to a risk.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["without cutting the detail reported",
             "holds institutions to account"])

    # ---------------------------------------------------------- de89
    # Conditional only-when verdict -> mainly positive, mechanism.
    vi = ("Xu hướng này chủ yếu tích cực vì cạnh tranh được giới hạn "
          "bởi hợp tác và luật chơi công bằng vẫn thúc đẩy cá nhân "
          "tiến bộ, trong khi rủi ro xuất hiện chủ yếu khi chiến "
          "thắng trở thành thước đo duy nhất.")
    S("de89", "default", "body2", "b2s1",
      en="The trend is mainly positive because competition bounded by "
         "cooperation and fair rules still pushes individuals to "
         "improve, while the risks arise mainly when winning becomes "
         "the sole measure.",
      vi=vi, idea=f"Luận điểm chính: {vi}",
      words=["competition bounded by cooperation and fair rules",
             "winning becomes the sole measure"])

    # ---------------------------------------------------------- de90
    # largely_disagree: no teach/reinforce evasion; qualifier restored.
    # Schools do teach classroom conduct; the disagreement is that
    # responsibility for good behaviour generally lies with families.
    vi = ("Tôi phần lớn không đồng ý rằng nhà trường chịu trách nhiệm "
          "dạy trẻ cư xử tốt bên cạnh giáo dục chính quy. Trường học "
          "có dạy và duy trì nếp ứng xử cần thiết trong lớp học chung, "
          "nhưng gia đình, nơi hình thành giá trị cốt lõi và hành vi "
          "từ lâu trước giáo dục chính quy, mới chịu trách nhiệm "
          "chính về cách cư xử tốt nói chung.")
    S("de90", "largely_disagree", "intro", "intro2",
      en="I largely disagree that schools are responsible for "
         "teaching children good behaviour as well as providing "
         "formal education. Schools do teach and maintain the "
         "conduct needed in a shared classroom, but families, who "
         "establish core values and behaviour long before formal "
         "schooling, carry the main responsibility for good "
         "behaviour generally.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["as well as providing formal education",
             "main responsibility for good behaviour generally"])
    vi = ("Phải thừa nhận rằng trường học dạy và duy trì nếp ứng xử "
          "trong lớp để trẻ học cùng nhau, nhưng trách nhiệm chính về "
          "cách cư xử tốt nói chung thuộc về gia đình.")
    S("de90", "largely_disagree", "body1", "b1s1",
      en="Admittedly, schools teach and maintain classroom conduct so "
         "that children can learn together, but the main "
         "responsibility for good behaviour generally lies with "
         "families.",
      vi=vi, idea=f"Nhượng bộ phía không đồng ý: {vi}",
      words=["teach and maintain classroom conduct",
             "main responsibility for good behaviour generally"])
    vi = ("Tôi phần lớn không đồng ý rằng nhà trường chịu trách nhiệm "
          "dạy trẻ cư xử tốt bên cạnh giáo dục chính quy. Gia đình "
          "mang lại những tấm gương lặp đi lặp lại định hình cách trẻ "
          "cư xử nói chung, trong khi trường học dạy nếp nghe và hợp "
          "tác cần thiết trong lớp học chung mà không thay thế trách "
          "nhiệm chính của cha mẹ.")
    S("de90", "largely_disagree", "conclusion", "conclusion",
      en="I largely disagree that schools are responsible for "
         "teaching children good behaviour as well as providing "
         "formal education. Families provide the repeated examples "
         "that shape how children behave generally, while schools "
         "teach the listening and cooperation routines needed in a "
         "shared classroom without replacing parents' main "
         "responsibility.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["as well as providing formal education",
             "without replacing parents' main responsibility"])

    # ---------------------------------------------------------- de95
    # Premise redefinition removed: useful functions admitted; ban
    # argued on non-commercial substitutes + outweighing harms.
    vi = ("Dù quảng cáo thực hiện chức năng hữu ích khi thông tin cho "
          "người tiêu dùng và tài trợ dịch vụ truyền thông, tôi phần "
          "lớn đồng ý rằng xã hội sẽ hưởng lợi từ lệnh cấm mọi hình "
          "thức quảng cáo, vì những chức năng đó có thể được đáp ứng "
          "từ nguồn phi thương mại, trong khi thuyết phục thương mại "
          "gây hại qua thao túng và áp lực.")
    S("de95", "largely_agree", "intro", "intro2",
      en="Although advertising performs useful functions by informing "
         "consumers and funding media services, I largely agree that "
         "society would benefit from a ban on all forms of "
         "advertising, because those functions can be met from "
         "non-commercial sources, while commercial persuasion causes "
         "harm through manipulation and pressure.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["performs useful functions",
             "met from non-commercial sources"])

    # ---------------------------------------------------------- de96
    # Attribution restored to 'main'; view_a conclusion un-narrowed.
    vi = ("Người ưu tiên vấn đề mất loài cho rằng mất đi một số loài "
          "nhất định là vấn đề môi trường chính vì hệ sinh thái phụ "
          "thuộc vào các sinh vật tương tác với nhau chứ không phải "
          "từng loài riêng lẻ.")
    for st, sec in (("integrated", "body1"), ("view_b_stronger", "body1")):
        S("de96", st, sec, "b1s1",
          en="Those who prioritise species loss argue that the loss of "
             "particular species is the main environmental problem "
             "because ecosystems depend on interacting organisms "
             "rather than isolated species.",
          vi=vi, idea=f"Quan điểm A: {vi}",
          words=["main environmental problem",
                 "ecosystems depend on interacting organisms"])
    vi = ("Mất loài là vấn đề môi trường chính vì hệ sinh thái phụ "
          "thuộc vào các sinh vật tương tác với nhau chứ không phải "
          "từng loài riêng lẻ, và tuyệt chủng loại bỏ vĩnh viễn một "
          "phần của mạng lưới đó.")
    S("de96", "view_a_stronger", "body2", "b2s1",
      en="Species loss is the main environmental problem because "
         "ecosystems depend on interacting organisms rather than "
         "isolated species, and extinction permanently removes part "
         "of that web.",
      vi=vi, idea=f"Quan điểm A phía chính: {vi}",
      words=["main environmental problem",
             "extinction permanently removes"])
    vi = ("Tôi coi mất đi một số loài nhất định là vấn đề môi trường "
          "chính và ưu tiên ngăn chặn nó, vì tuyệt chủng là vĩnh viễn "
          "và làm suy yếu các quan hệ sinh thái phụ thuộc vào loài đó. "
          "Biện pháp môi trường rộng vẫn cần thiết, nhưng chúng đứng "
          "sau việc ngăn mất mát không thể đảo ngược đó.")
    S("de96", "view_a_stronger", "conclusion", "conclusion",
      en="I regard the loss of particular species as the main "
         "environmental problem and give priority to preventing it, "
         "because extinction is permanent and weakens the ecological "
         "relationships that depend on the species. Wider "
         "environmental measures remain necessary, but they come "
         "after preventing that irreversible loss.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["main environmental problem",
             "preventing that irreversible loss"])

    # ---------------------------------------------------------- de102
    # Universal stress / hostile coaching as inherent softened.
    vi = ("Dù thi đấu được quản lý tốt có thể dạy người trẻ cách ứng "
          "phó mang tính xây dựng, tôi phần lớn đồng ý rằng thanh "
          "thiếu niên nên bị cấm tham gia thi đấu thể thao, vì xếp "
          "hạng và thắng thua công khai có thể gây căng thẳng cảm xúc "
          "cho nhiều người trẻ, trong khi lợi ích của thi đấu có được "
          "qua thể thao không thi đấu.")
    S("de102", "largely_agree", "intro", "intro2",
      en="Although well-managed competition can teach young people "
         "constructive responses, I largely agree that youth should "
         "be banned from sports competitions, because public ranking "
         "and winning and losing can cause emotional stress for many "
         "young people, while its benefits are available through "
         "non-competitive sport.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["public ranking and winning and losing",
             "emotional stress for many young people"])
    vi = ("Quan trọng hơn, thi đấu thể thao có thể gây căng thẳng cảm "
          "xúc cho nhiều người trẻ vì xếp hạng công khai đo kết quả "
          "của các em bằng thắng thua trước mặt người khác.")
    S("de102", "largely_agree", "body2", "b2s1",
      en="More importantly, sports competitions can cause emotional "
         "stress for many young people because public ranking "
         "measures their performance by winning and losing in front "
         "of others.",
      vi=vi, idea=f"Luận điểm chính: {vi}",
      words=["can cause emotional stress for many young people",
             "public ranking measures their performance"])
    vi = ("Lịch trình dày đặc và huấn luyện thù địch có thể làm căng "
          "thẳng đó nặng thêm, khiến một số trẻ lo âu, sợ thất bại "
          "hoặc không muốn tiếp tục vận động.")
    S("de102", "largely_agree", "body2", "b2s2",
      en="Intense schedules and hostile coaching can intensify that "
         "stress, making some children anxious, afraid of failure or "
         "unwilling to continue physical activity.",
      vi=vi, idea=f"Lý do trực tiếp: {vi}",
      words=["can intensify that stress", "afraid of failure"])
    vi = ("Tôi phần lớn ủng hộ cấm người trẻ tham gia thi đấu thể "
          "thao: các em vẫn đạt thể lực, tinh thần đồng đội và khả "
          "năng hồi phục qua thể thao không thi đấu, mà không chịu "
          "căng thẳng cảm xúc mà xếp hạng và thất bại công khai có thể "
          "gây ra cho nhiều người trẻ.")
    S("de102", "largely_agree", "conclusion", "conclusion",
      en="I largely support banning young people from sports "
         "competitions: they can still gain fitness, teamwork and "
         "resilience through non-competitive sport, without the "
         "emotional stress that ranking and public defeat can impose "
         "on many young people.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["without the emotional stress",
             "can impose on many young people"])

    # ---------------------------------------------------------- de128
    # Empirical overclaim hedged; displacement may offset.
    vi = ("Dù công nghệ mới cũng tạo cơ hội cho người phạm tội và có "
          "thể chuyển dịch hành vi phạm tội sang mục tiêu khác, tôi "
          "phần lớn đồng ý rằng tỷ lệ tội phạm có khả năng giảm nhìn "
          "chung, vì phòng ngừa và phát hiện ngày càng được tích hợp "
          "vào hệ thống thanh toán, phương tiện, tòa nhà và liên lạc "
          "hằng ngày, dù mức giảm phụ thuộc vào việc chuyển dịch bù "
          "đắp bao nhiêu phần lợi ích đó.")
    S("de128", "largely_agree", "intro", "intro2",
      en="Although new technology also creates opportunities for "
         "offenders and can displace offending to other targets, I "
         "largely agree that crime rates are likely to fall overall, "
         "because prevention and detection are increasingly built "
         "into everyday payment, vehicle, building and communication "
         "systems, although how far rates fall depends on how much "
         "displacement offsets those gains.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["likely to fall overall",
             "how much displacement offsets those gains"])
    vi = ("Tỷ lệ chung có khả năng giảm vì phát hiện và phòng ngừa "
          "ngày càng được tích hợp sẵn: nhiều hệ thống thanh toán, "
          "phương tiện hay tòa nhà mới đi kèm hồ sơ, khóa và cảnh báo, "
          "dù người phạm tội có thể chuyển sang mục tiêu ít được bảo "
          "vệ hơn hoặc môi trường số mới, và chuyển dịch đó có thể bù "
          "đắp một phần lợi ích.")
    S("de128", "largely_agree", "body2", "b2s1",
      en="The overall rate is likely to fall because detection and "
         "prevention are increasingly built in: many new payment "
         "systems, vehicles or buildings arrive with records, locks "
         "and alerts already installed, although offenders may shift "
         "to less protected targets or new digital settings, and "
         "that displacement may offset part of the gain.",
      vi=vi, idea=f"Luận điểm chính: {vi}",
      words=["likely to fall because detection and prevention",
             "displacement may offset part of the gain"])
    vi = ("Tôi phần lớn đồng ý rằng tỷ lệ tội phạm có khả năng giảm "
          "khi công nghệ giúp phòng ngừa và phá án dễ dàng hơn, vì "
          "phòng ngừa và phát hiện tích hợp lan trên nhiều hệ thống. "
          "Chuyển dịch và tội phạm số mới có thể bù đắp một phần mức "
          "giảm đó, nên kết quả chung vẫn không chắc chắn, nhưng cân "
          "bằng lợi ích nhiều khả năng nghiêng về giảm.")
    S("de128", "largely_agree", "conclusion", "conclusion",
      en="I largely agree that crime rates are likely to fall as "
         "technology makes preventing and solving crimes easier, "
         "because built-in prevention and detection spread across "
         "many systems. Displacement and new digital offending may "
         "offset part of that fall, so the overall outcome remains "
         "uncertain, but the balance of effects probably favours a "
         "decline.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["may offset part of that fall",
             "balance of effects probably favours a decline"])

    vi = ("Dù một số người coi mất đi một số loài nhất định là vấn đề "
          "môi trường chính, tôi cho rằng các áp lực môi trường rộng "
          "hơn như biến đổi khí hậu, ô nhiễm và phá hủy môi trường "
          "sống mới mang tính căn bản hơn, vì chúng tác động đồng "
          "thời tới nhiều loài và nhiều hệ thống của con người.")
    S("de96", "view_b_stronger", "intro", "intro2",
      en="Although some regard the loss of particular species as the "
         "main environmental problem, I believe broader environmental "
         "pressures such as climate change, pollution and habitat "
         "destruction are more fundamental, because they affect many "
         "species and human systems at the same time.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["main environmental problem",
             "broader environmental pressures"])
    vi = ("Lịch trình dày đặc và huấn luyện thù địch có thể khiến một "
          "số trẻ lo âu, sợ thất bại hoặc không muốn tiếp tục vận "
          "động.")
    S("de102", "largely_disagree", "body1", "b1s2",
      en="Intense schedules and hostile coaching can make some "
         "children anxious, afraid of failure or unwilling to "
         "continue physical activity.",
      vi=vi, idea=f"Lý do trực tiếp: {vi}",
      words=["hostile coaching can make some children anxious",
             "afraid of failure"])

    # --------------------------------------- corpus conditional verdicts
    # de39: positive verdict no longer conditional on a condition the
    # conclusion says is failing; displacement is a cost, not a gate.
    vi = ("Trang phục phương Tây phổ biến vì dễ tiếp cận và thực dụng. "
          "Xét tổng thể, tôi xem xu hướng này là tích cực vì nó mở "
          "rộng lựa chọn hằng ngày, dù sự chiếm ưu thế ngày càng tăng "
          "của nó khiến trang phục truyền thống bị đẩy sang một bên "
          "trong đời sống hằng ngày.")
    S("de39", "default", "intro", "intro2",
      en="Western clothing is popular because it is widely available "
         "and practical. On balance, I regard the trend as positive "
         "because it expands everyday choice, although its growing "
         "dominance is pushing traditional dress aside in daily life.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["regard the trend as positive because it expands",
             "pushing traditional dress aside"])
    vi = ("Xu hướng này nhìn chung tích cực vì trang phục phương Tây "
          "mở rộng lựa chọn hằng ngày. Cái giá là trang phục truyền "
          "thống, dù vẫn giữ vị trí tại các dịp văn hóa, ngày càng bị "
          "thay thế khỏi cách mặc thường ngày.")
    S("de39", "default", "body2", "b2s1",
      en="The trend is positive overall because Western clothing "
         "expands everyday choice. The cost is that traditional "
         "dress, while still keeping a place at cultural occasions, "
         "is increasingly displaced from ordinary daily wear.",
      vi=vi, idea=f"Luận điểm chính: {vi}",
      words=["positive overall because Western clothing expands",
             "increasingly displaced from ordinary daily wear"])
    # de42: mainly positive, care with records is a caution not a gate.
    vi = ("Hồ sơ số khiến việc nghiên cứu lịch sử gia đình dễ thực "
          "hiện hơn trước, và tôi xem xu hướng này là chủ yếu tích cực "
          "vì nó giúp họ hàng hiểu về quá khứ chung của mình.")
    S("de42", "default", "intro", "intro2",
      en="Digital records make family-history research easier to "
         "pursue than it used to be, and I see the trend as mainly "
         "positive because it helps relatives understand their "
         "shared past.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["mainly positive because it helps relatives"])
    vi = ("Xu hướng nhìn chung tích cực vì có thể tăng hiểu biết giữa "
          "các thế hệ. Hồ sơ chưa chắc chắn và phát hiện nhạy cảm cần "
          "được xử lý cẩn trọng, nhưng rủi ro đó không lớn hơn lợi ích "
          "kết nối đó.")
    S("de42", "default", "body2", "b2s1",
      en="The development is generally positive because it can "
         "strengthen understanding between generations. Uncertain "
         "records and sensitive discoveries need careful handling, "
         "but that risk does not outweigh the connecting benefit.",
      vi=vi, idea=f"Luận điểm chính: {vi}",
      words=["generally positive because it can strengthen",
             "does not outweigh the connecting benefit"])
    vi = ("Người ta tìm hiểu lịch sử gia đình vì dễ tiếp cận hồ sơ hơn "
          "và những khoảng trống trong ký ức gia đình cho họ điều đáng "
          "tìm hiểu. Tôi coi xu hướng chủ yếu tích cực vì việc tìm "
          "kiếm kết nối các thế hệ, dù thông tin bất định hoặc nhạy "
          "cảm cần được xử lý cẩn trọng.")
    S("de42", "default", "conclusion", "conclusion",
      en="People look into family history because records are easier "
         "to reach and because gaps in family memory give them "
         "something worth investigating. I regard the trend as mainly "
         "positive because the search connects generations, although "
         "uncertain or sensitive information needs careful handling.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["mainly positive because the search connects generations"])
    # de55: largely positive characteristic; ethics balance is the
    # typical case argued, unchecked ambition the admitted exception.
    vi = ("Tham vọng góp phần quan trọng vào thành công vì thúc đẩy nỗ "
          "lực bền bỉ và tạo động lực học từ thất bại. Đây là phẩm "
          "chất chủ yếu tích cực, vì theo đuổi mục tiêu thường đi cùng "
          "sự tôn trọng dành cho người khác.")
    S("de55", "default", "intro", "intro2",
      en="Ambition is a major contributor to success because it "
         "drives sustained effort and gives people a reason to learn "
         "from setbacks. It is a mainly positive characteristic, "
         "because pursuing goals usually goes together with respect "
         "for others.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["mainly positive characteristic",
             "usually goes together with respect for others"])
    vi = ("Tôi cho rằng tham vọng phần lớn là tích cực, vì nó thường "
          "được cân bằng với đạo đức, sự đồng cảm và sự tôn trọng "
          "người khác.")
    S("de55", "default", "body2", "b2s1",
      en="I believe ambition is largely positive, because it is "
         "usually balanced with ethics, empathy and respect for "
         "others.",
      vi=vi, idea=f"Luận điểm chính: {vi}",
      words=["largely positive, because it is usually balanced"])
    vi = ("Tham vọng rất quan trọng đối với thành công vì mục tiêu khó "
          "có thể định hướng nỗ lực và giúp con người kiên trì qua "
          "thất bại. Đây vẫn là phẩm chất chủ yếu tích cực, vì tiến bộ "
          "cá nhân thường đi cùng việc tôn trọng lợi ích và đóng góp "
          "của người khác.")
    S("de55", "default", "conclusion", "conclusion",
      en="Ambition matters greatly for success because demanding "
         "goals can give effort direction and help people persist "
         "through setbacks. It remains a mainly positive quality, "
         "because personal progress usually respects the interests "
         "and contributions of others.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["mainly positive quality",
             "usually respects the interests"])
    # de93: both verdicts unconditional, safeguards/retention as
    # mechanism and scale, not gates.
    vi = ("Đúng là các cơ sở dữ liệu lớn tạo ra rủi ro về quyền riêng "
          "tư, giám sát và an ninh mà cá nhân khó có thể kiểm soát. "
          "Tuy nhiên, tôi cho rằng lợi ích lớn hơn bất lợi, vì lưu "
          "trữ số giúp dịch vụ nhanh hơn, dễ xác minh hơn và sửa sai "
          "tốt hơn, với truy cập giới hạn ở nhân viên được cấp quyền "
          "và hồ sơ được giữ chính xác, cập nhật.")
    S("de93", "advantages_outweigh", "intro", "intro2",
      en="It is true that large databases create privacy, "
         "surveillance and security risks that individuals cannot "
         "easily control. However, I believe the advantages outweigh "
         "the disadvantages, because digital storage makes services "
         "faster, easier to verify and better able to correct "
         "errors, with access restricted to authorised staff and "
         "records kept accurate and current.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["advantages outweigh the disadvantages, because digital storage"])
    vi = ("Xét chung, lợi ích lớn hơn. Tính liền mạch và hồ sơ chung "
          "để sửa sai vượt qua rủi ro riêng tư và an ninh còn lại của "
          "việc giữ thông tin cá nhân trên máy tính, với truy cập "
          "được cấp quyền và hồ sơ chính xác, cập nhật là một phần của "
          "cách hệ thống vận hành.")
    S("de93", "advantages_outweigh", "conclusion", "conclusion",
      en="On balance, the advantages are greater. Continuity and a "
         "shared record for correcting errors outweigh the remaining "
         "privacy and security risks of holding personal information "
         "on computers, with authorised access and accurate, current "
         "records as part of how the system operates.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["advantages are greater",
             "as part of how the system operates"])
    vi = ("Lưu trữ thông tin cá nhân bằng kỹ thuật số có thể cải "
          "thiện tính liền mạch và giúp giải quyết sai sót, nhưng tôi "
          "cho rằng bất lợi lớn hơn những lợi ích đó, vì việc lưu giữ "
          "ở quy mô lớn tạo hồ sơ bị chép và quyết định mà cá nhân "
          "không thể phản biện, gây rủi ro riêng tư và an ninh lâu dài "
          "mà cá nhân không kiểm soát được.")
    S("de93", "disadvantages_outweigh", "intro", "intro2",
      en="Keeping personal information digitally can improve "
         "continuity and help resolve errors, but I believe the "
         "disadvantages outweigh those gains, because large-scale "
         "retention creates copied records and decisions a person "
         "cannot challenge, producing lasting privacy and security "
         "risks that individuals cannot control.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["disadvantages outweigh those gains, because large-scale retention"])
    vi = ("Xét chung, tôi coi bất lợi lớn hơn. Tiện lợi của tính liền "
          "mạch không bù được hậu quả lâu dài của hồ sơ bị chép hoặc "
          "quyết định mà cá nhân không thể phản biện, và những rủi ro "
          "đó xuất phát ngay từ việc giữ lượng lớn thông tin cá nhân "
          "trên máy tính.")
    S("de93", "disadvantages_outweigh", "conclusion", "conclusion",
      en="On balance, I consider the disadvantages greater. The "
         "convenience of continuity does not compensate for the "
         "lasting effects of a copied record or a decision a person "
         "cannot challenge, and those risks arise from holding large "
         "amounts of personal information on computers in the first "
         "place.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["disadvantages greater",
             "does not compensate for the lasting effects"])
    # de59 view_a conclusion: duplicate conditional verdict removed,
    # idea carries the whole conclusion.
    vi = ("Tôi coi robot là phần quan trọng của phát triển tương lai "
          "vì chúng có thể giảm tiếp xúc với nguy hiểm và giải phóng "
          "con người để xử lý các trường hợp ngoại lệ. Lợi ích đó "
          "biện minh cho việc dùng rộng hơn, với kế hoạch cho lao "
          "động bị thay thế và khả năng truy vết lỗi tự động là một "
          "phần của việc triển khai có trách nhiệm.")
    S("de59", "view_a_stronger", "conclusion", "conclusion",
      en="I consider robots an important part of future development "
         "because they can reduce exposure to danger and free people "
         "to deal with exceptions. Those gains justify wider use, "
         "with planning for displaced workers and traceable "
         "automated errors as part of responsible deployment.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["important part of future development",
             "as part of responsible deployment"])

    # ------------------------------------------ severed words cues
    W("de104", "benefit from specialist",
      "benefit from specialist knowledge")
    W("de75", "digital resources allow flexible",
      "digital resources allow flexible, task-specific practice")
    W("de29", "Actually transmitting a distinctive",
      "Actually transmitting a distinctive, carefully documented signal")
    W("de62", "reasonably share costs through affordable",
      "reasonably share costs through affordable, income-sensitive "
      "contributions")

    # ------------------------------------------ intro1 near-verbatim
    # Genuine paraphrases for every prompt matching cover>=0.70 and
    # copied run>=8, plus de2 (comparison restore).  All stances.
    INTRO1 = {
     "de2": ("It is debated whether painting, drawing and similar "
             "creative lessons matter as much for a young person's "
             "growth as the rest of the curriculum, and whether every "
             "secondary pupil should therefore have to take them.",
             "Có tranh luận về việc hội họa, vẽ và các giờ học sáng tạo "
             "tương tự có quan trọng đối với sự trưởng thành của người "
             "trẻ ngang phần còn lại của chương trình hay không, và "
             "do đó mọi học sinh trung học có phải học chúng hay không.",
             ["matter as much for a young person's growth",
              "every secondary pupil should therefore have to take them"]),
     "de4": ("Many hiring managers, it is said, value how well "
             "candidates deal with other people just as highly as the "
             "certificates they hold when judging who will do well at "
             "work.",
             "Nhiều nhà tuyển dụng, theo một ý kiến, đánh giá cao cách "
             "ứng viên giao tiếp với người khác ngang với chứng chỉ họ "
             "có khi xét ai sẽ làm tốt công việc.",
             ["value how well candidates deal with other people",
              "certificates they hold"]),
     "de5": ("Whether countries must act together to tackle the "
             "world's most pressing shared crises, or whether other "
             "routes can work, is disputed.",
             "Liệu các quốc gia có phải hành động cùng nhau để xử lý "
             "những khủng hoảng chung cấp bách nhất của thế giới, hay "
             "các cách khác cũng hiệu quả, vẫn gây tranh luận.",
             ["must act together", "most pressing shared crises"]),
     "de6": ("Because everyone needs somewhere to live, it is argued "
             "that the state ought to house, at no charge, those who "
             "cannot pay for a home themselves.",
             "Vì mọi người đều cần nơi ở, có ý kiến cho rằng nhà nước "
             "nên cấp nhà miễn phí cho những người không tự trả được "
             "chi phí nhà ở.",
             ["everyone needs somewhere to live",
              "house, at no charge"]),
     "de12": ("Critics contend that funding work on technology for "
              "exploring space cannot be defended while the same "
              "resources could do more good elsewhere.",
              "Người phê phán cho rằng việc tài trợ công nghệ khám phá "
              "không gian không thể biện minh được trong khi cùng nguồn "
              "lực đó có thể làm điều tốt hơn ở nơi khác.",
              ["funding work on technology for exploring space",
               "could do more good elsewhere"]),
     "de13": ("Banking, buying goods and keeping in touch now lead "
              "growing numbers of people to share private details "
              "about themselves on the internet.",
              "Ngân hàng, mua sắm và giữ liên lạc nay khiến ngày càng "
              "nhiều người chia sẻ thông tin riêng tư về bản thân trên "
              "mạng.",
              ["share private details about themselves",
               "on the internet"]),
     "de14": ("Moving images, some claim, teach us more about daily "
              "life in other societies than texts describing it do.",
              "Hình ảnh chuyển động, theo một số người, dạy ta nhiều "
              "hơn về đời sống hằng ngày ở các xã hội khác so với văn "
              "bản mô tả nó.",
              ["Moving images", "daily life in other societies"]),
     "de15": ("Because journeys by air over long distances burn "
              "enormous quantities of fuel and pollute, discouraging "
              "discretionary trips such as holidays is proposed in "
              "preference to curbing driving.",
              "Vì các chuyến bay đường dài đốt lượng nhiên liệu khổng "
              "lồ và gây ô nhiễm, việc không khuyến khích những chuyến "
              "đi tùy chọn như kỳ nghỉ được đề xuất thay cho hạn chế "
              "lái xe.",
              ["journeys by air over long distances",
               "discretionary trips such as holidays"]),
     "de20": ("Shoppers increasingly pick food brought in from abroad "
              "over produce grown nearby.",
              "Người mua sắm ngày càng chọn thực phẩm đưa từ nước ngoài "
              "về thay vì nông sản trồng gần nơi ở.",
              ["food brought in from abroad", "produce grown nearby"]),
     "de22": ("Urban residents in numerous nations nowadays tend to "
              "live on their own or with just a partner and children, "
              "instead of sharing a home with several generations of "
              "relatives.",
              "Cư dân đô thị ở nhiều nước ngày nay có xu hướng sống một "
              "mình hoặc chỉ với bạn đời và con cái, thay vì ở chung "
              "nhà với nhiều thế hệ họ hàng.",
              ["live on their own",
               "sharing a home with several generations of relatives"]),
     "de26": ("Narrowing the earnings divide between wealthy and poor "
              "citizens is presented as the surest route to a society "
              "whose members feel content.",
              "Thu hẹp khoảng cách thu nhập giữa công dân giàu và nghèo "
              "được trình bày như con đường chắc chắn nhất tới một xã "
              "hội mà thành viên cảm thấy hài lòng.",
              ["Narrowing the earnings divide",
               "members feel content"]),
     "de27": ("Big employers, it is suggested, ought to open sporting "
              "and social amenities to the neighbourhoods around them.",
              "Các nhà tuyển dụng lớn, theo đề xuất, nên mở tiện ích "
              "thể thao và sinh hoạt xã hội cho khu dân cư xung quanh.",
              ["Big employers", "open sporting and social amenities"]),
     "de28": ("Whether the curriculum should tilt towards "
              "certificates and job-related abilities that help pupils "
              "into careers, at the expense of conventional academic "
              "study, is disputed.",
              "Liệu chương trình học có nên nghiêng về chứng chỉ và kỹ "
              "năng liên quan đến việc làm giúp học sinh vào nghề, làm "
              "giảm học thuật truyền thống, vẫn gây tranh luận.",
              ["tilt towards certificates",
               "at the expense of conventional academic study"]),
     "de29": ("Transmitting signals towards possible intelligent "
              "beings elsewhere in the universe attracts some "
              "researchers, while others regard making contact as far "
              "too risky.",
              "Việc gửi tín hiệu tới những sinh vật thông minh có thể "
              "tồn tại ở nơi khác trong vũ trụ thu hút một số nhà "
              "nghiên cứu, trong khi người khác coi việc liên lạc là "
              "quá rủi ro.",
              ["Transmitting signals",
               "possible intelligent beings elsewhere in the universe"]),
     "de30": ("Home life shapes a young person powerfully, yet it is "
              "claimed that what happens beyond the family matters "
              "even more for how they turn out.",
              "Đời sống gia đình định hình người trẻ mạnh mẽ, nhưng có "
              "ý kiến cho rằng những gì diễn ra ngoài gia đình còn quan "
              "trọng hơn đối với việc họ trở thành người thế nào.",
              ["Home life shapes a young person powerfully",
               "what happens beyond the family"]),
     "de34": ("Fossil fuels still power many economies, even as a "
              "growing number turn to sources such as sunlight and "
              "moving air for energy.",
              "Nhiên liệu hóa thạch vẫn vận hành nhiều nền kinh tế, dù "
              "ngày càng nhiều nước chuyển sang các nguồn như ánh nắng "
              "và gió để lấy năng lượng.",
              ["Fossil fuels still power many economies",
               "sources such as sunlight and moving air"]),
     "de38": ("Playing games on portable screens, critics say, damages "
              "both the players themselves and the wider community.",
              "Chơi trò chơi trên màn hình cầm tay, theo người phê "
              "phán, gây hại cho cả người chơi lẫn cộng đồng rộng hơn.",
              ["Playing games on portable screens",
               "damages both the players themselves"]),
     "de46": ("It is claimed that a large share of people would sooner "
              "have no work at all than stay in employment they find "
              "unrewarding.",
              "Có ý kiến cho rằng phần lớn mọi người thà không có việc "
              "làm còn hơn ở lại công việc họ thấy không đáng làm.",
              ["sooner have no work at all",
               "employment they find unrewarding"]),
     "de53": ("Much of what researchers investigate nowadays, critics "
              "argue, squanders both time and funding.",
              "Phần lớn những gì nhà nghiên cứu tìm hiểu ngày nay, theo "
              "người phê phán, lãng phí cả thời gian lẫn kinh phí.",
              ["what researchers investigate nowadays",
               "squanders both time and funding"]),
     "de54": ("Turning parks and other open land over to plots where "
              "local people cultivate their own produce has both "
              "benefits and drawbacks.",
              "Việc chuyển công viên và đất trống khác thành khu đất "
              "nơi người dân địa phương tự trồng nông sản có cả lợi ích "
              "lẫn bất lợi.",
              ["Turning parks and other open land over to plots",
               "cultivate their own produce"]),
     "de56": ("To advance the country, it is proposed, the bulk of "
              "state education spending ought to go on science "
              "teaching instead of other areas of study.",
              "Để phát triển đất nước, theo đề xuất, phần lớn chi tiêu "
              "giáo dục của nhà nước nên dành cho dạy khoa học thay vì "
              "các lĩnh vực học khác.",
              ["bulk of state education spending",
               "science teaching instead of other areas of study"]),
     "de61": ("Annual classes in how to raise children, it is "
              "suggested, ought to be required of every mother and "
              "father so that home life stays harmonious.",
              "Các lớp học hằng năm về cách nuôi dạy con, theo đề xuất, "
              "nên bắt buộc với mọi cha mẹ để đời sống gia đình hài hòa.",
              ["Annual classes in how to raise children",
               "home life stays harmonious"]),
     "de62": ("Opinion divides over whether the state should fund "
              "schooling and university alike for everyone, or whether "
              "undergraduates ought to meet their own tuition costs.",
              "Ý kiến chia rẽ về việc nhà nước có nên tài trợ cả phổ "
              "thông lẫn đại học cho mọi người, hay sinh viên nên tự "
              "trả học phí của mình.",
              ["fund schooling and university alike",
               "meet their own tuition costs"]),
     "de63": ("Far tougher punishments for traffic offences are "
              "presented by some as the single most successful means "
              "of making roads safer.",
              "Hình phạt nghiêm khắc hơn nhiều cho vi phạm giao thông "
              "được một số người trình bày như cách thành công nhất để "
              "đường sá an toàn hơn.",
              ["Far tougher punishments for traffic offences",
               "making roads safer"]),
     "de64": ("Whether mothers and fathers ought to steer their "
              "children away from long hours of schoolwork towards "
              "more exercise and active play is disputed.",
              "Liệu cha mẹ có nên hướng con tránh những giờ học dài để "
              "vận động và chơi tích cực nhiều hơn vẫn gây tranh luận.",
              ["steer their children away from long hours of schoolwork",
               "more exercise and active play"]),
     "de69": ("Whether those at the top of a firm deserve pay far "
              "above what ordinary staff receive is disputed.",
              "Liệu những người ở vị trí cao nhất của một công ty có "
              "xứng đáng nhận lương cao hơn nhiều so với nhân viên "
              "thường vẫn gây tranh luận.",
              ["those at the top of a firm",
               "pay far above what ordinary staff receive"]),
     "de70": ("Every new father, it is argued, ought to have a legal "
              "right to leave from his job around the birth of his "
              "baby.",
              "Mọi ông bố mới, theo một ý kiến, nên có quyền hợp pháp "
              "nghỉ việc quanh thời gian con chào đời.",
              ["Every new father",
               "legal right to leave from his job"]),
     "de72": ("Work, some say, gives people a circle of friends as "
              "well as a wage, whereas others prefer to build their "
              "social lives away from colleagues.",
              "Công việc, theo một số người, cho ta một vòng bạn bè bên "
              "cạnh tiền lương, trong khi người khác thích xây dựng đời "
              "sống xã hội xa đồng nghiệp.",
              ["gives people a circle of friends as well as a wage",
               "build their social lives away from colleagues"]),
     "de73": ("Who should teach youngsters to recycle and cut down on "
              "waste, their teachers or their families, divides "
              "opinion.",
              "Ai nên dạy trẻ tái chế và giảm lãng phí, giáo viên hay "
              "gia đình, là điều gây chia rẽ ý kiến.",
              ["teach youngsters to recycle and cut down on waste",
               "their teachers or their families"]),
     "de74": ("Annual re-examination of everyone who drives is "
              "proposed as the surest way to cut danger on the roads.",
              "Việc kiểm tra lại hằng năm mọi người lái xe được đề xuất "
              "như cách chắc chắn nhất để giảm nguy hiểm trên đường.",
              ["Annual re-examination of everyone who drives",
               "cut danger on the roads"]),
     "de76": ("Whether the gains from English spreading worldwide "
              "will keep exceeding the losses it brings is disputed.",
              "Liệu lợi ích từ việc tiếng Anh lan rộng toàn cầu có tiếp "
              "tục vượt những mất mát nó mang lại vẫn gây tranh luận.",
              ["gains from English spreading worldwide",
               "keep exceeding the losses it brings"]),
     "de78": ("Pupils who show little natural flair for languages, it "
              "is argued, ought not to be compelled to learn one from "
              "another country.",
              "Học sinh ít thể hiện năng khiếu ngôn ngữ tự nhiên, theo "
              "một ý kiến, không nên bị ép học một ngôn ngữ của nước "
              "khác.",
              ["little natural flair for languages",
               "compelled to learn one from another country"]),
     "de82": ("Persuading households to settle in urban areas instead "
              "of outlying districts or rural ones is proposed as the "
              "answer to congestion and travel difficulties.",
              "Việc thuyết phục các hộ gia đình định cư ở khu đô thị "
              "thay vì vùng ven hay nông thôn được đề xuất như lời giải "
              "cho tắc nghẽn và khó khăn đi lại.",
              ["settle in urban areas instead of outlying districts",
               "answer to congestion and travel difficulties"]),
     "de83": ("Whether galleries and museums ought to favour exhibits "
              "about their own nation's past and traditions over "
              "material from abroad is disputed.",
              "Liệu phòng trưng bày và bảo tàng có nên ưu tiên hiện vật "
              "về quá khứ và truyền thống của chính đất nước mình hơn "
              "tư liệu từ nước ngoài vẫn gây tranh luận.",
              ["favour exhibits about their own nation's past",
               "material from abroad"]),
     "de85": ("Adapting to a warming climate, rather than trying to "
              "halt it, is proposed as the wiser course.",
              "Thích ứng với khí hậu đang ấm lên, thay vì cố ngăn chặn "
              "nó, được đề xuất như hướng đi khôn ngoan hơn.",
              ["Adapting to a warming climate",
               "rather than trying to halt it"]),
     "de88": ("Current affairs, some claim, bear no relation to "
              "ordinary existence, so following bulletins in print or "
              "on screen merely squanders time.",
              "Thời sự, theo một số người, không liên quan đến đời sống "
              "thường ngày, nên theo dõi bản tin trên báo hay màn hình "
              "chỉ lãng phí thời gian.",
              ["bear no relation to ordinary existence",
               "following bulletins in print or on screen"]),
     "de90": ("Whether, besides academic instruction, it falls to "
              "schools to instil proper conduct in their pupils is "
              "disputed.",
              "Liệu bên cạnh giảng dạy học thuật, nhà trường có trách "
              "nhiệm rèn cách ứng xử đúng đắn cho học sinh hay không "
              "vẫn gây tranh luận.",
              ["besides academic instruction",
               "instil proper conduct in their pupils"]),
     "de92": ("Heavy reliance on phones and computers to communicate, "
              "it is claimed, has damaged how well the young read and "
              "write.",
              "Việc phụ thuộc nhiều vào điện thoại và máy tính để giao "
              "tiếp, theo một ý kiến, đã làm hại khả năng đọc và viết "
              "của người trẻ.",
              ["Heavy reliance on phones and computers to communicate",
               "damaged how well the young read and write"]),
     "de95": ("Prohibiting every kind of advertising, it is argued, "
              "would leave society better off, since promotion serves "
              "no worthwhile end and may do harm.",
              "Việc cấm mọi loại quảng cáo, theo một ý kiến, sẽ khiến "
              "xã hội tốt hơn, vì quảng bá không phục vụ mục đích đáng "
              "giá nào và có thể gây hại.",
              ["Prohibiting every kind of advertising",
               "promotion serves no worthwhile end"]),
     "de98": ("Across numerous nations, home-grown dishes are giving "
              "way to fast food from abroad, a shift said to hurt both "
              "households and the wider community.",
              "Ở nhiều quốc gia, món ăn quê nhà đang nhường chỗ cho đồ "
              "ăn nhanh từ nước ngoài, một thay đổi được cho là gây hại "
              "cho cả hộ gia đình lẫn cộng đồng rộng hơn.",
              ["home-grown dishes are giving way to fast food from abroad",
               "hurt both households and the wider community"]),
     "de107": ("Shopping, employment and conversation can all happen "
               "through a screen nowadays, so a person could get by "
               "with no in-person encounters at all.",
               "Mua sắm, việc làm và trò chuyện nay đều có thể diễn ra "
               "qua màn hình, nên một người có thể sống mà không gặp gỡ "
               "trực tiếp chút nào.",
               ["can all happen through a screen nowadays",
                "no in-person encounters at all"]),
     "de117": ("Preventing younger people from legally operating cars "
               "or motorcycles until later in life is proposed as the "
               "surest way to cut road danger.",
               "Việc ngăn người trẻ hợp pháp điều khiển ô tô hay xe máy "
               "cho tới khi lớn tuổi hơn được đề xuất như cách chắc "
               "chắn nhất để giảm nguy hiểm đường bộ.",
               ["legally operating cars or motorcycles until later in life",
                "cut road danger"]),
     "de120": ("Because a degree chiefly rewards the graduate "
               "personally rather than the wider community, "
               "undergraduates ought to meet the entire expense "
               "themselves.",
               "Vì tấm bằng chủ yếu mang lại lợi ích cho chính người "
               "tốt nghiệp hơn là cộng đồng rộng hơn, sinh viên nên tự "
               "trả toàn bộ chi phí.",
               ["degree chiefly rewards the graduate personally",
                "meet the entire expense themselves"]),
     "de121": ("Printed texts bore pupils, it is claimed, and screens "
               "of various kinds can teach them instead, so lessons "
               "built around books ought to end.",
               "Sách in làm học sinh chán, theo một ý kiến, và các màn "
               "hình đủ loại có thể dạy thay, nên bài học xây quanh sách "
               "nên chấm dứt.",
               ["Printed texts bore pupils",
                "lessons built around books ought to end"]),
     "de124": ("Cycling as a means of getting around has become less "
               "common than it once was, with many former riders now "
               "choosing cars or buses for everyday journeys.",
               "Đi xe đạp như phương tiện di chuyển đã trở nên ít phổ "
               "biến hơn trước, khi nhiều người từng đi xe đạp nay chọn "
               "ô tô hoặc xe buýt cho những chuyến đi hằng ngày.",
               ["many former riders now choosing cars or buses",
                "for everyday journeys"]),
     "de126": ("Ordinary citizens, it is claimed, are powerless over "
               "environmental damage, which only the state and big "
               "business can genuinely tackle.",
               "Công dân thường, theo một ý kiến, bất lực trước thiệt "
               "hại môi trường, điều chỉ nhà nước và doanh nghiệp lớn "
               "mới thực sự xử lý được.",
               ["Ordinary citizens", "powerless over environmental damage"]),
     "de132": ("Expanding the economy is, for some, the sole route out "
               "of hunger and destitution, while for others that same "
               "expansion wrecks nature and ought to cease.",
               "Mở rộng kinh tế, với một số người, là con đường duy "
               "nhất thoát khỏi đói và nghèo cùng cực, trong khi với "
               "người khác chính sự mở rộng đó phá hủy thiên nhiên và "
               "nên chấm dứt.",
               ["sole route out of hunger and destitution",
                "expansion wrecks nature and ought to cease"]),
     "de142": ("Whether giving should stay within a donor's own "
               "borders or follow the greatest need wherever it arises "
               "divides opinion.",
               "Liệu việc cho đi nên ở trong biên giới nước của người "
               "tặng hay theo nhu cầu lớn nhất bất kể nơi phát sinh gây "
               "chia rẽ ý kiến.",
               ["giving should stay within a donor's own borders",
                "follow the greatest need wherever it arises"]),
     "de146": ("Funding a hunt for living things beyond Earth "
               "attracts some, while others call it squandering "
               "resources amid pressing troubles at home.",
               "Việc tài trợ tìm kiếm sinh vật sống ngoài Trái Đất thu "
               "hút một số người, trong khi người khác gọi đó là lãng "
               "phí nguồn lực giữa những rắc rối cấp bách ở quê nhà.",
               ["Funding a hunt for living things beyond Earth",
                "squandering resources amid pressing troubles at home"]),
     "de150": ("Whether the young ought to keep to inherited customs "
               "or be left to act as they themselves choose divides "
               "opinion.",
               "Liệu người trẻ nên giữ phong tục được thừa hưởng hay "
               "được tự hành xử theo lựa chọn của mình gây chia rẽ ý "
               "kiến.",
               ["keep to inherited customs",
                "left to act as they themselves choose"]),
     "de155": ("Whether the state ought to pay for monumental works "
               "of art in shared spaces, statues among them, is "
               "disputed.",
               "Liệu nhà nước có nên trả tiền cho các tác phẩm nghệ "
               "thuật hoành tráng ở không gian chung, trong đó có tượng, "
               "vẫn gây tranh luận.",
               ["monumental works of art in shared spaces",
                "statues among them"]),
    }
    for de, (en, vi, words) in INTRO1.items():
        for st in D[de]["stances"]:
            S(de, st, "intro", "intro1", en=en, vi=vi,
              idea=f"Diễn đạt lại đề: {vi}", words=words)


def main():
    before = guards()
    exacts()
    en_paths = {p for p, f in changes if f == "en"}
    by_path = {p: r for p, st, sec, rt, slot, r in records()}
    for path in sorted(en_paths):
        rec = by_path[path]
        for cue in rec["words"]:
            if cue.lower() not in rec["en"].lower():
                warnings.append(f"words not in EN {path}: {cue}")
        new = _r25.make_structure25(rec["en"])
        new, _kinds = _r25.repair_structure(rec["en"], new)
        if new != rec.get("structure"):
            rec["structure"] = new
            changes.append((path, "structure"))
            counts["changed_structure"] += 1
        if "[nội dung]" not in new and "[" not in new:
            warnings.append(f"structure no placeholder {path}")
    for path, field in changes:
        if field == "words" and path in by_path:
            rec = by_path[path]
            for cue in rec["words"]:
                if cue.lower() not in rec["en"].lower():
                    warnings.append(f"words not in EN {path}: {cue}")
    # Integrator structure overrides: the regenerated frame masked
    # a subject pronoun-noun (people/children) or a participle
    # (grown), which check.js structureCollapse rightly flags;
    # unmask that token, keep the other content blanks.
    # Keyed by exact EN (de90 b1s1 differs by stance).
    STRUCTURE_OVERRIDE = {
        "Many hiring managers, it is said, value how well "
        "candidates deal with other people just as highly as "
        "the certificates they hold when judging who will do "
        "well at work.":
            "Many hiring managers, it is said, value how "
            "[nội dung] candidates deal with other people just "
            "as highly as the certificates they hold when "
            "judging who will do well at work.",
        "Shoppers increasingly pick food brought in from "
        "abroad over produce grown nearby.":
            "Shoppers increasingly pick [nội dung] brought in "
            "from [nội dung] over produce grown nearby.",
        "It is claimed that a large share of people would "
        "sooner have no work at all than stay in employment "
        "they find unrewarding.":
            "It is claimed that a [nội dung] share of people "
            "would sooner have no work at all than stay in "
            "employment they find unrewarding.",
        "Admittedly, schools teach and maintain classroom "
        "conduct so that children can learn together, but "
        "the main responsibility for good behaviour generally "
        "lies with families.":
            "Admittedly, schools teach and maintain [nội dung] "
            "conduct so that children can learn together, but "
            "the main [nội dung] for [nội dung] generally lies "
            "with families.",
        # Restore: an earlier integrator override keyed by slot
        # wrongly stamped the largely_disagree frame here.
        "Admittedly, schools should not replace parental "
        "responsibility because families establish core "
        "values and behaviour long before formal schooling.":
            "Admittedly, schools should not replace parental "
            "[nội dung] because families establish [nội dung] "
            "values and [nội dung] before formal schooling.",
    }
    for path, st, sec, rt, slot, rec in records():
        want = STRUCTURE_OVERRIDE.get(rec.get("en"))
        if want and rec.get("structure") != want:
            rec["structure"] = want
            changes.append((path, "structure"))
            counts["changed_structure"] += 1
    after = guards()
    if not DRY:
        for fn in FILES:
            out = json.dumps(DATA[fn], ensure_ascii=False,
                             indent=2) + "\n"
            if (ROOT / fn).read_text(encoding="utf-8") != out:
                (ROOT / fn).write_text(out, encoding="utf-8")
                counts[f"file_written_{fn}"] += 1
    print("guards before:", before)
    print("guards after: ", after)
    print("counts:", dict(sorted(counts.items())))
    by_field = collections.Counter(
        f.split(":")[0] for _, f in changes)
    print(f"slots changed: {len(changes)} {dict(by_field)}")
    for path, field in changes:
        print(f"  {field}: {path}")
    for w in warnings:
        print("WARNING:", w)


if __name__ == "__main__":
    main()
