#!/usr/bin/env python3
"""Round-29 SOURCE-2026 fixes.

Owns ONLY 2026.json + handwriting.json (+ this script).  No overlay
(academic-v2.json), JS, check.js, docs/reports, commit/push/merge/
deploy: the integrator syncs overlay slots and the report from the
EN/VI/idea/title/label/words/structure paths printed here.
IDs/slot names preserved.

Fixes: de138 integrated body2 alternative tail was an exact duplicate
of the primary route (geography/drought) -- rewritten as a distinct
route (mathematics/percentage-change report) incl. route label;
corpus scan for duplicate routes (primary vs alternative tail
sentences, exact and near-duplicate) found de138 as the only exact
duplicate pair (next-highest mean tail similarity 0.36);
de63 speed-calming -> traffic-calming measures in the alternative
head of BOTH stances; corpus scan of Tab-1 forbidden collocations
(pitfalls naming a wrong/unnatural collocation: enhance corporate
social responsibility, speed-calming infrastructure, media reward
English more strongly, economic opportunities are applied fairly,
cycling use, social networking platforms algorithms, mass transit)
against every 2026 sentence found only de63 speed-calming (x2) and
de76 media reward English (x2, both stances, rewritten to give
English greater prominence, incl. route labels); minors: de40 VI
faithfulness (intro1 all stances added 'chu yeu' / wrong subject,
integrated intro2 public minimum income, view_b intro2 dropped the
because-clause, view_b conclusion added qualifiers), de115
alternative b2s2 either/or 'or' weakened the mainly-positive verdict
to one benefit -- rewritten conjunctive (both benefits), de74
largely_agree body2 head 'best safeguard' narrowed the prompt's best
way to make road transport safer (+ intro1/conclusion VI, conclusion
overclaim), de31 unnamed 'critics' in view_a intro2, tautological
supporters head and double-attributed opponents head, integrated
conclusion 'security roles/uncompromised' scope, de104 conclusions
(integrated had no explicit government allocation, view_a narrowed
to additional spending, view_b 'I give' + truncated idea).
handwriting.json scanned: no forbidden collocation / duplicate /
named minor present, unchanged.

EN-changed slots get words cues inside the new EN and a regenerated
structure frame (round25 machinery, read-only import).  Idempotent:
set-by-slot / exact replacement; run twice, second run 0 changes.
"""
import collections
import difflib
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


# ---------------------------------------------------------------- guards
FORBIDDEN = [
    ("enhance_csr", r"enhance corporate social responsibility"),
    ("speed_calming", r"speed-calming"),
    ("media_reward_english", r"media reward English"),
    ("opportunities_applied", r"economic opportunities are applied"),
    ("cycling_use", r"\bcycling use\b"),
    ("platforms_algorithms", r"social networking platforms algorithms"),
    ("mass_transit", r"\bmass transit\b"),
    ("departing_shift", r"departing shift"),
    ("production_spread", r"\bproduction spread\b"),
    ("bodily_exercise", r"bodily exercise"),
]


def _dup_routes():
    """(exact duplicate tail pairs, max mean tail similarity)."""
    exact, best = 0, 0.0
    for dv in D.values():
        for sv in dv["stances"].values():
            for sec in ("body1", "body2"):
                routes = list(sv.get(sec, {}).items())
                for i in range(len(routes)):
                    for j in range(i + 1, len(routes)):
                        t1 = [r["en"] for k, r in routes[i][1].items()
                              if "six" in k]
                        t2 = [r["en"] for k, r in routes[j][1].items()
                              if "six" in k]
                        if not t1 or not t2:
                            continue
                        if sorted(t1) == sorted(t2):
                            exact += 1
                        sims = [max(difflib.SequenceMatcher(
                            None, a.lower().split(),
                            b.lower().split()).ratio() for b in t2)
                            for a in t1]
                        best = max(best, sum(sims) / len(sims))
    return exact, round(best, 3)


