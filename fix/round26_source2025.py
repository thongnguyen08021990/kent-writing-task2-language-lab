#!/usr/bin/env python3
"""Round-26 SOURCE-2025 fixes (round20A/E blocking exacts + corpus
signatures).  Owns ONLY 2025.json (+ this script).  Does not touch
academic-v2.json / language-lab.js / index.html / check.js / docs
and does not commit: the integrator syncs overlay slots from these
source edits.  Prints EN/VI/title/label slots changed (for that
sync), idea/words/structure counts, and detector counts
before/after.

Titles: de76 b1s2 list -> Cu the hoa (all routes); the 36 slash
'Co che / ly do bo sung' slots in de106-de115 retitled one by one
by actual function in the chain (Co che only where a mechanism is
really stated); de100 b1s3 second cause -> Ly do bo sung; de9
largely_agree b1s3 policy -> He qua (existing vocab); de11
disagree b1s4 unique 'Quan diem doi lap' -> Luan diem bo sung;
de112 largely_disagree b2s4 He qua -> Ly do bo sung and b2s5
example (which supported body1) rewritten to support body2's
fund-actual-costs point.

Stance/scope: de56 largely_disagree b1s4 dangling 'exceptions
above' removed, b1s1 prioritising -> only-for-science scope;
de84 completely_agree intro2/conclusion add 'all students',
b2s1 VI adds 'cho moi hoc sinh'; de22 view_b/integrated body1
development broadened from serious-violent-only to every
lawbreaker (serious violence kept as a subset, labels synced);
de90 default b2s1 'critics argue' -> author voice; de11 disagree
b1s2/b1s4 author rebuttal separated from the supporters' claim
into its own sentence.

EN/VI: often -> thuong restored in the 3 unique contents /
11 physical slots where VI lacked it (de73, de61, de70); de85
severely/most restored in VI.

Alt routes: de35 largely_agree body2 b2s2 orphan emissions
rewritten to support the information/control topic (all routes
sharing that s1/s2); de1 alternative chain (view_b body2, plus
the identical view_a body1 corpus copy) rewritten so s2/s3/s4/
example connect through lesson time; de94 'Hoc phi' -> 'Phi
tham gia' in VI/idea/label (all corpus copies) and idea b1s2
Fees list restored.

EN-changed slots get a regenerated structure frame via the
round-25 generator and explicit words cues.  Idempotent: every
edit is set-by-slot / exact-string; run twice, hashes stable.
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
_spec.loader.exec_module(_r25)  # structure generator only; no writes

DATA = json.loads((ROOT / "2025.json").read_text(encoding="utf-8"))
counts = collections.Counter()
changes = []          # (path, field) en/vi/title/label for sync
aux_changed = set()   # (path, field) idea/words/structure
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


def set_rec(path, rec, en=None, vi=None, title=None, idea=None,
            words=None):
    if title is not None and rec["title"] != title:
        old = rec["title"]
        rec["title"] = title
        changes.append((path, "title"))
        counts["title"] += 1
        if idea is None and rec["idea"].startswith(old + ":"):
            rec["idea"] = title + rec["idea"][len(old):]
            counts["idea_title_prefix_synced"] += 1
            aux_changed.add((path, "idea"))
    if en is not None and rec["en"] != en:
        rec["en"] = en
        changes.append((path, "en"))
        counts["en"] += 1
    if vi is not None and rec["vi"] != vi:
        old = rec["vi"]
        rec["vi"] = vi
        changes.append((path, "vi"))
        counts["vi"] += 1
        if idea is None:
            core = old.strip().rstrip(".")
            if core and core in rec["idea"]:
                rec["idea"] = rec["idea"].replace(
                    core, vi.strip().rstrip("."))
                counts["idea_embedded_vi_synced"] += 1
                aux_changed.add((path, "idea"))
    if idea is not None and rec["idea"] != idea:
        rec["idea"] = idea
        counts["idea"] += 1
        aux_changed.add((path, "idea"))
    if words is not None and rec["words"] != list(words):
        rec["words"] = list(words)
        counts["words"] += 1
        aux_changed.add((path, "words"))


def slots(de, stance, section, slot, routes=None, expect=None):
    sv = DATA[de]["stances"][stance]
    out = []
    if section in ("intro", "conclusion"):
        out.append((f"{de}/{stance}/{section}/{slot}",
                    sv[section][slot]))
    else:
        for rt, ss in sv[section].items():
            if routes and rt not in routes:
                continue
            if slot in ss:
                out.append((f"{de}/{stance}/{section}/{rt}/{slot}",
                            ss[slot]))
    if expect is not None and len(out) != expect:
        warnings.append(
            f"{de} {stance} {section} {slot}: {len(out)} slots, "
            f"expected {expect}")
    return out


def set_slots(de, stance, section, slot, expect=None, routes=None,
              **kw):
    for path, rec in slots(de, stance, section, slot, routes,
                           expect):
        set_rec(path, rec, **kw)


def replace_exact(de, field, old, new, expect=None, idea_old=None,
                  idea_new=None):
    """Replace exact en/vi string everywhere in one topic."""
    n = 0
    for path, rec in records(de):
        if rec[field] == old:
            kw = {field: new}
            if idea_old and rec["idea"] == idea_old:
                kw["idea"] = idea_new
            set_rec(path, rec, **kw)
            n += 1
    if n == 0:  # already applied (idempotent)
        n = sum(1 for _, r in records(de) if r[field] == new)
    if expect is not None and n != expect:
        warnings.append(
            f"{de} {field} exact: {n} slots, expected {expect}: "
            f"{old[:60]}")
    return n


def replace_in_field(de, field, old, new, expect=None):
    """Substring replace in vi/idea of one topic (corpus copies)."""
    n = 0
    for path, rec in records(de):
        if old in rec[field]:
            set_rec(path, rec,
                    **{field: rec[field].replace(old, new)})
            n += 1
    if expect is not None and n != expect:
        warnings.append(
            f"{de} {field} substring {old!r}: {n}, "
            f"expected {expect} (0 on idempotent rerun is ok "
            f"only if already replaced)")
    return n


def replace_label(de, old, new, expect=None):
    n = 0
    for st, sv in DATA[de]["stances"].items():
        for sec, labels in sv.get("route_labels", {}).items():
            for rt, val in labels.items():
                if val == old:
                    labels[rt] = new
                    changes.append(
                        (f"{de}/{st}/route_labels/{sec}/{rt}",
                         "label"))
                    counts["label"] += 1
                    n += 1
                elif old in val:
                    labels[rt] = val.replace(old, new)
                    changes.append(
                        (f"{de}/{st}/route_labels/{sec}/{rt}",
                         "label"))
                    counts["label"] += 1
                    n += 1
    if n == 0:
        n = sum(1 for sv in DATA[de]["stances"].values()
                for labels in sv.get("route_labels", {}).values()
                for v in labels.values() if new in v)
    if expect is not None and n != expect:
        warnings.append(
            f"{de} label {old[:50]!r}: {n}, expected {expect}")
    return n


# ---------------------------------------------------------------- titles
SLASH = "Cơ chế / lý do bổ sung"
# (de, stance, section, route, slot) -> title by actual function.
# Cơ chế only where the sentence states how something works.
SLASH_RETITLE = {
    # de106: s3 second reason (costs); b2s3 consequence chain
    ("de106", "default", "body1", "primary", "b1s3"): "Lý do bổ sung",
    ("de106", "default", "body2", "primary", "b2s3"): "Hệ quả",
    # de107: second problem; by-investing means
    ("de107", "default", "body1", "primary", "b1s3"): "Lý do bổ sung",
    ("de107", "default", "body2", "primary", "b2s3"): "Cơ chế",
    # de108 largely_agree: sharing / absent-trust mechanisms
    ("de108", "largely_agree", "body1",
     "g7_n28_de108_largely_agree_body1_primary", "b1s3"): "Cơ chế",
    ("de108", "largely_agree", "body2",
     "g7_n28_de108_largely_agree_body2_primary", "b2s3"): "Cơ chế",
    # de108 largely_disagree: limited inference; weighing trust
    ("de108", "largely_disagree", "body1", "primary",
     "b1s3"): "Giới hạn/điều kiện",
    ("de108", "largely_disagree", "body2", "primary",
     "b2s3"): "Cân trọng lượng",
    # de108 completely_agree: trust mechanisms
    ("de108", "completely_agree", "body1", "primary", "b1s3"): "Cơ chế",
    ("de108", "completely_agree", "body2",
     "supply_chain_coordination_2025", "b2s3"): "Cơ chế",
    # de109: tiredness mechanism; additional support
    ("de109", "default", "body1", "primary", "b1s3"): "Cơ chế",
    ("de109", "default", "body2", "primary", "b2s3"): "Lý do bổ sung",
    # de110: both qualifications of the preceding claim
    ("de110", "default", "body1", "primary",
     "b1s3"): "Giới hạn/điều kiện",
    ("de110", "default", "body2", "primary",
     "b2s3"): "Giới hạn/điều kiện",
    # de111: second problem source; additional solutions
    ("de111", "default", "body1", "primary", "b1s3"): "Lý do bổ sung",
    ("de111", "default", "body2", "primary", "b2s3"): "Lý do bổ sung",
    # de112 largely_agree: extra benefit; synthesis policy
    ("de112", "largely_agree", "body1", "primary",
     "b1s3"): "Lý do bổ sung",
    ("de112", "largely_agree", "body2", "primary",
     "b2s3"): "Tổng hợp hai phía",
    # de112 largely_disagree: crowding-out mechanism; principle
    ("de112", "largely_disagree", "body1", "primary", "b1s3"): "Cơ chế",
    ("de112", "largely_disagree", "body2", "primary",
     "b2s3"): "Lý do bổ sung",
    # de112 completely_agree: extra cost reason; synthesis
    ("de112", "completely_agree", "body1", "primary",
     "b1s3"): "Lý do bổ sung",
    ("de112", "completely_agree", "body2", "g7_n15_labs_1",
     "b2g7_n15_de112_completely_agree_body2_labs_1_s3"):
        "Tổng hợp hai phía",
    # de112 completely_disagree: signalling mechanism; extra reason
    ("de112", "completely_disagree", "body1", "primary",
     "b1s3"): "Cơ chế",
    ("de112", "completely_disagree", "body2", "g7_n15_creative_1",
     "b2g7_n15_de112_completely_disagree_body2_creative_1_s3"):
        "Lý do bổ sung",
    # de113 largely_agree: reach comparison; synthesis policy
    ("de113", "largely_agree", "body1", "primary", "b1s3"): "So sánh",
    ("de113", "largely_agree", "body2", "primary",
     "b2s3"): "Tổng hợp hai phía",
    # de113 largely_disagree: contrast; weighing duty
    ("de113", "largely_disagree", "body1", "primary", "b1s3"): "So sánh",
    ("de113", "largely_disagree", "body2", "primary",
     "b2s3"): "Cân trọng lượng",
    # de113 completely_agree: extra saving; policy conclusion
    ("de113", "completely_agree", "body1", "primary",
     "b1s3"): "Lý do bổ sung",
    ("de113", "completely_agree", "body2", "g7_n18_113_habit1",
     "b2g7_n18_de113_completely_agree_b2_113_habit1_s3"): "Hệ quả",
    # de113 completely_disagree: untreated-harm consequence; weighing
    ("de113", "completely_disagree", "body1", "primary",
     "b1s3"): "Hệ quả",
    ("de113", "completely_disagree", "body2", "g7_n18_113_chronic1",
     "b2g7_n18_de113_completely_disagree_b2_113_chronic1_s3"):
        "Cân trọng lượng",
    # de114: second reason; second actor's solution
    ("de114", "default", "body1", "primary", "b1s3"): "Lý do bổ sung",
    ("de114", "default", "body2", "primary", "b2s3"): "Lý do bổ sung",
    # de115: diet-shift mechanism; additional measures
    ("de115", "default", "body1", "primary", "b1s3"): "Cơ chế",
    ("de115", "default", "body2", "primary", "b2s3"): "Lý do bổ sung",
}


def titles():
    # de76 b1s2 is a list of approaches, not a reason (all routes)
    set_slots("de76", "default", "body1", "b1s2", expect=3,
              title="Cụ thể hóa")
    # 36 slash slots de106-de115, each by actual function
    assert len(SLASH_RETITLE) == 36, len(SLASH_RETITLE)
    for (de, st, sec, rt, slot), new in SLASH_RETITLE.items():
        rec = DATA[de]["stances"][st][sec][rt][slot]
        set_rec(f"{de}/{st}/{sec}/{rt}/{slot}", rec, title=new)
    # de100 b1s3: a second cause, not a mechanism
    set_slots("de100", "default", "body1", "b1s3", expect=1,
              routes=["primary"], title="Lý do bổ sung")
    # de9 largely_agree b1s3: policy consequence (existing vocab)
    set_slots("de9", "largely_agree", "body1", "b1s3", expect=1,
              routes=["primary"], title="Hệ quả")
    # de112 largely_disagree b2s4: extra reason, not a consequence
    set_slots("de112", "largely_disagree", "body2", "b2s4",
              expect=1, routes=["primary"], title="Lý do bổ sung")


# ---------------------------------------------------------------- stance
def stance():
    # de56 largely_disagree b1s1: only-for-science scope (3 routes)
    set_slots(
        "de56", "largely_disagree", "body1", "b1s1", expect=3,
        en="Supporters of providing government support only for "
           "scientific research argue that scientific research "
           "delivers the most direct and measurable benefits to "
           "society.",
        vi="Người ủng hộ việc chỉ cung cấp hỗ trợ của chính phủ "
           "cho nghiên cứu khoa học cho rằng nghiên cứu khoa học "
           "mang lại lợi ích trực tiếp và đo lường được nhiều "
           "nhất cho xã hội.",
        idea="Luận điểm chính: Người ủng hộ việc chỉ cung cấp hỗ "
             "trợ của chính phủ cho nghiên cứu khoa học cho rằng "
             "nghiên cứu khoa học mang lại lợi ích trực tiếp và đo "
             "lường được nhiều nhất cho xã hội (ý chính)",
        words=["only for scientific research",
               "most direct and measurable benefits"])
    # de56 b1s4: dangling 'exceptions above' removed
    set_slots(
        "de56", "largely_disagree", "body1", "b1s4", expect=1,
        routes=["primary"],
        en="Reserving scarce research funding for scientific "
           "research alone could accelerate medical and "
           "technological advances with clear public benefits.",
        vi="Dành riêng ngân sách nghiên cứu khan hiếm cho nghiên "
           "cứu khoa học có thể đẩy nhanh các tiến bộ y tế và "
           "công nghệ mang lại lợi ích công rõ ràng.",
        idea="Hệ quả: Dành riêng ngân sách nghiên cứu khan hiếm "
             "cho nghiên cứu khoa học có thể đẩy nhanh các tiến "
             "bộ y tế và công nghệ mang lại lợi ích công rõ ràng",
        words=["scarce research funding",
               "scientific research alone"])

    # de84 completely_agree: 'all students' in position/conclusion
    set_slots(
        "de84", "completely_agree", "intro", "intro2", expect=1,
        en="I completely agree that schools should teach "
           "practical financial education to all students because "
           "it prepares young people for independent adult life.",
        vi="Tôi hoàn toàn đồng ý rằng trường học nên dạy giáo dục "
           "tài chính thực tế cho mọi học sinh vì nó chuẩn bị cho "
           "người trẻ bước vào cuộc sống trưởng thành độc lập.",
        idea="Lập trường của bài: Tôi hoàn toàn đồng ý rằng "
             "trường học nên dạy giáo dục tài chính thực tế cho "
             "mọi học sinh vì nó chuẩn bị cho người trẻ bước vào "
             "cuộc sống trưởng thành độc lập",
        words=["teach practical financial education to all students",
               "independent adult life"])
    set_slots(
        "de84", "completely_agree", "conclusion", "conclusion",
        expect=1,
        en="Practical financial education belongs in school "
           "because it prepares all students to manage money "
           "independently, and curriculum time must be found for "
           "it. I completely agree that schools should teach "
           "practical financial education to all students.",
        vi="Giáo dục tài chính thực tiễn nên có trong trường học "
           "vì nó chuẩn bị cho mọi học sinh quản lý tiền một cách "
           "độc lập, và phải dành thời gian trong chương trình "
           "cho môn này. Tôi hoàn toàn đồng ý rằng trường học "
           "nên dạy giáo dục tài chính thực tế cho mọi học sinh.",
        idea="Khép lập luận: Giáo dục tài chính thực tiễn nên có "
             "trong trường học vì nó chuẩn bị cho mọi học sinh "
             "quản lý tiền một cách độc lập, và phải dành thời "
             "gian trong chương trình cho môn này. Tôi hoàn toàn "
             "đồng ý rằng trường học nên dạy giáo dục tài chính "
             "thực tế cho mọi học sinh",
        words=["completely agree", "financial education",
               "manage money"])
    # de84 b2s1 VI: restore 'to all students' (both routes)
    set_slots(
        "de84", "completely_agree", "body2", "b2s1", expect=2,
        vi="Tuy nhiên, tôi hoàn toàn ủng hộ việc dạy kiến thức "
           "tài chính cho mọi học sinh vì mọi học sinh cuối cùng "
           "đều cần tự quản lý tiền bạc.",
        idea="Luận điểm chính: Tôi hoàn toàn ủng hộ việc dạy "
             "kiến thức tài chính cho mọi học sinh vì mọi học "
             "sinh cuối cùng đều cần tự quản lý tiền bạc")

    # de22 view_b/integrated body1: broaden to every lawbreaker,
    # serious violence kept explicitly as a subset (s2-s5, EN/VI)
    for st in ("view_b_stronger", "integrated"):
        set_slots(
            "de22", st, "body1", "b1s2", expect=1,
            routes=["primary"],
            en="On this view, custody should apply to every "
               "lawbreaker, not only to serious violent offenders: "
               "keeping offenders in prison protects others during "
               "their sentences while acknowledging the harm "
               "suffered by victims.",
            vi="Theo quan điểm này, giam giữ nên áp dụng cho mọi "
               "người phạm pháp, không chỉ người phạm tội bạo lực "
               "nghiêm trọng: việc giam giữ người phạm tội bảo vệ "
               "người khác trong thời gian thi hành án, đồng thời "
               "thừa nhận tổn hại mà nạn nhân đã phải chịu.",
            idea="Lý do trực tiếp: Giam giữ áp dụng cho mọi người "
                 "phạm pháp, không chỉ người phạm tội bạo lực "
                 "nghiêm trọng, để bảo vệ người khác và thừa nhận "
                 "tổn hại của nạn nhân",
            words=["every lawbreaker",
                   "not only to serious violent offenders"])
        set_slots(
            "de22", st, "body1", "b1s3", expect=1,
            routes=["primary"],
            en="A clear custodial sentence for every offence can "
               "also communicate that breaking the law has "
               "consequences, although deterrence also depends on "
               "the likelihood of detection and enforcement.",
            vi="Bản án tù rõ ràng cho mọi hành vi phạm pháp cũng "
               "có thể thể hiện rằng vi phạm pháp luật sẽ có hậu "
               "quả, dù tác dụng răn đe còn phụ thuộc khả năng bị "
               "phát hiện và thực thi pháp luật.",
            idea="Cơ chế: Bản án tù rõ ràng cho mọi hành vi phạm "
                 "pháp thể hiện vi phạm pháp luật sẽ có hậu quả, "
                 "dù răn đe còn phụ thuộc khả năng bị phát hiện "
                 "và thực thi",
            words=["for every offence",
                   "breaking the law has consequences"])
        set_slots(
            "de22", st, "body1", "b1s4", expect=1,
            routes=["primary"],
            en="A custodial sentence also gives authorities time "
               "to assess each offender's risk and plan supervised "
               "release, rather than returning any offender, "
               "including a dangerous one, to the community with "
               "no controls in place.",
            vi="Án giam giữ còn cho cơ quan chức năng thời gian "
               "đánh giá nguy cơ của từng người phạm tội và lên kế "
               "hoạch thả có giám sát, thay vì đưa bất kỳ người "
               "phạm tội nào, kể cả người nguy hiểm, trở lại cộng "
               "đồng mà không có biện pháp kiểm soát nào.",
            idea="Hệ quả: Án giam giữ cho thời gian đánh giá nguy "
                 "cơ của từng người phạm tội và lên kế hoạch thả "
                 "có giám sát",
            words=["assess each offender's risk",
                   "supervised release"])
        set_slots(
            "de22", st, "body1", "b1s5", expect=1,
            routes=["primary"],
            en="For example, imprisoning a repeat non-violent "
               "offender as well as a violent one shows that the "
               "rule applies consistently, while also giving "
               "victims a period without fear of immediate "
               "contact.",
            vi="Ví dụ, giam giữ cả người tái phạm không bạo lực "
               "lẫn người phạm tội bạo lực cho thấy quy tắc được "
               "áp dụng nhất quán, đồng thời cho nạn nhân một "
               "khoảng thời gian không sợ tiếp xúc ngay lập tức.",
            idea="Ví dụ: Giam giữ cả người tái phạm không bạo lực "
                 "lẫn người bạo lực cho thấy quy tắc áp dụng nhất "
                 "quán với mọi người phạm pháp",
            words=["repeat non-violent offender",
                   "applies consistently"])
    # de22 label: serious-only wording synced (incl. view_a copy)
    replace_label(
        "de22",
        "Chính — bản án rõ ràng và tương xứng có thể thể hiện hậu "
        "quả của hành vi phạm tội nghiêm trọng",
        "Chính — bản án tù rõ ràng cho mọi hành vi phạm pháp thể "
        "hiện vi phạm pháp luật sẽ có hậu quả",
        expect=3)

    # de90 default b2s1: author voice, not 'critics argue' (3 routes)
    set_slots(
        "de90", "default", "body2", "b2s1", expect=3,
        en="However, profit-driven healthcare creates serious "
           "health inequality between rich and poor.",
        vi="Tuy nhiên, chăm sóc sức khỏe vì lợi nhuận tạo ra bất "
           "bình đẳng y tế nghiêm trọng giữa người giàu và người "
           "nghèo.",
        idea="Luận điểm chính: Chăm sóc sức khỏe vì lợi nhuận tạo "
             "ra bất bình đẳng y tế nghiêm trọng giữa người giàu "
             "và người nghèo",
        words=["serious health inequality"])

    # de11 disagree b1s2/b1s4: separate author rebuttal from the
    # supporters' claim; b1s4 retitled from the unique title
    set_slots(
        "de11", "disagree", "body1", "b1s2", expect=2,
        en="Supporters of zero tax point out that high taxation "
           "can discourage productivity. In my view, however, "
           "that is an argument for fair tax rates, not for "
           "abolishing tax altogether.",
        vi="Những người ủng hộ miễn thuế hoàn toàn chỉ ra rằng "
           "thuế cao có thể làm giảm năng suất. Tuy nhiên, theo "
           "tôi, đó là lập luận cho thuế suất công bằng, không "
           "phải cho việc bãi bỏ thuế hoàn toàn.",
        idea="Nhượng bộ giới hạn: người ủng hộ nêu thuế cao; tác "
             "giả đáp thuế suất công bằng khác bãi bỏ thuế",
        words=["fair tax rates", "abolishing tax altogether"])
    set_slots(
        "de11", "disagree", "body1", "b1s4", expect=1,
        routes=["primary"], title="Luận điểm bổ sung",
        en="Supporters further argue that zero taxation would "
           "create a more dynamic economy driven by individual "
           "initiative. That claim, however, does not show how "
           "essential services would be funded.",
        vi="Những người ủng hộ còn cho rằng miễn thuế hoàn toàn "
           "sẽ tạo ra nền kinh tế năng động hơn được thúc đẩy bởi "
           "sáng kiến cá nhân. Tuy nhiên, khẳng định đó không cho "
           "thấy dịch vụ thiết yếu sẽ được tài trợ ra sao.",
        idea="Luận điểm bổ sung của người ủng hộ kèm phản bác của "
             "tác giả về tài trợ dịch vụ thiết yếu",
        words=["Supporters further argue", "essential services"])

    # de112 largely_disagree b2s5: example rewritten to support
    # body2 (fund actual costs, no permanent larger share)
    set_slots(
        "de112", "largely_disagree", "body2", "b2s5", expect=1,
        routes=["primary"],
        en="For instance, a school could fund laboratory "
           "equipment and a specialist science teacher according "
           "to their actual costs while keeping its art and "
           "humanities timetable intact.",
        vi="Ví dụ, một trường có thể tài trợ thiết bị phòng thí "
           "nghiệm và giáo viên khoa học chuyên môn theo chi phí "
           "thực tế, đồng thời giữ nguyên thời khóa biểu nghệ "
           "thuật và nhân văn.",
        idea="Ví dụ tài trợ khoa học theo chi phí thực, giữ "
             "nguyên nghệ thuật và nhân văn",
        words=["according to their actual costs",
               "keeping its art and humanities timetable intact"])


# ---------------------------------------------------------------- EN/VI
def envi():
    # often -> thường: 3 unique contents, 11 physical slots
    replace_exact(
        "de73", "vi",
        "Người mua có thể chọn sản phẩm để thể hiện mình thuộc "
        "một nhóm, bộc lộ giá trị hoặc xây dựng phong cách riêng, "
        "chứ không chỉ sao chép người khác.",
        "Mọi người thường chọn sản phẩm để thể hiện mình thuộc "
        "một nhóm, bộc lộ giá trị hoặc xây dựng phong cách riêng, "
        "chứ không chỉ sao chép người khác.",
        expect=6,
        idea_old="Lý do trực tiếp: Người mua có thể chọn sản phẩm "
                 "để thể hiện mình thuộc một nhóm, bộc lộ giá trị "
                 "hoặc xây dựng phong cách riêng, chứ không chỉ "
                 "sao chép người khác",
        idea_new="Lý do trực tiếp: Mọi người thường chọn sản phẩm "
                 "để thể hiện mình thuộc một nhóm, bộc lộ giá trị "
                 "hoặc xây dựng phong cách riêng, chứ không chỉ "
                 "sao chép người khác")
    replace_exact(
        "de61", "vi",
        "Công việc đều đặn và tương tác với đồng nghiệp tạo nề "
        "nếp cùng vai trò xã hội có thể mất đi khi thất nghiệp.",
        "Công việc đều đặn và tương tác với đồng nghiệp tạo nề "
        "nếp cùng vai trò xã hội thường bị mất đi khi thất "
        "nghiệp.",
        expect=2)
    replace_exact(
        "de70", "vi",
        "Chỗ ở đáng tin cậy giúp gia đình giữ đồ thiết yếu an "
        "toàn và xây dựng nề nếp vốn dễ bị xáo trộn khi phải ngủ "
        "tạm bợ.",
        "Chỗ ở đáng tin cậy giúp gia đình giữ đồ thiết yếu an "
        "toàn và xây dựng nề nếp mà việc ngủ tạm bợ thường làm "
        "xáo trộn.",
        expect=3)
    # de85 severely/most restored in VI (3 routes)
    replace_exact(
        "de85", "vi",
        "Khả năng đọc viết hạn chế làm thu hẹp cơ hội việc làm vì "
        "nhiều vị trí cần đọc hướng dẫn, viết thông tin và dùng "
        "công cụ số cơ bản.",
        "Khả năng đọc viết hạn chế thu hẹp nghiêm trọng cơ hội "
        "việc làm, vì hầu hết công việc hiện đại đòi hỏi ít nhất "
        "kỹ năng đọc, viết và kỹ năng số cơ bản.",
        expect=3,
        idea_old="Lý do trực tiếp: Khả năng đọc viết hạn chế làm "
                 "thu hẹp cơ hội việc làm vì nhiều vị trí cần đọc "
                 "hướng dẫn, viết thông tin và dùng công cụ số cơ "
                 "bản",
        idea_new="Lý do trực tiếp: Khả năng đọc viết hạn chế thu "
                 "hẹp nghiêm trọng cơ hội việc làm, vì hầu hết "
                 "công việc hiện đại đòi hỏi ít nhất kỹ năng đọc, "
                 "viết và kỹ năng số cơ bản")


# ---------------------------------------------------------------- alt
def alt():
    # de35 largely_agree body2 b2s2: support information/control
    # topic of b2s1, not orphan emissions (all 3 routes share it)
    set_slots(
        "de35", "largely_agree", "body2", "b2s2", expect=3,
        en="Providers rarely disclose the full costs behind a "
           "trip, so travellers must rely on marketing claims "
           "they cannot check and cannot control how their money "
           "is actually used.",
        vi="Nhà cung cấp hiếm khi công khai toàn bộ chi phí phía "
           "sau một chuyến đi, nên du khách phải dựa vào tuyên bố "
           "tiếp thị mà họ không thể kiểm chứng và không thể kiểm "
           "soát tiền của mình thực sự được dùng ra sao.",
        idea="Lý do trực tiếp: Thiếu thông tin đáng tin, du "
             "khách không kiểm chứng được tuyên bố tiếp thị và "
             "không kiểm soát được cách tiền của mình được dùng",
        words=["rely on marketing claims", "cannot check"])

    # de1 alternative chain: s2/s3/s4/example connected through
    # lesson time (view_b body2 + identical view_a body1 copy)
    for st, sec, pre in (("view_b_stronger", "body2", "b2"),
                         ("view_a_stronger", "body1", "b1")):
        set_slots(
            "de1", st, sec, f"{pre}s2", expect=1,
            routes=["alternative"],
            en="Because international events change rapidly, a "
               "separate subject would need constant updating and "
               "careful background explanation, which would "
               "consume substantial lesson time.",
            vi="Vì sự kiện quốc tế thay đổi nhanh, một môn học "
               "riêng sẽ cần cập nhật liên tục và giải thích bối "
               "cảnh cẩn thận, điều này sẽ chiếm nhiều thời lượng "
               "bài học.",
            idea="Lý do trực tiếp: Sự kiện thay đổi nhanh nên môn "
                 "riêng cần cập nhật và giải thích bối cảnh liên "
                 "tục, chiếm nhiều thời lượng bài học",
            words=["constant updating",
                   "consume substantial lesson time"])
        set_slots(
            "de1", st, sec, f"{pre}s3_alt", expect=1,
            routes=["alternative"],
            en="That time would have to come from subjects that "
               "directly prepare students for important exams, "
               "such as mathematics and science.",
            vi="Thời lượng đó sẽ phải lấy từ những môn trực tiếp "
               "chuẩn bị cho học sinh các kỳ thi quan trọng, như "
               "toán và khoa học.",
            idea="Lý do bổ sung: Thời lượng cho môn riêng phải "
                 "lấy từ môn chuẩn bị trực tiếp cho kỳ thi quan "
                 "trọng, như toán và khoa học",
            words=["directly prepare students for important exams"])
        set_slots(
            "de1", st, sec, f"{pre}s4", expect=1,
            routes=["alternative"],
            en="With less time for those core subjects, students "
               "can feel overwhelmed and lose motivation for "
               "their core studies.",
            vi="Với ít thời gian hơn cho những môn cốt lõi đó, "
               "học sinh có thể thấy quá tải và mất động lực học "
               "các môn cốt lõi.",
            idea="Ít thời gian cho môn cốt lõi khiến học sinh quá "
                 "tải, giảm động lực học môn cốt lõi",
            words=["feel overwhelmed", "core studies"])
        set_slots(
            "de1", st, sec,
            f"{pre}g7_a3_route_example_alternative", expect=1,
            routes=["alternative"],
            en="For example, a pupil preparing for final "
               "examinations might have to reduce mathematics "
               "practice to complete a separate weekly "
               "international-news assignment on a newly "
               "developing conflict.",
            vi="Ví dụ, một học sinh chuẩn bị thi cuối kỳ có thể "
               "phải giảm thời gian luyện toán để hoàn thành bài "
               "tập tin tức quốc tế riêng hằng tuần về một xung "
               "đột mới phát triển.",
            idea="Minh họa: Học sinh thi cuối kỳ phải giảm luyện "
                 "toán để làm bài tập tin tức quốc tế riêng hằng "
                 "tuần về xung đột mới",
            words=["separate weekly international-news assignment"])

    # de94: Học phí -> Phí tham gia in VI/idea/label (all copies);
    # idea b1s2 Fees list restored (completely_agree, 3 routes)
    replace_in_field("de94", "vi", "Học phí tham gia",
                     "Phí tham gia")
    replace_in_field("de94", "idea", "Học phí tham gia",
                     "Phí tham gia")
    replace_label("de94", "học phí tham gia", "phí tham gia",
                  expect=3)
    set_slots(
        "de94", "completely_agree", "body1", "b1s2", expect=3,
        idea="Lý do trực tiếp: Phí tham gia, chi phí đi lại và "
             "việc thiếu cơ sở gần nhà có thể khiến những trẻ "
             "muốn chơi thể thao không thể tham gia")


# ---------------------------------------------------------------- guards
def detectors():
    g = collections.Counter()
    for path, rec in records():
        if rec["title"] == SLASH:
            g["slash_co_che_ly_do"] += 1
            if path.split("/")[0] in (
                    f"de{i}" for i in range(106, 116)):
                g["slash_co_che_de106_115"] += 1
        if rec["title"] == "Quan điểm đối lập":
            g["title_quan_diem_doi_lap"] += 1
        if re.search(r"\boften\b", rec["en"], re.I) and \
                "thường" not in rec["vi"].lower():
            g["often_without_thuong"] += 1
        if path.startswith("de94/") and (
                "Học phí" in rec["vi"] or "Học phí" in rec["idea"]):
            g["de94_hoc_phi_vi_idea"] += 1
    def one(de, st, sec, rt, slot):
        return DATA[de]["stances"][st][sec][rt][slot]
    for rt in DATA["de76"]["stances"]["default"]["body1"]:
        if one("de76", "default", "body1", rt, "b1s2")["title"] \
                == "Lý do trực tiếp":
            g["de76_b1s2_list_as_reason"] += 1
    if one("de100", "default", "body1", "primary",
           "b1s3")["title"] == "Cơ chế":
        g["de100_b1s3_second_cause_as_mechanism"] += 1
    if one("de9", "largely_agree", "body1", "primary",
           "b1s3")["title"] == "Cơ chế":
        g["de9_b1s3_policy_as_mechanism"] += 1
    r = one("de112", "largely_disagree", "body2", "primary", "b2s4")
    if r["title"] == "Hệ quả":
        g["de112_b2s4_as_consequence"] += 1
    r = one("de112", "largely_disagree", "body2", "primary", "b2s5")
    if "art post" in r["en"]:
        g["de112_b2s5_example_supports_body1"] += 1
    for rt in DATA["de56"]["stances"]["largely_disagree"]["body1"]:
        if "prioritising scientific research" in one(
                "de56", "largely_disagree", "body1", rt,
                "b1s1")["en"]:
            g["de56_b1s1_prioritising_not_only"] += 1
    if "exceptions above" in one(
            "de56", "largely_disagree", "body1", "primary",
            "b1s4")["en"]:
        g["de56_b1s4_exceptions_above"] += 1
    sv = DATA["de84"]["stances"]["completely_agree"]
    if "all students" not in sv["intro"]["intro2"]["en"]:
        g["de84_intro2_no_all_students"] += 1
    if "all students" not in sv["conclusion"]["conclusion"]["en"]:
        g["de84_conclusion_no_all_students"] += 1
    for rt in sv["body2"]:
        if "cho mọi học sinh" not in sv["body2"][rt]["b2s1"]["vi"]:
            g["de84_b2s1_vi_no_to_all"] += 1
    for st in ("view_b_stronger", "integrated"):
        r = one("de22", st, "body1", "primary", "b1s2")
        if "serious violent" in r["en"] and \
                "every lawbreaker" not in r["en"]:
            g["de22_body1_narrowed_serious_violent"] += 1
    for rt in DATA["de90"]["stances"]["default"]["body2"]:
        if "critics argue" in one("de90", "default", "body2", rt,
                                  "b2s1")["en"]:
            g["de90_b2s1_critics_argue"] += 1
    for rt in DATA["de11"]["stances"]["disagree"]["body1"]:
        r = DATA["de11"]["stances"]["disagree"]["body1"][rt].get(
            "b1s2")
        if r and ", but that is an argument" in r["en"]:
            g["de11_b1s2_rebuttal_in_supporters_sentence"] += 1
    r = one("de11", "disagree", "body1", "primary", "b1s4")
    if ", although this does not show" in r["en"]:
        g["de11_b1s4_rebuttal_in_supporters_sentence"] += 1
    for rt in DATA["de85"]["stances"]["default"]["body1"]:
        r = one("de85", "default", "body1", rt, "b1s2")
        if "nghiêm trọng" not in r["vi"] or \
                "hầu hết" not in r["vi"]:
            g["de85_vi_severely_most_missing"] += 1
    for rt in DATA["de35"]["stances"]["largely_agree"]["body2"]:
        if "carbon emissions" in one(
                "de35", "largely_agree", "body2", rt, "b2s2")["en"]:
            g["de35_b2s2_orphan_emissions"] += 1
    for st, sec, pre in (("view_b_stronger", "body2", "b2"),
                         ("view_a_stronger", "body1", "b1")):
        r = one("de1", st, sec, "alternative", f"{pre}s2")
        if "lesson time" not in r["en"]:
            g["de1_alternative_s2_disconnect"] += 1
    for sv2 in DATA["de94"]["stances"].values():
        for labels in sv2.get("route_labels", {}).values():
            for v in labels.values():
                if "học phí" in v:
                    g["de94_label_hoc_phi"] += 1
    for rt in DATA["de94"]["stances"]["completely_agree"]["body1"]:
        r = one("de94", "completely_agree", "body1", rt, "b1s2")
        if "Phí tham gia" not in r["idea"]:
            g["de94_idea_b1s2_fees_missing"] += 1
    # words cues of changed slots must occur in EN
    return g


def main():
    before = detectors()
    titles()
    stance()
    envi()
    alt()
    # regenerate structure for EN-changed slots (round-25 rules)
    changed_en = {p for p, f in changes if f == "en"}
    for path, rec in records():
        if path in changed_en:
            new = _r25.make_structure25(rec["en"])
            new, _ = _r25.repair_structure(rec["en"], new)
            if new != rec.get("structure"):
                rec["structure"] = new
                counts["structure_regenerated"] += 1
                aux_changed.add((path, "structure"))
        for cue in rec["words"]:
            if path in changed_en and \
                    cue.lower() not in rec["en"].lower():
                warnings.append(f"words not in EN {path}: {cue}")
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
    print(f"EN/VI/title/label slots changed: {len(changes)} "
          f"{dict(sorted(by_field.items()))}")
    for path, field in changes:
        print(f"  {field}: {path}")
    for w in warnings:
        print("WARNING:", w)


if __name__ == "__main__":
    main()