def guards():
    exact, best = _dup_routes()
    g = {"duplicate_route_tail_pairs_exact": exact,
         "duplicate_route_max_mean_tail_similarity": best}
    for name, pat in FORBIDDEN:
        g[f"forbidden_{name}"] = sum(
            1 for _, _, _, _, _, r in records()
            if re.search(pat, r["en"], re.I))
    pats = [
        ("de40_vi_chu_yeu_tai_tro", "de40", None,
         r"tuổi nghỉ hưu nên được tài trợ chủ yếu"),
        ("de115_alt_or", "de115", None,
         r"support local businesses through their spending or "
         r"develop"),
        ("de74_best_safeguard", "de74", None, r"is the best safeguard"),
        ("de31_unnamed_critics", "de31", None,
         r"and critics worry|Critics of equal access to physically"),
        ("de31_tautology_head", "de31", None,
         r"argue that women should have equal access to police and "
         r"military roles when"),
        ("de104_conclusion_minor", "de104", None,
         r"I give the larger share|share of additional public "
         r"spending|Community venues need enough funding"),
    ]
    for name, de, st, pat in pats:
        g[name] = sum(
            1 for _, s, _, _, _, r in records(de)
            if (not st or s == st)
            and re.search(pat, " ".join([r["en"], r["vi"], r["idea"]])))
    # de40 view_b intro2 VI must carry the because-clause
    vi = D["de40"]["stances"]["view_b_stronger"]["intro"]["intro2"]["vi"]
    g["de40_view_b_intro2_vi_missing_reason"] = int(
        "mức sống" not in vi)
    return g


def exacts():
    # --------------------------------------------------------- de138
    # integrated body2 alternative: distinct route, not geography/
    # drought again.  Heads b2s1/b2s2 (integrate into existing
    # lessons; select reports fitting concepts taught) unchanged.
    vi = ("Giáo viên toán có thể dùng bản tin cho rằng giá cả ở "
          "nước ngoài đã tăng mạnh trong bài học sẵn có về thay "
          "đổi phần trăm.")
    S("de138", "integrated", "body2", "b2_six_a_branch", routes=ALT,
      en="A mathematics teacher can use a report claiming that "
         "prices abroad have risen sharply during an existing unit "
         "on percentage change.",
      vi=vi, idea=f"Lý do bổ sung: {vi} (ý chính)",
      words=["prices abroad have risen sharply", "percentage change"])
    vi = ("Học sinh có thể đối chiếu số liệu trong bản tin với giá "
          "ban đầu và xác định khoảng thời gian mà mức tăng được đo.")
    S("de138", "integrated", "body2", "b2_six_a_detail", routes=ALT,
      en="Pupils can check the figures in the report against the "
         "starting price and identify the period over which the "
         "increase was measured.",
      vi=vi, idea=f"Cụ thể hóa: {vi} (ý chính)",
      words=["check the figures",
             "period over which the increase was measured"])
    vi = ("Cùng một bản tin vì thế củng cố kỹ năng tính toán cốt "
          "lõi, đồng thời dạy học sinh không chấp nhận con số trên "
          "tiêu đề mà không hỏi cách nó được tính.")
    S("de138", "integrated", "body2", "b2_six_a_result", routes=ALT,
      en="The same report therefore reinforces a core numeracy "
         "skill while teaching pupils not to accept a headline "
         "figure without asking how it was calculated.",
      vi=vi, idea=f"Hệ quả: {vi} (ý chính)",
      words=["reinforces a core numeracy skill", "headline figure"])
    label("de138", "integrated", "body2", "alternative",
          "Thay thế — giáo viên toán dùng bản tin giá cả nước ngoài "
          "trong bài sẵn có về thay đổi phần trăm")

    # ---------------------------------------------------------- de63
    # speed-calming -> traffic-calming measures, alternative head
    # in both stances (body2 largely_disagree / body1 largely_agree).
    vi = ("Nút giao an toàn hơn, các biện pháp làm chậm dòng xe, "
          "đào tạo lái xe và giao thông công cộng đáng tin cậy có "
          "thể ngăn tình huống rủi ro trước khi vi phạm xảy ra.")
    for st, sec, slot in (("largely_disagree", "body2", "b2s2"),
                          ("largely_agree", "body1", "b1s2")):
        S("de63", st, sec, slot, routes=EALT,
          en="Safer junctions, traffic-calming measures, driver "
             "training and reliable public transport can prevent "
             "risky situations before an offence occurs.",
          vi=vi, idea=f"Lý do trực tiếp: {vi}",
          words=["traffic-calming measures",
                 "prevent risky situations"])

    # ---------------------------------------------------------- de76
    # Tab-1 forbidden collocation found by corpus scan: media
    # reward English (both stances, alternative branch + label).
    vi = ("Một ngôn ngữ thiểu số cũng có thể mất vị thế khi trường "
          "học và truyền thông dành vị thế lớn hơn cho tiếng Anh "
          "trong khi ít có tài liệu bằng ngôn ngữ địa phương.")
    for st, sec, slot in (("largely_agree", "body1", "b1_six_a_branch"),
                          ("largely_disagree", "body2",
                           "b2_six_a_branch")):
        S("de76", st, sec, slot, routes=EALT,
          en="A minority language may also lose ground when "
             "schooling and the media give English greater "
             "prominence while offering few materials in the local "
             "language.",
          vi=vi,
          words=["minority language",
                 "give English greater prominence",
                 "few materials in the local language"])
        label("de76", st, sec, "editorial_2026_alternative",
              "Thay thế — ngôn ngữ thiểu số mất vị thế khi trường "
              "học và truyền thông dành vị thế lớn hơn cho tiếng Anh")

    # ----------------------------------------------------- minor de40
    vi = ("Mọi người có quan điểm khác nhau về việc chính phủ có "
          "nên hỗ trợ tài chính cho người nghỉ hưu hay cá nhân nên "
          "tự tiết kiệm cho tuổi hưu của mình.")
    for st in D["de40"]["stances"]:
        S("de40", st, "intro", "intro1", vi=vi,
          idea=f"Diễn đạt lại đề: {vi} (ý chính)")
    vi = ("Một hệ thống bền vững nên bảo đảm mức thu nhập tối "
          "thiểu từ nhà nước, đồng thời kỳ vọng những người có khả "
          "năng bổ sung khoản hỗ trợ đó bằng tiết kiệm cá nhân hoặc "
          "tiết kiệm qua nơi làm việc.")
    S("de40", "integrated", "intro", "intro2", vi=vi,
      idea=f"Lập trường của bài: {vi}")
    vi = ("Dù hỗ trợ của nhà nước dành cho người nghỉ hưu cần bảo "
          "đảm các nhu cầu thiết yếu, tôi cho rằng cá nhân nên tự "
          "tiết kiệm cho tuổi hưu của mình, vì họ biết mức sống "
          "mình mong muốn và có thể lên kế hoạch cho mức sống đó "
          "trong thời gian làm việc.")
    S("de40", "view_b_stronger", "intro", "intro2", vi=vi,
      idea=f"Lập trường của bài: {vi}")
    vi = ("Lương hưu công vẫn cần thiết để bảo đảm an sinh cơ "
          "bản, nhưng cá nhân nên tự tiết kiệm cho tuổi hưu trong "
          "thời gian làm việc để duy trì mức sống mình mong muốn.")
    S("de40", "view_b_stronger", "conclusion", "conclusion", vi=vi,
      idea=f"Khép lập luận: {vi}")

    # ---------------------------------------------------- minor de115
    S("de115", "default", "body2", "b2s2", routes=EALT,
      en="On such visits, visitor spending can support local "
         "businesses while direct encounters with residents deepen "
         "visitors' understanding of the society they are visiting.",
      vi="Trong những chuyến đi như vậy, chi tiêu của khách có "
         "thể hỗ trợ doanh nghiệp địa phương, đồng thời tiếp xúc "
         "trực tiếp với cư dân giúp khách hiểu sâu hơn về xã hội "
         "họ đến thăm.",
      idea="Chi tiêu hỗ trợ doanh nghiệp địa phương và tiếp xúc "
           "trực tiếp giúp hiểu xã hội đến thăm",
      words=["support local businesses",
             "direct encounters with residents"])

    # ----------------------------------------------------- minor de74
    vi = ("Một số người cho rằng việc yêu cầu người lái làm bài "
          "kiểm tra lái xe mỗi năm là cách tốt nhất để giao thông "
          "đường bộ an toàn hơn.")
    for st in D["de74"]["stances"]:
        S("de74", st, "intro", "intro1", vi=vi,
          idea=f"Diễn đạt lại đề: {vi} (ý chính)")
    vi = ("Kiểm tra hằng năm mọi người lái là cách tốt nhất để "
          "giao thông đường bộ an toàn hơn vì kiểm tra định kỳ có "
          "thể phát hiện người lái suy giảm kiến thức, thị lực hoặc "
          "kỹ năng thực hành và làm mới nhận thức về quy tắc giao "
          "thông đang thay đổi.")
    S("de74", "largely_agree", "body2", "b2s1",
      en="Annual testing of every driver is the best way to make "
         "road transport safer because periodic testing can "
         "identify drivers whose knowledge, eyesight or practical "
         "skills have deteriorated and can refresh awareness of "
         "changing road rules.",
      vi=vi, idea=f"Luận điểm chính: {vi}",
      words=["best way to make road transport safer",
             "changing road rules"])
    vi = ("Tôi phần lớn không đồng ý rằng kiểm tra mọi người mỗi "
          "năm là biện pháp an toàn đường bộ tốt nhất. Kiểm tra "
          "thường xuyên có thể phát hiện năng lực suy giảm, nhưng "
          "đánh giá có trọng điểm và các biện pháp xử lý hành vi "
          "nguy hiểm giữa các kỳ kiểm tra sử dụng nguồn lực hạn "
          "chế hiệu quả hơn.")
    S("de74", "largely_disagree", "conclusion", "conclusion", vi=vi,
      idea=f"Khép lập luận: {vi}")
    vi = ("Tôi phần lớn đồng ý rằng yêu cầu làm bài kiểm tra lái "
          "xe mỗi năm là cách tốt nhất để giao thông đường bộ an "
          "toàn hơn, vì kiểm tra thường xuyên có thể phát hiện "
          "năng lực suy giảm mà nếu không có thể không được nhận "
          "ra. Các biện pháp khác vẫn cần thiết đối với vi phạm cố "
          "ý và nguy hiểm từ chính con đường.")
    S("de74", "largely_agree", "conclusion", "conclusion",
      en="I largely agree that requiring a driving test every year "
         "is the best way to make road transport safer, because "
         "regular testing can identify deteriorating competence "
         "that might otherwise go unnoticed. Other measures are "
         "still needed for deliberate violations and hazards in "
         "the road itself.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["make road transport safer",
             "identify deteriorating competence"])

    # ----------------------------------------------------- minor de31
    vi = ("Mặc dù một số vị trí đòi hỏi thể lực rất cao, và những "
          "người phản đối tiếp cận bình đẳng lo ngại rằng khác biệt "
          "sinh học trung bình có thể ảnh hưởng đến hiệu quả tác "
          "nghiệp, tôi tin rằng phụ nữ nên có quyền tiếp cận bình "
          "đẳng với các vị trí cảnh sát và quân đội, vì nhiều nhiệm "
          "vụ phụ thuộc vào khả năng phán đoán, kỷ luật và kỹ năng "
          "chuyên môn hơn là sức mạnh tối đa, và cùng một tiêu "
          "chuẩn theo từng nhiệm vụ có thể được áp dụng công bằng "
          "cho mọi ứng viên.")
    S("de31", "view_a_stronger", "intro", "intro2",
      en="Although some roles impose extreme physical demands, and "
         "opponents of equal access worry that average biological "
         "differences may affect operational performance, I believe "
         "women should have equal access to police and military "
         "roles, because many duties depend on judgement, "
         "discipline and technical skill rather than maximum "
         "strength, and the same job-specific standards can be "
         "applied fairly to every applicant.",
      vi=vi, idea=f"Lập trường của bài: {vi}",
      words=["roles impose extreme physical demands",
             "affect operational performance"])
    vi = ("Người ủng hộ tiếp cận bình đẳng với các vị trí cảnh sát "
          "và quân đội cho rằng cơ hội tiếp cận nên phụ thuộc vào "
          "việc đáp ứng cùng tiêu chuẩn của từng nhiệm vụ, không "
          "phụ thuộc vào giới tính của ứng viên.")
    for st, sec in (("integrated", "body1"),
                    ("view_b_stronger", "body1")):
        S("de31", st, sec, "b1s1",
          en="Supporters of equal access to police and military "
             "roles argue that access should depend on meeting the "
             "same job-specific standards, not on an applicant's sex.",
          vi=vi, idea=f"Quan điểm thứ nhất: {vi}",
          words=["Supporters of equal access to police and "
                 "military roles", "same job-specific standards"])
    vi = ("Người phản đối tiếp cận bình đẳng với các vai trò đòi "
          "hỏi thể lực cao cho rằng một số vai trò đặt ra yêu cầu "
          "thể chất cực đoan và khác biệt sinh học trung bình có "
          "thể ảnh hưởng đến hiệu quả tác nghiệp.")
    for st, sec, slot in (("integrated", "body2", "b2s1"),
                          ("view_a_stronger", "body1", "b1s1")):
        S("de31", st, sec, slot,
          en="Opponents of equal access to physically demanding "
             "roles argue that some roles impose extreme physical "
             "demands and that average biological differences may "
             "affect operational performance.",
          vi=vi, idea=f"Quan điểm thứ hai: {vi}",
          words=["roles impose extreme physical demands",
                 "Opponents of equal access to physically "
                 "demanding roles"])
    vi = ("Nhìn chung, các vị trí cảnh sát và quân đội nên mở cho "
          "mọi ứng viên đáp ứng đầy đủ tiêu chuẩn của từng nhiệm "
          "vụ, với tiêu chí quyết định là năng lực cá nhân chứ "
          "không phải giới tính.")
    S("de31", "integrated", "conclusion", "conclusion",
      en="Overall, police and military roles should be open to any "
         "applicant who meets the full job-specific standards, "
         "making individual capability rather than gender the "
         "decisive test.",
      vi=vi, idea=f"Khép lập luận: {vi}",
      words=["making individual capability rather than gender",
             "applicant who meets the full job-specific standards"])

    # ---------------------------------------------------- minor de104
    vi = ("Vì vậy, chính phủ nên cấp đủ kinh phí cho các cơ sở "
          "cộng đồng để duy trì khả năng sử dụng thường xuyên, vì "
          "lợi ích sức khỏe của chúng đến với nhiều người hơn, "
          "đồng thời đầu tư vào các cơ sở dùng chung cho vận động "
          "viên thành tích cao đáp ứng nhu cầu chuyên biệt mà các "
          "câu lạc bộ không tự đáp ứng được. Phần chi bổ sung nên "
          "đi tới nơi gỡ bỏ rào cản nghiêm trọng nhất còn lại.")
    S("de104", "integrated", "conclusion", "conclusion",
      en="Governments should therefore fund community venues well "
         "enough to maintain everyday access, because their health "
         "benefits reach far more people, while also investing in "
         "shared elite facilities that meet specialist needs clubs "
         "cannot meet on their own. Any further spending should go "
         "where it removes the most serious remaining barrier.",
      vi=vi, idea=f"Kết tích hợp: {vi}",
      words=["maintain everyday access", "shared elite facilities",
             "most serious remaining barrier"])
    vi = ("Tóm lại, phần lớn hơn của ngân sách công nên dành cho "
          "cơ sở đỉnh cao dùng chung, nơi thiết bị chuyên biệt và "
          "hỗ trợ chuyên môn tạo năng lực mà cơ sở thông thường "
          "không có. Cơ sở cộng đồng nên được duy trì, nhưng không "
          "nên được ưu tiên hơn cơ sở chuyên biệt mà thành tích "
          "quốc tế phụ thuộc vào.")
    S("de104", "view_a_stronger", "conclusion", "conclusion",
      en="In conclusion, the larger share of public spending "
         "should go to shared elite facilities, where specialist "
         "equipment and expert support provide capabilities that "
         "ordinary venues cannot. Community facilities should be "
         "maintained, but they should not take priority over the "
         "specialist provision on which international performance "
         "depends.",
      vi=vi, idea=f"Kết A: {vi}")
    vi = ("Chính phủ nên dành phần ngân sách công lớn hơn cho cơ "
          "sở cộng đồng vì chúng gỡ rào cản tập luyện thường xuyên "
          "cho nhóm rộng hơn nhiều. Cơ sở chuyên biệt đáng được hỗ "
          "trợ một phần khi vài chương trình có thể dùng chung và "
          "kiến thức của chúng có thể tới được các câu lạc bộ địa "
          "phương.")
    S("de104", "view_b_stronger", "conclusion", "conclusion",
      en="Governments should give the larger share of public funds "
         "to community facilities because they can remove barriers "
         "to regular activity for a much wider group. Specialist "
         "facilities deserve some support where several programmes "
         "can share them and their knowledge can reach local clubs.",
      vi=vi, idea=f"Kết B: {vi}")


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
