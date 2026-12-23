#!/usr/bin/env python3
"""Round-24 (audit round 18) DATA-SOURCE fixes.

Owns ONLY 2025.json, 2026.json, handwriting.json.  Does not touch
academic-v2.json / check.js / JS / docs and does not commit: the
integrator syncs overlay slots from these source edits.  The script
prints every EN/VI/label slot it changes (for that sync).
Pipeline (integrator round 24): ... round23_source -> round23_sync
-> round23_overlay -> round24_source -> round24_sync ->
round24_overlay -> node check.js.  The sync also runs after
round23_source, so this script must be a no-op on data that has
already been through the full pipeline.

A. Stance exacts listed in the audit (EN+VI coherent, words reset,
   idea updated where it embedded the old VI), plus a corpus scan
   for largely/completely conclusions lacking the degree word
   (2025 68/159, 2026 19/149 before this round): each true case
   gains a degree restatement sentence built from its own intro2
   proposition (manual proposition where intro2 has none or only
   a pronoun antecedent), prepended to the existing conclusion.
B. Structure collapse: detectors over token-aligned masked runs
   (cross-comma clause merge swallowing the next subject, masked
   comparative, masked participle, masked clause verb / subject
   pronoun-indefinite-people / subject adverb) regenerate only
   the defective slots with a token-aligned masker that retains
   subject pronouns/indefinites, clause verbs, comparatives and
   participles and never merges a masked run across a comma into
   a following clause.  Benign NP compression elsewhere stays.
C. Idea meta slots -> true gist; nested duplicate word cues
   dropped corpus-wide; severed cues extended to complete phrases.
D. Integrator: de72 view_a body swap also remaps slot keys
   (b1<->b2) and each record's section field to the new body, so
   body1 holds b1* workplace records (intro order) and the
   check.js section assertion holds on the correct order.
E. Integrator: the round24 overlay title edits and formula
   edits / adjective-slot relabels are propagated back into the
   source records here (imported from round24_overlay, applied
   last in main).  Titles/structure are source-owned and the
   sync copies them source -> overlay; without this step the
   sync would undo the overlay edits and overlay slot
   title/structure/idea-prefix would diverge from source.
   Formula edits apply only where they align with that record's
   EN, so alt-route records with different EN are untouched.

Idempotent: exacts are set-by-slot, degree restatement fires only
when the degree word is absent, repaired structures no longer
trip the detectors, dropped nested cues stay dropped.
"""
import collections
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "round23_source", Path(__file__).resolve().parent /
    "round23_source.py")
_r23 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_r23)  # constants/lexicon only; no writes

FILES = ["2025.json", "2026.json", "handwriting.json"]
DATA = {fn: json.loads((ROOT / fn).read_text(encoding="utf-8"))
        for fn in FILES}
counts = collections.Counter()
envi_changes = []
warnings = []


def records():
    for fn in FILES:
        def rec(o, p):
            if isinstance(o, dict):
                if "en" in o and "vi" in o and "idea" in o:
                    yield p, o
                for k, v in o.items():
                    yield from rec(v, p + "/" + k)
        yield from rec(DATA[fn], fn)


# ---------------------------------------------------------------- exacts
def _set_field(path, rec, field, new):
    if rec[field].strip() == new.strip():
        return False
    old = rec[field]
    rec[field] = new
    if field in ("en", "vi"):
        envi_changes.append((path, field))
        counts[f"exact_{field}"] += 1
        if field == "vi":
            # keep an idea that embedded the old VI in sync
            core = old.strip().rstrip(".")
            if core and core in rec["idea"]:
                rec["idea"] = rec["idea"].replace(
                    core, new.strip().rstrip("."))
                counts["idea_embedded_vi_synced"] += 1
    return True


def set_slot(year, de, stance, section, slot, en=None, vi=None,
             words=None, route=None, idea=None):
    sv = DATA[f"{year}.json"][de]["stances"][stance]
    targets = []
    if section in ("intro", "conclusion"):
        targets.append((f"{year}.json/{de}/stances/{stance}/{section}/"
                        f"{slot}", sv[section][slot]))
    else:
        for rt, slots in sv[section].items():
            if route is not None and rt != route:
                continue
            if slot in slots:
                targets.append((f"{year}.json/{de}/stances/{stance}/"
                                f"{section}/{rt}/{slot}", slots[slot]))
    if not targets:
        warnings.append(f"missing {year} {de} {stance} {section} {slot}")
        return
    for path, rec in targets:
        changed = False
        if en is not None:
            changed = _set_field(path, rec, "en", en) or changed
        if vi is not None:
            changed = _set_field(path, rec, "vi", vi) or changed
        if idea is not None and rec["idea"] != idea:
            rec["idea"] = idea
            counts["exact_idea"] += 1
        if words is not None and rec["words"] != list(words):
            rec["words"] = list(words)
            counts["exact_words"] += 1


def set_label(year, de, stance, section, route, new):
    sv = DATA[f"{year}.json"][de]["stances"][stance]
    labels = sv.setdefault("route_labels", {}).setdefault(section, {})
    if labels.get(route) != new:
        labels[route] = new
        envi_changes.append((f"{year}.json/{de}/stances/{stance}/"
                             f"route_labels/{section}/{route}", "label"))
        counts["exact_label"] += 1


def exacts_2025():
    # de108 completely_agree conclusion: garbled "today's faster,
    # shared risks" -> faster-moving shared risks (integrator)
    set_slot(2025, "de108", "completely_agree", "conclusion",
             "conclusion",
             en="In conclusion, I completely agree that good "
                "relationships between countries are more important "
                "than ever, because today's faster-moving shared "
                "risks cannot be managed without trust.")
    # de84 completely_agree: VI added overload concession/condition
    set_slot(2025, "de84", "completely_agree", "intro", "intro2",
             vi="Tôi hoàn toàn đồng ý rằng giáo dục tài chính thực tế "
                "nên được giảng dạy vì nó chuẩn bị cho người trẻ bước "
                "vào cuộc sống trưởng thành độc lập.")
    set_slot(2025, "de84", "completely_agree", "conclusion",
             "conclusion",
             vi="Giáo dục tài chính thực tiễn nên có trong trường học "
                "vì nó chuẩn bị cho học sinh quản lý tiền một cách độc "
                "lập, và phải dành thời gian trong chương trình cho "
                "môn này. Tôi hoàn toàn đồng ý rằng giáo dục tài "
                "chính thực tế nên được giảng dạy.")

    # de3: sharp budget cuts x3 -> relative funding risk
    en = ("Shifting a larger share of funding towards vocational "
          "training could therefore leave universities with relatively "
          "less for the specialist lecturers, laboratories and "
          "placements that essential professional programmes require, "
          "putting training capacity and quality at risk.")
    vi = ("Vì vậy, việc chuyển một phần ngân sách lớn hơn cho đào tạo "
          "nghề có thể khiến đại học còn tương đối ít nguồn lực hơn "
          "cho giảng viên chuyên môn, phòng thí nghiệm và vị trí thực "
          "hành mà các chương trình nghề nghiệp thiết yếu cần, đặt "
          "năng lực và chất lượng đào tạo vào rủi ro.")
    w = ["a larger share of funding",
         "relatively less for the specialist lecturers",
         "training capacity and quality at risk"]
    set_slot(2025, "de3", "largely_agree", "body1", "b1s4",
             en=en, vi=vi, words=w)
    set_slot(2025, "de3", "largely_disagree", "body2", "b2s4",
             en=en, vi=vi, words=w)
    set_slot(2025, "de3", "completely_disagree", "body1", "b1s4",
             en=en, vi=vi, words=w)

    # de37 agree body2: universal same punishment, not only
    # dangerous/repeat offenders (both routes)
    set_slot(2025, "de37", "agree", "body2", "b2s1",
             en="Society also has a legitimate interest in applying "
                "the same punishment to every young person who "
                "commits a serious crime, whether or not that person "
                "remains dangerous or has offended before.",
             vi="Xã hội cũng có lợi ích chính đáng trong việc áp dụng "
                "cùng mức phạt cho mọi người trẻ phạm tội nghiêm "
                "trọng, bất kể người đó còn nguy hiểm hay đã từng phạm "
                "tội trước đó hay không.",
             words=["the same punishment", "every young person who "
                    "commits a serious crime"])
    set_slot(2025, "de37", "agree", "body2", "b2s2",
             en="Age does not reduce the harm of a serious offence, "
                "so a first offence deserves the same penalty as an "
                "adult's even when the offender presents no continuing "
                "danger.",
             vi="Tuổi tác không làm giảm tổn hại của một tội nghiêm "
                "trọng, vì vậy lần phạm tội đầu tiên cũng xứng đáng "
                "với cùng mức phạt như người trưởng thành ngay cả khi "
                "người phạm tội không còn gây nguy cơ tiếp diễn.",
             words=["does not reduce the harm", "the same penalty as "
                    "an adult's"])
    set_slot(2025, "de37", "agree", "body2", "b2s3",
             en="Where the adult penalty includes secure custody, it "
                "also protects the public from offenders who remain "
                "dangerous while they receive assessment and "
                "rehabilitation.",
             vi="Khi mức phạt dành cho người trưởng thành gồm giam giữ "
                "an toàn, nó cũng bảo vệ cộng đồng trước những người "
                "phạm tội còn nguy hiểm trong lúc họ được đánh giá và "
                "phục hồi.",
             words=["secure custody", "assessment and rehabilitation"],
             route="g7_n25_de37_agree_body2_primary")
    set_slot(2025, "de37", "agree", "body2", "b2s4",
             en="From this perspective, the same penalties as adults "
                "are justified for all serious crimes committed by "
                "young people, and any education or rehabilitative "
                "support in custody should not reduce the penalty "
                "itself.",
             vi="Theo quan điểm này, mức phạt tương đương người trưởng "
                "thành là chính đáng đối với mọi tội nghiêm trọng do "
                "người trẻ thực hiện, đồng thời giáo dục hay hỗ trợ "
                "phục hồi trong giam giữ không nên làm giảm chính mức "
                "phạt.",
             words=["the same penalties as adults",
                    "all serious crimes"],
             route="g7_n25_de37_agree_body2_primary")
    set_slot(2025, "de37", "agree", "body2", "b2s5",
             en="For example, a teenager who commits a first serious "
                "assault should receive the same penalty as an adult "
                "convicted of the same offence, even if the teenager "
                "is not judged to be a continuing danger.",
             vi="Ví dụ, một thiếu niên lần đầu phạm tội hành hung "
                "nghiêm trọng nên nhận cùng mức phạt như người trưởng "
                "thành bị kết án cùng tội, ngay cả khi thiếu niên đó "
                "không bị đánh giá là còn gây nguy cơ tiếp diễn.",
             words=["a first serious assault",
                    "the same penalty as an adult"],
             route="g7_n25_de37_agree_body2_primary")
    set_slot(2025, "de37", "agree", "body2",
             "b2g7_n25_de37_agree_body2_alt_s3",
             en="Protection is an additional reason, not a condition: "
                "where a young offender presents a continuing danger, "
                "the secure supervision that forms part of the adult "
                "penalty can prevent further attacks.",
             vi="Bảo vệ cộng đồng là lý do bổ sung, không phải điều "
                "kiện: khi người phạm tội trẻ còn gây nguy cơ tiếp "
                "diễn, việc giám sát an toàn thuộc mức phạt dành cho "
                "người trưởng thành có thể ngăn những vụ tấn công "
                "khác.",
             words=["an additional reason, not a condition",
                    "continuing danger"],
             route="g7_n25_de37_agree_body2_alternative")
    set_slot(2025, "de37", "agree", "body2",
             "b2g7_n25_de37_agree_body2_alt_s4",
             en="For example, after a first serious assault, a court "
                "should impose the same penalty as for an adult, with "
                "structured education and treatment provided within "
                "that penalty rather than instead of it.",
             vi="Ví dụ, sau một vụ hành hung nghiêm trọng lần đầu, "
                "tòa nên áp cùng mức phạt như đối với người trưởng "
                "thành, với giáo dục và điều trị có cấu trúc được "
                "cung cấp trong khuôn khổ mức phạt đó chứ không thay "
                "thế nó.",
             words=["the same penalty as for an adult",
                    "within that penalty rather than instead of it"],
             route="g7_n25_de37_agree_body2_alternative")
    set_slot(2025, "de37", "agree", "body2",
             "b2g7_n25_de37_agree_body2_alt_s5",
             en="Such a response treats every serious offence by a "
                "young person consistently, while also protecting "
                "potential victims where a danger continues.",
             vi="Cách xử lý đó đối xử nhất quán với mọi tội nghiêm "
                "trọng do người trẻ thực hiện, đồng thời bảo vệ các "
                "nạn nhân tiềm năng khi nguy cơ còn tiếp diễn.",
             words=["every serious offence", "consistently"],
             route="g7_n25_de37_agree_body2_alternative")
    set_label(2025, "de37", "agree", "body2",
              "g7_n25_de37_agree_body2_primary",
              "Hướng 1 — cùng mức phạt cho mọi tội nghiêm trọng, "
              "không chỉ người còn nguy hiểm hay tái phạm")
    set_label(2025, "de37", "agree", "body2",
              "g7_n25_de37_agree_body2_alternative",
              "Hướng 2 — bảo vệ cộng đồng là lý do bổ sung, không "
              "phải điều kiện của mức phạt tương đương")

    # de10 largely_disagree body2: develop limited study/advising time
    set_slot(2025, "de10", "largely_disagree", "body2", "b2s1",
             en="More importantly, because study and advising time is "
                "limited, specialist training remains essential for "
                "developing deep expertise in any professional field, "
                "and every additional subject competes for that "
                "scarce time.",
             vi="Quan trọng hơn, vì thời gian học và thời gian hướng "
                "dẫn có hạn, đào tạo chuyên môn vẫn thiết yếu để phát "
                "triển chuyên môn sâu trong bất kỳ lĩnh vực nghề "
                "nghiệp nào, và mỗi môn bổ sung đều cạnh tranh khoảng "
                "thời gian khan hiếm đó.",
             words=["study and advising time is limited",
                    "competes for that scarce time"])
    set_slot(2025, "de10", "largely_disagree", "body2", "b2s2",
             en="Careers such as medicine, law, and engineering "
                "require years of focused study and rigorous training "
                "to achieve professional competence, yet a degree "
                "contains only a fixed number of terms and advising "
                "appointments cannot simply be expanded.",
             vi="Các nghề như y khoa, luật và kỹ thuật đòi hỏi nhiều "
                "năm học tập tập trung và đào tạo nghiêm ngặt để đạt "
                "năng lực chuyên môn, nhưng một chương trình đại học "
                "chỉ có số học kỳ cố định và các buổi hướng dẫn không "
                "thể đơn giản tăng thêm.",
             words=["focused study", "a fixed number of terms",
                    "advising appointments"])
    set_slot(2025, "de10", "largely_disagree", "body2", "b2s4",
             en="Additional subjects therefore use scarce study and "
                "advising time that could otherwise deepen specialist "
                "competence and help candidates meet the requirements "
                "of demanding roles.",
             vi="Vì vậy, các môn bổ sung dùng mất thời gian học và "
                "hướng dẫn khan hiếm vốn có thể đào sâu năng lực "
                "chuyên môn và giúp ứng viên đáp ứng yêu cầu của "
                "những vị trí chuyên biệt.",
             words=["scarce study and advising time",
                    "deepen specialist competence"],
             route="primary")

    # de71 largely_agree b2s3: qualify rail to substitutable routes
    set_slot(2025, "de71", "largely_agree", "body2", "b2s3",
             en="Rail can replace flights on shorter, substitutable "
                "routes, while remote meetings and longer but less "
                "frequent trips can replace many long-distance flights "
                "without removing anyone's access to work or care.",
             vi="Tàu có thể thay chuyến bay trên những tuyến ngắn hơn "
                "và thay thế được, còn họp từ xa và những chuyến đi "
                "dài hơn nhưng ít thường xuyên hơn có thể thay nhiều "
                "chuyến bay đường dài mà không tước khả năng đi làm "
                "hay chăm sóc của ai.",
             words=["shorter, substitutable routes",
                    "less frequent trips", "long-distance flights"],
             route="primary")
    # de71 largely_disagree: instead-of-restricting-cars framing
    set_slot(2025, "de71", "largely_disagree", "body2", "b2s1",
             en="However, I largely disagree with discouraging "
                "non-essential flights instead of restricting car "
                "use, as cars remain a major source of emissions and "
                "must also be regulated directly.",
             vi="Tuy nhiên, tôi phần lớn không đồng ý với việc hạn "
                "chế các chuyến bay không thiết yếu thay vì hạn chế "
                "sử dụng ô tô, vì ô tô vẫn là nguồn phát thải lớn và "
                "cũng phải được điều tiết trực tiếp.",
             words=["instead of restricting car use",
                    "regulated directly"])
    set_slot(2025, "de71", "largely_disagree", "body2",
             "b2p2_de71_largely_disagree_body2_primary_cons1",
             en="Because everyday car journeys happen far more often "
                "than flights, cutting their emissions reduces the "
                "total that discouraging flights instead of "
                "restricting cars would leave untouched.",
             vi="Vì chuyến đi ô tô hằng ngày diễn ra thường xuyên hơn "
                "nhiều so với chuyến bay, cắt giảm phát thải của chúng "
                "giảm tổng lượng mà việc hạn chế chuyến bay thay vì "
                "hạn chế ô tô sẽ bỏ sót.",
             words=["everyday car journeys",
                    "instead of restricting cars"],
             route="primary")

    # de54 integrated b1s5: mechanism-illustrating example
    set_slot(2025, "de54", "integrated", "body1", "b1s5",
             en="For example, a local design firm working with a "
                "foreign manufacturer can combine knowledge of local "
                "materials with overseas technology to create a "
                "product neither side would have developed alone, "
                "gaining both new customers and new skills.",
             vi="Ví dụ, một công ty thiết kế địa phương hợp tác với "
                "nhà sản xuất nước ngoài có thể kết hợp hiểu biết về "
                "vật liệu địa phương với công nghệ từ nước ngoài để "
                "tạo sản phẩm mà không bên nào tự phát triển được, "
                "qua đó có thêm cả khách hàng mới lẫn kỹ năng mới.",
             words=["combine knowledge of local materials with "
                    "overseas technology", "new customers and new "
                    "skills"],
             route="primary")
    # de54 view_b conclusion: develop lack-support condition,
    # remove fairer-terms condition
    set_slot(2025, "de54", "view_b_stronger", "conclusion",
             "conclusion",
             en="For these reasons, I give greater weight to the risk "
                "to national identity: expanding international contact "
                "can weaken local languages, skills and traditions "
                "when they receive too little support, so protecting "
                "those practices matters more than simply expanding "
                "contact further.",
             vi="Vì những lý do ấy, tôi coi trọng hơn nguy cơ đối với "
                "bản sắc dân tộc: mở rộng giao lưu quốc tế có thể làm "
                "suy yếu ngôn ngữ, kỹ năng và truyền thống địa phương "
                "khi chúng không được hỗ trợ thích đáng, vì vậy bảo vệ "
                "những thực hành ấy quan trọng hơn việc chỉ mở rộng "
                "giao lưu thêm.",
             words=["greater weight to the risk to national identity",
                    "receive too little support"])

    # de65 largely_disagree: degree + meaningless proposition
    set_slot(2025, "de65", "largely_disagree", "intro", "intro2",
             en="While I acknowledge that meaningful work clearly "
                "contributes to personal fulfilment, I largely "
                "disagree that work is the most important element in "
                "life and that life is meaningless without a "
                "satisfying career, because health, relationships and "
                "personal values are equally or more essential.",
             vi="Dù thừa nhận công việc có ý nghĩa rõ ràng góp phần "
                "vào sự thỏa mãn cá nhân, tôi phần lớn không đồng ý "
                "rằng công việc là yếu tố quan trọng nhất trong đời và "
                "cuộc sống vô nghĩa nếu không có sự nghiệp thỏa đáng, "
                "vì sức khỏe, các mối quan hệ và giá trị cá nhân thiết "
                "yếu ngang bằng hoặc hơn.",
             words=["largely disagree", "life is meaningless without "
                    "a satisfying career", "personal values"])
    set_slot(2025, "de65", "largely_disagree", "conclusion",
             "conclusion",
             en="I largely disagree that work is the most important "
                "element in life and that life is meaningless without "
                "a satisfying career: health, relationships and "
                "personal values are equally or more essential, and "
                "they can give life meaning even when work is not "
                "satisfying.",
             vi="Tôi phần lớn không đồng ý rằng công việc là yếu tố "
                "quan trọng nhất trong đời và cuộc sống vô nghĩa nếu "
                "không có sự nghiệp thỏa đáng: sức khỏe, các mối quan "
                "hệ và giá trị cá nhân thiết yếu ngang bằng hoặc hơn, "
                "và chúng có thể tạo ý nghĩa cho cuộc sống ngay cả khi "
                "công việc không thỏa đáng.",
             words=["largely disagree", "meaningless without a "
                    "satisfying career", "give life meaning"])

    # de9 largely_disagree b2s1: near-complete, not complete
    set_slot(2025, "de9", "largely_disagree", "body2", "b2s1",
             en="However, I believe aiming for near-complete food "
                "self-sufficiency — producing almost all food "
                "domestically and importing as little as possible — "
                "can be impractical or uneconomic in many countries.",
             vi="Tuy nhiên, tôi cho rằng mục tiêu tự cung tự cấp lương "
                "thực gần như hoàn toàn — sản xuất gần như toàn bộ "
                "lương thực trong nước và nhập khẩu càng ít càng tốt — "
                "có thể không thực tế hoặc không hiệu quả về kinh tế "
                "ở nhiều quốc gia.",
             words=["near-complete food self-sufficiency",
                    "importing as little as possible"])

    # de111 default body2: add individual/family solutions
    set_slot(2025, "de111", "default", "body2", "b2s4",
             en="Individuals and families also need to protect time "
                "outside work by setting boundaries on availability, "
                "sharing caring duties and planning rest, which can "
                "also improve retention and productivity.",
             vi="Cá nhân và gia đình cũng cần bảo vệ thời gian ngoài "
                "công việc bằng cách đặt giới hạn cho việc luôn sẵn "
                "sàng, chia sẻ trách nhiệm chăm sóc và lên kế hoạch "
                "nghỉ ngơi, điều này cũng có thể cải thiện giữ chân "
                "nhân sự và năng suất.",
             words=["Individuals and families",
                    "setting boundaries on availability",
                    "sharing caring duties"],
             route="primary")
    set_slot(2025, "de111", "default", "body2",
             "b2g7_n21_de111_default_body2_distinct_5",
             en="More reliable schedules then give employees room to "
                "plan recovery, relationships and caring obligations, "
                "while individuals and families can set boundaries on "
                "availability and share caring duties more fairly.",
             vi="Lịch làm đáng tin cậy hơn giúp nhân viên chủ động "
                "nghỉ ngơi, duy trì quan hệ và thực hiện trách nhiệm "
                "chăm sóc, đồng thời cá nhân và gia đình có thể đặt "
                "giới hạn cho việc luôn sẵn sàng và chia sẻ trách "
                "nhiệm chăm sóc công bằng hơn.",
             words=["individuals and families",
                    "set boundaries on availability",
                    "share caring duties"],
             route="g7_n21_de111_body2_distinct_development")
    set_label(2025, "de111", "default", "body2", "primary",
              "Chính — thay đổi cách tổ chức công việc, đồng thời "
              "cá nhân và gia đình đặt giới hạn, chia sẻ chăm sóc")
    set_label(2025, "de111", "default", "body2",
              "g7_n21_de111_body2_distinct_development",
              "Thay thế — chính sách linh hoạt, bảo vệ thời gian "
              "nghỉ, cá nhân và gia đình đặt giới hạn")

    # de75 view_b body2: teaching-quality mechanism
    set_slot(2025, "de75", "view_b_stronger", "body2", "b2s2",
             en="Effective teaching matters because a teacher who "
                "sequences input, checks understanding and gives "
                "targeted feedback can create frequent, purposeful "
                "practice for the whole class, and much further "
                "practice can happen outside the classroom.",
             vi="Giảng dạy hiệu quả quan trọng vì giáo viên sắp xếp "
                "nội dung theo trình tự, kiểm tra mức độ hiểu và đưa "
                "phản hồi có trọng tâm có thể tạo luyện tập thường "
                "xuyên, có mục đích cho cả lớp, và nhiều luyện tập "
                "thêm có thể diễn ra ngoài lớp học.",
             words=["sequences input", "checks understanding",
                    "targeted feedback"])
    set_label(2025, "de75", "view_b_stronger", "body2", "primary",
              "Chính — giáo viên sắp xếp nội dung, kiểm tra hiểu, "
              "phản hồi có trọng tâm; học viên tự bổ sung ngoài lớp")

    # this-essay meta: 6 slots corpus-wide
    set_slot(2025, "de76", "default", "intro", "intro1",
             en="Businesses use a variety of methods to increase "
                "their sales, from discounts and loyalty programmes "
                "to wider distribution and advertising.",
             vi="Doanh nghiệp dùng nhiều phương pháp để tăng doanh "
                "số, từ giảm giá và chương trình khách hàng thân thiết "
                "đến mở rộng phân phối và quảng cáo.",
             words=["variety of methods", "loyalty programmes",
                    "wider distribution"])
    set_slot(2025, "de98", "default", "intro", "intro2",
             en="I argue that the arts reveal inner experience and "
                "shared meaning in ways that factual explanation "
                "alone cannot.",
             vi="Tôi cho rằng nghệ thuật hé lộ trải nghiệm nội tâm và "
                "ý nghĩa chung theo cách mà chỉ giải thích sự kiện "
                "không thể làm được.",
             words=["inner experience", "shared meaning"])
    set_slot(2025, "de100", "default", "intro", "intro1",
             en="In many countries, quality of life in large cities "
                "is getting worse, with housing, services and daily "
                "journeys all under growing pressure.",
             vi="Ở nhiều nước, chất lượng sống ở các thành phố lớn "
                "đang xấu đi, khi nhà ở, dịch vụ và hành trình hằng "
                "ngày đều chịu áp lực ngày càng tăng.",
             words=["quality of life in large cities",
                    "under growing pressure"])
    set_slot(2025, "de100", "default", "intro", "intro2",
             en="I argue that quality of life in large cities is "
                "worsening because population growth outpaces housing "
                "and services while car-dependent planning lengthens "
                "journeys, and that planning reform, public-service "
                "investment and jobs beyond the largest cities can "
                "address both causes.",
             vi="Tôi cho rằng chất lượng sống ở các thành phố lớn "
                "đang xấu đi vì dân số tăng nhanh hơn nhà ở và dịch "
                "vụ, đồng thời quy hoạch phụ thuộc ô tô kéo dài hành "
                "trình; cải cách quy hoạch, đầu tư dịch vụ công và "
                "việc làm ngoài các thành phố lớn nhất có thể xử lý "
                "cả hai nguyên nhân.",
             words=["both causes", "car-dependent planning "
                    "lengthens"])
    set_slot(2025, "de101", "default", "intro", "intro1",
             en="In education and employment, some people work harder "
                "than others; why they do so, and whether working "
                "hard is always a good thing, are separate questions.",
             vi="Trong giáo dục và việc làm, một số người làm việc "
                "chăm hơn người khác; vì sao họ như vậy, và liệu làm "
                "việc chăm có luôn là điều tốt hay không, là hai câu "
                "hỏi riêng.",
             words=["work harder than others",
                    "always a good thing"])

    # de42 minors: anyone / decisive coherence
    set_slot(2025, "de42", "view_a_stronger", "body2", "b2s1",
             en="I believe anyone can create art and develop "
                "artistic skills through sustained practice and "
                "creative experience, although levels of achievement "
                "may differ.",
             vi="Tôi tin bất cứ ai cũng có thể sáng tạo nghệ thuật và "
                "phát triển kỹ năng nghệ thuật qua luyện tập bền bỉ và "
                "trải nghiệm sáng tạo, dù mức độ thành tựu có thể "
                "khác nhau.",
             words=["anyone can create art", "sustained practice"],
             route="g7_10_alt")
    set_slot(2025, "de42", "view_b_stronger", "intro", "intro2",
             en="While some argue that anyone can develop artistic "
                "ability through dedication and practice, I believe "
                "natural aptitude plays a substantial role in "
                "exceptional artistic achievement, although training "
                "still improves skill.",
             vi="Dù một số người cho rằng bất cứ ai cũng có thể phát "
                "triển khả năng nghệ thuật bằng nỗ lực và luyện tập, "
                "tôi tin năng khiếu tự nhiên đóng vai trò đáng kể đối "
                "với thành tựu nghệ thuật xuất sắc, dù đào tạo vẫn cải "
                "thiện kỹ năng.",
             words=["natural aptitude", "substantial role"])
    set_slot(2025, "de42", "integrated", "intro", "intro2",
             en="Artistic skill can be developed by anyone through "
                "instruction and practice, although natural aptitude "
                "still affects how quickly and how far individuals "
                "progress; artistic ability is therefore neither "
                "wholly innate nor equally distributed.",
             vi="Bất cứ ai cũng có thể phát triển kỹ năng nghệ thuật "
                "nhờ hướng dẫn và luyện tập, dù năng khiếu bẩm sinh "
                "vẫn ảnh hưởng đến tốc độ và mức độ tiến bộ; vì vậy, "
                "khả năng nghệ thuật không hoàn toàn bẩm sinh cũng "
                "không được phân bố đồng đều.",
             words=["developed by anyone", "natural aptitude"])


def exacts_2026():
    # de11 largely_agree: defend general schools-no-longer-necessary
    set_slot(2026, "de11", "largely_agree", "intro", "intro2",
             en="Although schools can provide direct guidance and "
                "social contact, I largely agree that schools are no "
                "longer necessary because children can access "
                "information online and study just as effectively at "
                "home through structured lessons, feedback and "
                "organised peer contact.",
             vi="Dù trường học có thể cung cấp hướng dẫn trực tiếp và "
                "tiếp xúc xã hội, tôi phần lớn đồng ý rằng trường học "
                "không còn cần thiết vì trẻ có thể truy cập thông tin "
                "trực tuyến và học tại nhà hiệu quả tương đương nhờ "
                "bài học có cấu trúc, phản hồi và tiếp xúc bạn bè "
                "được tổ chức.",
             words=["schools are no longer necessary",
                    "just as effectively at home"])
    set_slot(2026, "de11", "largely_agree", "body2", "b2s1",
             en="With a planned timetable, responsive teaching and "
                "organised peer activities, home learning can perform "
                "the functions of school in general, rather than "
                "merely supplementing a physical school.",
             vi="Với thời khóa biểu rõ ràng, giảng dạy có phản hồi và "
                "hoạt động nhóm được tổ chức, học tại nhà có thể đảm "
                "nhiệm các chức năng của trường học nói chung, chứ "
                "không chỉ bổ sung cho một trường học trực tiếp.",
             words=["perform the functions of school",
                    "organised peer activities"])
    set_slot(2026, "de11", "largely_agree", "body2", "b2s2",
             en="Online explanations allow children to revisit "
                "difficult material, while regular assessments and "
                "live feedback check understanding rather than "
                "assuming that watching a lesson means learning it.",
             vi="Bài giảng trực tuyến cho phép trẻ xem lại phần khó, "
                "còn đánh giá định kỳ và phản hồi trực tiếp kiểm tra "
                "mức độ hiểu thay vì cho rằng xem bài giảng là đã học "
                "được.",
             words=["revisit difficult material",
                    "regular assessments and live feedback"])
    set_slot(2026, "de11", "largely_agree", "conclusion",
             "conclusion",
             en="I largely agree that schools are no longer "
                "necessary: with structured lessons, timely feedback "
                "and regular peer contact, children can learn just as "
                "effectively at home. Direct guidance and social "
                "contact are benefits of schools, but they do not "
                "make physical schools necessary.",
             vi="Tôi phần lớn đồng ý rằng trường học không còn cần "
                "thiết: nhờ bài học có cấu trúc, phản hồi đúng lúc và "
                "tiếp xúc bạn bè thường xuyên, trẻ có thể học tại nhà "
                "hiệu quả tương đương. Hướng dẫn trực tiếp và tiếp xúc "
                "xã hội là lợi ích của trường học, nhưng chúng không "
                "khiến trường học trực tiếp trở nên cần thiết.",
             words=["schools are no longer necessary",
                    "just as effectively at home"])
    # de11 completely_disagree body2: safeguarding/socialisation/
    # routines development chain (both routes)
    set_slot(2026, "de11", "completely_disagree", "body2",
             "b2_six_p_branch",
             en="Daily socialisation with classmates from different "
                "backgrounds teaches children to cooperate, resolve "
                "disagreements and recognise how their behaviour "
                "affects others.",
             vi="Xã hội hóa hằng ngày với bạn học từ nhiều hoàn cảnh "
                "khác nhau dạy trẻ hợp tác, giải quyết bất đồng và "
                "nhận ra hành vi của mình ảnh hưởng đến người khác như "
                "thế nào.",
             words=["Daily socialisation", "resolve disagreements"],
             route="primary")
    set_slot(2026, "de11", "completely_disagree", "body2",
             "b2_six_p_detail",
             en="Supervised routines — arriving on time, following a "
                "timetable and completing tasks alongside others — "
                "build independence and self-regulation through "
                "repeated daily practice.",
             vi="Nếp sinh hoạt có giám sát — đến đúng giờ, theo thời "
                "khóa biểu và hoàn thành nhiệm vụ cùng người khác — "
                "xây dựng tính tự lập và tự điều chỉnh qua thực hành "
                "hằng ngày lặp lại.",
             words=["Supervised routines", "independence and "
                    "self-regulation"],
             route="primary")
    set_slot(2026, "de11", "completely_disagree", "body2",
             "b2_six_p_result",
             en="Together, safeguarding by adults outside the family, "
                "daily socialisation and supervised routines develop "
                "children in ways that home study cannot be relied on "
                "to reproduce for every child.",
             vi="Cùng nhau, việc bảo vệ trẻ bởi người lớn ngoài gia "
                "đình, xã hội hóa hằng ngày và nếp sinh hoạt có giám "
                "sát phát triển trẻ theo những cách mà học tại nhà "
                "không thể được tin cậy là sẽ tái tạo cho mọi trẻ.",
             words=["safeguarding by adults outside the family",
                    "daily socialisation and supervised routines"],
             route="primary")
    set_slot(2026, "de11", "completely_disagree", "body2",
             "b2_six_a_branch",
             en="Regular supervised routines also give children "
                "repeated practice in punctuality, turn-taking and "
                "completing shared tasks with classmates.",
             vi="Nếp sinh hoạt đều đặn có giám sát cũng cho trẻ luyện "
                "tập lặp lại về đúng giờ, chờ lượt và hoàn thành nhiệm "
                "vụ chung với bạn học.",
             words=["supervised routines", "punctuality, turn-taking"],
             route="alternative")
    set_slot(2026, "de11", "completely_disagree", "body2",
             "b2_six_a_detail",
             en="For example, a child who must arrive for registration, "
                "move between lessons and finish group work by a "
                "shared deadline practises organising time around "
                "other people every school day.",
             vi="Ví dụ, một trẻ phải đến điểm danh, chuyển giữa các "
                "tiết học và hoàn thành bài nhóm trước hạn chung sẽ "
                "luyện sắp xếp thời gian quanh người khác mỗi ngày "
                "đến trường.",
             words=["shared deadline", "organising time around other "
                    "people"],
             route="alternative")
    set_slot(2026, "de11", "completely_disagree", "body2",
             "b2_six_a_result",
             en="These repeated social and routine demands, combined "
                "with safeguarding by adults who see each child "
                "regularly, are part of how schools develop children "
                "beyond delivering information.",
             vi="Những yêu cầu xã hội và nếp sinh hoạt lặp lại này, "
                "kết hợp với việc bảo vệ trẻ bởi người lớn gặp mỗi trẻ "
                "thường xuyên, là một phần cách trường học phát triển "
                "trẻ vượt ra ngoài việc truyền đạt thông tin.",
             words=["social and routine demands",
                    "safeguarding by adults"],
             route="alternative")
    set_label(2026, "de11", "completely_disagree", "body2", "primary",
              "Chính — bảo vệ trẻ, xã hội hóa hằng ngày và nếp sinh "
              "hoạt có giám sát phát triển trẻ")
    set_label(2026, "de11", "completely_disagree", "body2",
              "alternative",
              "Thay thế — nếp sinh hoạt có giám sát luyện đúng giờ, "
              "chờ lượt và làm việc chung")

    # de61 largely_disagree head: reject annual expectation
    set_slot(2026, "de61", "largely_disagree", "body2", "b2s1",
             en="Expecting parents to take a course every year to "
                "ensure a happy family life is excessive because "
                "family needs vary and attendance does not ensure "
                "that outcome.",
             vi="Kỳ vọng cha mẹ học một khóa mỗi năm để bảo đảm đời "
                "sống gia đình hạnh phúc là quá mức vì nhu cầu gia "
                "đình khác nhau và việc tham dự không bảo đảm kết quả "
                "đó.",
             words=["Expecting parents to take a course every year",
                    "attendance does not ensure that outcome"])
    set_slot(2026, "de61", "largely_disagree", "body2",
             "b2_six_a_branch",
             en="Expecting attendance every year can impose different "
                "costs on parents with different schedules.",
             vi="Kỳ vọng tham dự mỗi năm có thể đặt chi phí khác "
                "nhau lên cha mẹ có lịch khác nhau.",
             words=["Expecting attendance every year",
                    "different schedules"],
             route="editorial_2026_alternative")
    set_label(2026, "de61", "largely_disagree", "body2",
              "editorial_2026_alternative",
              "Thay thế — kỳ vọng dự mỗi năm có thể đặt chi phí khác "
              "nhau lên cha mẹ có lịch khác nhau")
    # de61 largely_agree b1s1 VI: remove added clause, align EN
    set_slot(2026, "de61", "largely_agree", "body1", "b1s1",
             vi="Phải thừa nhận rằng khóa học chung lặp đi lặp lại có "
                "thể không hữu ích nếu nó bỏ qua hoàn cảnh thay đổi "
                "của mỗi gia đình.")

    # de12 completely_disagree conclusion: restore more beneficial
    set_slot(2026, "de12", "completely_disagree", "conclusion",
             "conclusion",
             en="I completely disagree that money spent on "
                "developing technology for space exploration is not "
                "justified because there are more beneficial ways to "
                "spend it. Its reusable research tools and teaching "
                "resources can provide benefits that justify the "
                "spending.",
             vi="Tôi hoàn toàn không đồng ý rằng tiền chi cho phát "
                "triển công nghệ khám phá vũ trụ là không chính đáng "
                "vì có những cách chi tiêu có lợi hơn. Công cụ nghiên "
                "cứu và tài nguyên giảng dạy dùng lại được của nó có "
                "thể mang lại lợi ích biện minh cho khoản chi.",
             words=["more beneficial ways to spend it",
                    "reusable research tools"])

    # de100 largely_agree conclusion: should-provide verdict
    set_slot(2026, "de100", "largely_agree", "conclusion",
             "conclusion",
             en="I largely agree that governments should provide "
                "free public transport 24 hours a day, seven days a "
                "week to reduce traffic congestion, with lower "
                "overnight frequency where demand is thin and stable "
                "funding preserving frequency at busy times.",
             vi="Tôi phần lớn đồng ý rằng chính phủ nên cung cấp giao "
                "thông công cộng miễn phí 24 giờ một ngày, bảy ngày "
                "một tuần để giảm ùn tắc giao thông, với tần suất ban "
                "đêm thấp hơn nơi nhu cầu ít và kinh phí ổn định bảo "
                "đảm tần suất giờ đông khách.",
             words=["should provide free public transport",
                    "24 hours a day, seven days a week"])

    # de138 view_b conclusion: explicit oppose / wastes time
    set_slot(2026, "de138", "view_b_stronger", "conclusion",
             "conclusion",
             en="On balance, I oppose making international news a "
                "separate subject because it wastes valuable time "
                "that core learning needs, even though international "
                "news can broaden students' awareness within "
                "existing lessons.",
             vi="Xét tổng thể, tôi phản đối biến tin tức quốc tế "
                "thành môn riêng vì việc đó lãng phí thời gian quý "
                "báu mà kiến thức cốt lõi cần, dù tin quốc tế có thể "
                "mở rộng nhận thức của học sinh trong các bài học "
                "hiện có.",
             words=["oppose making international news a separate "
                    "subject", "wastes valuable time"])
    # de138 view_a b1s1: tautology rewrite
    set_slot(2026, "de138", "view_a_stronger", "body1", "b1s1",
             en="Critics argue that timetable time spent on rapidly "
                "changing international events would be better used "
                "for the core skills pupils need in other subjects.",
             vi="Người phê phán cho rằng thời lượng học dành cho các "
                "sự kiện quốc tế thay đổi nhanh sẽ hữu ích hơn nếu "
                "dùng cho những kỹ năng cốt lõi học sinh cần ở các "
                "môn khác.",
             words=["timetable time", "core skills"])

    # de33 both conclusions VI: vì, not khi, matching EN because
    set_slot(2026, "de33", "positive", "conclusion", "conclusion",
             vi="Tôi coi khác biệt về cách tham gia chủ yếu tích cực "
                "vì trẻ có thể lựa chọn mức độ nghiêm túc khi chơi "
                "thể thao. Thi đấu ghi nhận luyện tập và kiên trì, "
                "còn thể thao giải trí giúp trẻ khác vận động mà "
                "không chịu cùng áp lực thành tích.")
    set_slot(2026, "de33", "negative", "conclusion", "conclusion",
             vi="Tôi coi xu hướng chủ yếu tiêu cực vì tập nghiêm túc "
                "lấn các cách chơi khác và trẻ thấy khó giảm mức tham "
                "gia. Tập có tổ chức phát triển kỹ năng, nhưng lợi "
                "ích kém thuyết phục nếu giữ chỗ trong đội quan trọng "
                "hơn tiếp tục yêu thích thể thao.")

    # de72 integrated vs view_b: integrated = combine both
    set_slot(2026, "de72", "integrated", "intro", "intro2",
             en="In my view, the two sources complement each other: "
                "workplace relationships provide daily contact and "
                "trust built through collaboration, while friendships "
                "outside work provide independence and continuity "
                "when jobs change; neither needs to replace the "
                "other.",
             vi="Theo tôi, hai nguồn này bổ sung cho nhau: quan hệ "
                "nơi làm việc tạo tiếp xúc hằng ngày và niềm tin xây "
                "qua hợp tác, còn tình bạn ngoài công việc tạo sự độc "
                "lập và gắn kết bền vững khi thay đổi việc làm; không "
                "nguồn nào cần thay thế nguồn kia.",
             words=["complement each other", "independence and "
                    "continuity"])
    set_slot(2026, "de72", "integrated", "conclusion", "conclusion",
             en="Overall, the best approach combines both: collegial "
                "relationships enrich working life through daily "
                "contact, while a social life outside work remains "
                "resilient when jobs, teams or workplace hierarchies "
                "change.",
             vi="Nhìn chung, cách tốt nhất là kết hợp cả hai: quan hệ "
                "đồng nghiệp làm giàu đời sống lao động qua tiếp xúc "
                "hằng ngày, còn đời sống xã hội ngoài công việc vẫn "
                "bền vững khi công việc, đội nhóm hay thứ bậc nơi làm "
                "việc thay đổi.",
             words=["combines both", "daily contact"])
    # de72 view_a: body order matches intro (workplace first).
    # Swap the bodies, then remap slot keys (b1<->b2) and the
    # section field so body1 holds b1* workplace records and
    # body2 holds b2* outside-work records.  Handles all three
    # states idempotently: pre-swap, swapped-but-unremapped
    # (b2* keys under body1), and final (no-op).
    sv = DATA["2026.json"]["de72"]["stances"]["view_a_stronger"]
    _first = next(iter(sv["body1"]["primary"].values()))["en"]
    if "social life outside work" in _first:
        sv["body1"], sv["body2"] = sv["body2"], sv["body1"]
        labels = sv.get("route_labels", {})
        if "body1" in labels and "body2" in labels:
            labels["body1"], labels["body2"] = (labels["body2"],
                                                labels["body1"])
        counts["de72_view_a_body_order_swapped"] += 1
    for sec, prefix in (("body1", "b1"), ("body2", "b2")):
        for rt, slots in list(sv[sec].items()):
            remapped = {}
            for slot, rec in slots.items():
                new_slot = re.sub(r"^b[12]", prefix, slot)
                if new_slot != slot or rec.get("section") != sec:
                    counts["de72_view_a_slot_remapped"] += 1
                    for field in ("en", "vi"):
                        envi_changes.append(
                            (f"2026.json/de72/stances/view_a_stronger/"
                             f"{sec}/{rt}/{new_slot}", field))
                rec["section"] = sec
                remapped[new_slot] = rec
            sv[sec][rt] = remapped

    # de113 largely_agree: rebut environmental damage, body2 employees
    set_slot(2026, "de113", "largely_agree", "body2", "b2s1",
             en="Relocating large companies, factories and their "
                "employees to the countryside can reduce pressure on "
                "major cities by distributing jobs and housing demand "
                "more widely.",
             vi="Di dời các công ty lớn, nhà máy và nhân viên của "
                "chúng về nông thôn có thể giảm áp lực lên các thành "
                "phố lớn bằng cách phân bố việc làm và nhu cầu nhà ở "
                "rộng hơn.",
             words=["companies, factories and their employees",
                    "distributing jobs and housing demand"])
    set_slot(2026, "de113", "largely_agree", "body2", "b2s2",
             en="If employees move with their jobs to regional "
                "towns, fewer workers need to commute into one "
                "congested centre and housing demand shifts with "
                "them; environmental damage need not simply be "
                "transferred if sites use existing industrial land, "
                "rail links and enforceable pollution controls.",
             vi="Nếu nhân viên chuyển theo việc làm tới các thị trấn "
                "vùng, ít lao động phải đi vào một trung tâm ùn tắc "
                "và nhu cầu nhà ở cũng dịch chuyển theo họ; thiệt hại "
                "môi trường không nhất thiết chỉ bị chuyển đi nếu địa "
                "điểm dùng đất công nghiệp hiện có, kết nối đường sắt "
                "và kiểm soát ô nhiễm có thể thực thi.",
             words=["employees move with their jobs",
                    "environmental damage need not simply be "
                    "transferred", "pollution controls"])

    # de97 largely_disagree antecedent; completely_disagree
    # remove connectivity condition
    set_slot(2026, "de97", "largely_disagree", "intro", "intro2",
             en="Although mobile devices can interrupt face-to-face "
                "interaction, I largely disagree that the "
                "disadvantages of communication technology outweigh "
                "its advantages, because timely updates help people "
                "coordinate plans and stay close to people who live "
                "far away.",
             vi="Dù thiết bị di động có thể làm gián đoạn tương tác "
                "trực tiếp, tôi phần lớn không đồng ý rằng bất lợi "
                "của công nghệ giao tiếp lớn hơn lợi ích của nó, vì "
                "thông tin kịp thời giúp mọi người phối hợp kế hoạch "
                "và giữ quan hệ với người sống xa.",
             words=["disadvantages of communication technology",
                    "timely updates"])
    set_slot(2026, "de97", "completely_disagree", "body2", "b2s2",
             en="A smartphone can connect users to banking, health "
                "information, education and markets without travelling "
                "to a nearby facility.",
             vi="Điện thoại thông minh có thể cho người dùng tiếp cận "
                "ngân hàng, thông tin sức khỏe, giáo dục và thị "
                "trường mà không cần đi tới cơ sở gần đó.",
             words=["connect users to banking",
                    "without travelling to a nearby facility"])

    # de132 integrated: growth, not development; view_b conclusion
    # non sequitur fix
    set_slot(2026, "de132", "integrated", "intro", "intro2",
             en="Poor societies need economic growth where jobs and "
                "essential services are scarce, but growth is only "
                "one way to reduce hunger and poverty. Its gains "
                "should be directed towards unmet needs, and projects "
                "that destroy the resources people live on should be "
                "stopped.",
             vi="Xã hội nghèo cần tăng trưởng kinh tế ở nơi thiếu "
                "việc làm và dịch vụ thiết yếu, nhưng tăng trưởng chỉ "
                "là một cách giảm đói nghèo. Thành quả tăng trưởng "
                "cần hướng đến những nhu cầu chưa được đáp ứng, và các "
                "dự án phá hủy nguồn sống của người dân nên bị dừng "
                "lại.",
             words=["economic growth", "unmet needs"])
    set_slot(2026, "de132", "view_b_stronger", "conclusion",
             "conclusion",
             en="I give priority to stopping forms of growth that "
                "undermine livelihoods through lasting environmental "
                "damage. Higher output can help reduce hardship, but "
                "it provides a poor measure of progress where people "
                "lose access to the land or water they rely on. Nor "
                "is growth the only route out of poverty: "
                "redistribution, public services and protecting land "
                "and water can reduce poverty directly while "
                "preserving the livelihoods people already depend on.",
             vi="Tôi ưu tiên dừng kiểu tăng trưởng làm hại sinh kế "
                "qua tổn thất môi trường lâu dài. Sản lượng cao giúp "
                "giảm khó khăn, nhưng đo tiến bộ kém nếu người ta mất "
                "đất hay nước họ dựa vào. Tăng trưởng cũng không phải "
                "con đường duy nhất thoát nghèo: phân phối lại, dịch "
                "vụ công và bảo vệ đất, nước có thể giảm nghèo trực "
                "tiếp đồng thời giữ được sinh kế mà người dân đang "
                "dựa vào.",
             words=["lasting environmental damage",
                    "the only route out of poverty",
                    "reduce poverty directly"])

    # de147: focus-more answered explicitly
    set_slot(2026, "de147", "default", "intro", "intro2",
             en="News is important because it informs citizens about "
                "events that affect their decisions. Negative stories "
                "dominate because threats attract human attention, "
                "but news organisations should focus more on positive "
                "stories than they do now, balancing necessary "
                "reporting of problems with credible positive "
                "developments.",
             vi="Tin tức quan trọng vì cung cấp cho công dân thông "
                "tin về những sự kiện ảnh hưởng đến quyết định của "
                "họ. Tin tiêu cực chiếm ưu thế vì mối đe dọa thu hút "
                "sự chú ý, nhưng cơ quan báo chí nên tập trung nhiều "
                "hơn vào những câu chuyện tích cực so với hiện nay, "
                "cân bằng việc đưa tin cần thiết về vấn đề với những "
                "tiến triển tích cực đáng tin cậy.",
             words=["focus more on positive stories",
                    "credible positive developments"])
    set_slot(2026, "de147", "default", "body2", "b2s1",
             en="Negative events often attract attention because "
                "they signal urgent risks; nevertheless, newsrooms "
                "should focus more on positive stories, including "
                "credible positive developments that help audiences "
                "understand possible responses.",
             vi="Sự kiện tiêu cực thường thu hút chú ý vì báo hiệu "
                "nguy cơ cấp bách; tuy vậy, tòa soạn nên tập trung "
                "nhiều hơn vào những câu chuyện tích cực, gồm những "
                "tiến triển tích cực đáng tin cậy giúp công chúng "
                "hiểu các cách ứng phó.",
             words=["focus more on positive stories",
                    "credible positive developments"])
    set_slot(2026, "de147", "default", "conclusion", "conclusion",
             en="News remains vital for informed citizenship, but "
                "coverage becomes disproportionately negative because "
                "threats attract attention; news organisations should "
                "therefore focus more on positive stories than they "
                "do now, without suppressing necessary reporting of "
                "problems.",
             vi="Tin tức vẫn thiết yếu cho công dân có hiểu biết, "
                "nhưng tin tiêu cực chiếm tỷ lệ quá lớn vì mối đe dọa "
                "thu hút sự chú ý; do đó các tổ chức tin tức nên tập "
                "trung nhiều hơn vào những câu chuyện tích cực so với "
                "hiện nay, mà không che giấu việc đưa tin cần thiết "
                "về vấn đề.",
             words=["focus more on positive stories",
                    "disproportionately negative"])

    # de155 largely_disagree b1s1: natural gerund-free subject
    set_slot(2026, "de155", "largely_disagree", "body1", "b1s1",
             en="Admittedly, large pieces of public art such as "
                "sculptures can benefit shared spaces through "
                "cultural identity and visual interest as well as "
                "purely functional infrastructure.",
             vi="Phải thừa nhận rằng các tác phẩm nghệ thuật công "
                "cộng lớn như tượng điêu khắc có thể đem lại lợi ích "
                "cho không gian chung qua bản sắc văn hóa và giá trị "
                "thị giác bên cạnh hạ tầng thuần chức năng.",
             words=["large pieces of public art",
                    "cultural identity and visual interest"])

    # this-essay meta, sixth slot
    set_slot(2026, "de101", "default", "intro", "intro1",
             en="Public transport fares keep rising, raising "
                "questions about why this is happening and how the "
                "problem can be addressed.",
             vi="Giá vé giao thông công cộng liên tục tăng, đặt ra "
                "câu hỏi vì sao điều này xảy ra và cách giải quyết "
                "vấn đề.",
             words=["fares keep rising",
                    "how the problem can be addressed"])


# ------------------------------------------------- conclusion degree
# Manual propositions where intro2 has no that/with proposition or
# only a pronoun antecedent (restatement must stand alone).
DEGREE_MANUAL = {
    (2025, "de2", "largely_disagree"): (
        "I largely disagree that traditional games are inherently "
        "better than modern games.",
        "Tôi phần lớn không đồng ý rằng trò chơi truyền thống vốn dĩ "
        "tốt hơn trò chơi hiện đại."),
    (2025, "de2", "completely_agree"): (
        "I completely agree that traditional games are better than "
        "modern games in helping children develop their abilities.",
        "Tôi hoàn toàn đồng ý rằng trò chơi truyền thống tốt hơn trò "
        "chơi hiện đại trong việc giúp trẻ phát triển năng lực."),
    (2025, "de3", "completely_agree"): (
        "I completely agree that governments should spend more "
        "money on skills and vocational training for practical work "
        "than on university education.",
        "Tôi hoàn toàn đồng ý rằng chính phủ nên chi nhiều tiền hơn "
        "cho đào tạo kỹ năng và đào tạo nghề phục vụ công việc thực "
        "tiễn so với giáo dục đại học."),
    (2025, "de9", "completely_disagree"): (
        "I completely disagree that a country should produce all "
        "its food and import as little as possible.",
        "Tôi hoàn toàn không đồng ý rằng một quốc gia nên sản xuất "
        "toàn bộ lương thực của mình và nhập khẩu càng ít càng tốt."),
    (2025, "de10", "largely_disagree"): (
        "I largely disagree that universities should actively "
        "encourage students to study a wider range of subjects in "
        "addition to their main field.",
        "Tôi phần lớn không đồng ý rằng đại học nên chủ động khuyến "
        "khích sinh viên học nhiều môn hơn ngoài lĩnh vực chính."),
    (2025, "de12", "largely_agree"): (
        "I largely agree that advertising's main purpose is to "
        "stimulate demand, often for products people do not "
        "genuinely need.",
        "Tôi phần lớn đồng ý rằng mục đích chính của quảng cáo là "
        "kích thích nhu cầu, thường là đối với những sản phẩm người "
        "tiêu dùng không thực sự cần."),
    (2025, "de12", "largely_disagree"): (
        "I largely disagree that advertising's main purpose is to "
        "sell unnecessary products.",
        "Tôi phần lớn không đồng ý rằng mục đích chính của quảng cáo "
        "là bán sản phẩm không cần thiết."),
    (2025, "de16", "largely_agree"): (
        "I largely agree that work experience is more useful for "
        "adult life than travel.",
        "Tôi phần lớn đồng ý rằng kinh nghiệm làm việc hữu ích hơn "
        "du lịch cho đời sống trưởng thành."),
    (2025, "de16", "completely_agree"): (
        "I completely agree that work experience is more useful "
        "for adult life than travel.",
        "Tôi hoàn toàn đồng ý rằng kinh nghiệm làm việc hữu ích hơn "
        "du lịch cho đời sống trưởng thành."),
    (2025, "de17", "largely_agree"): (
        "I largely agree that companies should provide sports and "
        "social facilities for local communities, at least where "
        "they are large enough to do so without harming core "
        "operations.",
        "Tôi phần lớn đồng ý rằng các công ty nên cung cấp cơ sở "
        "thể thao và sinh hoạt cộng đồng cho địa phương, ít nhất "
        "khi đủ lớn để làm vậy mà không hại hoạt động cốt lõi."),
    (2025, "de17", "largely_disagree"): (
        "I largely disagree that companies should be expected to "
        "provide sports and social facilities for local "
        "communities.",
        "Tôi phần lớn không đồng ý rằng nên kỳ vọng doanh nghiệp "
        "cung cấp cơ sở thể thao và sinh hoạt cho cộng đồng địa "
        "phương."),
    (2025, "de20", "largely_disagree"): (
        "I largely disagree that intelligence is the most "
        "important leadership quality.",
        "Tôi phần lớn không đồng ý rằng trí tuệ là phẩm chất lãnh "
        "đạo quan trọng nhất."),
    (2025, "de52", "largely_disagree"): (
        "I largely disagree that the disadvantages of "
        "communication technology outweigh its advantages.",
        "Tôi phần lớn không đồng ý rằng bất lợi của công nghệ "
        "truyền thông lớn hơn lợi ích của nó."),
    (2025, "de52", "completely_disagree"): (
        "I completely disagree that the disadvantages of "
        "communication technology outweigh its advantages.",
        "Tôi hoàn toàn không đồng ý rằng bất lợi của công nghệ "
        "truyền thông lớn hơn lợi ích của nó."),
    (2025, "de61", "largely_disagree"): (
        "I largely disagree that being unemployed is preferable to "
        "having a job that brings no satisfaction.",
        "Tôi phần lớn không đồng ý rằng thất nghiệp tốt hơn có một "
        "công việc không mang lại sự hài lòng."),
    (2025, "de69", "largely_disagree"): (
        "I largely disagree with punishing parents for a child's "
        "offence.",
        "Tôi phần lớn không đồng ý việc phạt cha mẹ vì hành vi phạm "
        "tội của con."),
    (2025, "de69", "completely_disagree"): (
        "I completely disagree with punishing parents for their "
        "children's crimes.",
        "Tôi hoàn toàn không đồng ý việc phạt cha mẹ vì tội của con "
        "cái."),
    (2025, "de71", "completely_agree"): (
        "I completely agree with prioritising reductions in "
        "non-essential flights rather than imposing further "
        "restrictions on car use.",
        "Tôi hoàn toàn đồng ý ưu tiên giảm chuyến bay không thiết "
        "yếu thay vì thêm hạn chế dùng ô tô."),
    (2025, "de71", "completely_disagree"): (
        "I completely disagree with reducing flights instead of "
        "addressing car use.",
        "Tôi hoàn toàn không đồng ý với việc chỉ giảm chuyến bay "
        "thay vì xử lý sử dụng ô tô."),
    (2025, "de77", "largely_disagree"): (
        "I largely disagree that only government action can solve "
        "housing shortages.",
        "Tôi phần lớn không đồng ý rằng chỉ hành động của chính phủ "
        "mới giải quyết được tình trạng thiếu nhà ở."),
    (2025, "de86", "largely_disagree"): (
        "I largely disagree that university tuition should be "
        "paid entirely by the state.",
        "Tôi phần lớn không đồng ý rằng nhà nước nên trả toàn bộ "
        "học phí đại học."),
    (2025, "de86", "completely_disagree"): (
        "I completely disagree that university tuition should be "
        "paid entirely by the state.",
        "Tôi hoàn toàn không đồng ý rằng nhà nước nên trả toàn bộ "
        "học phí đại học."),
    (2025, "de91", "completely_agree"): (
        "I completely agree that city centres should be made "
        "largely car-free.",
        "Tôi hoàn toàn đồng ý rằng trung tâm thành phố nên phần "
        "lớn không có ô tô."),
    (2026, "de99", "largely_agree"): (
        "I largely agree that the popularity of fashion and "
        "consumer goods shows that people tend to copy one "
        "another.",
        "Tôi phần lớn đồng ý rằng sự phổ biến của thời trang và "
        "hàng tiêu dùng cho thấy con người có xu hướng bắt chước "
        "nhau."),
    (2026, "de108", "largely_disagree"): (
        "I largely disagree that better education is more "
        "effective than imprisonment.",
        "Tôi phần lớn không đồng ý rằng giáo dục tốt hơn hiệu quả "
        "hơn tù giam."),
    (2026, "de117", "completely_disagree"): (
        "I completely disagree that raising the minimum legal age "
        "for driving is the best way to improve road safety.",
        "Tôi hoàn toàn không đồng ý rằng tăng độ tuổi tối thiểu "
        "hợp pháp lái xe là cách tốt nhất để cải thiện an toàn "
        "đường bộ."),
    (2026, "de127", "largely_disagree"): (
        "I largely disagree that the government should cover the "
        "full tuition costs for all students.",
        "Tôi phần lớn không đồng ý rằng chính phủ nên chi trả toàn "
        "bộ học phí cho mọi sinh viên."),
    (2026, "de131", "largely_disagree"): (
        "I largely disagree that public funds should prioritise "
        "promoting healthy lifestyles rather than treating people "
        "who are already sick.",
        "Tôi phần lớn không đồng ý rằng ngân sách công nên ưu tiên "
        "khuyến khích lối sống lành mạnh thay vì điều trị người đã "
        "mắc bệnh."),
}


def _degree_restatement(year, de, stance, sv):
    if (year, de, stance) in DEGREE_MANUAL:
        return DEGREE_MANUAL[(year, de, stance)]
    deg, verb = stance.split("_")
    i2 = sv["intro"]["intro2"]
    m = re.search(rf"\bI {deg} {verb} (that|with),?\s+(.+)",
                  i2["en"])
    if not m:
        return None
    prop = re.split(r", because | because |; |: |, although |"
                    r", even though |, whereas |, since |, as this |"
                    r", which |\.\s", m.group(2).strip())[0]
    en = f"I {deg} {verb} {m.group(1)} {prop.rstrip('.')}."
    dvi = "phần lớn" if deg == "largely" else "hoàn toàn"
    vvi = "đồng ý" if verb == "agree" else "không đồng ý"
    mv = re.search(rf"tôi {dvi} {vvi}\s+(.+)", i2["vi"], re.I)
    if not mv:
        return None
    prop_vi = re.split(r", vì | vì |; |: |, dù |, trong khi |\.\s",
                       mv.group(1).strip())[0]
    vi = f"Tôi {dvi} {vvi} {prop_vi.rstrip('.')}."
    return en, vi


def fix_conclusion_degree():
    for year in (2025, 2026):
        for de, topic in DATA[f"{year}.json"].items():
            for stance, sv in topic["stances"].items():
                if not stance.startswith(("largely_", "completely_")):
                    continue
                deg, verb = stance.split("_")
                rec = sv["conclusion"]["conclusion"]
                dvi = "phần lớn" if deg == "largely" else "hoàn toàn"
                en_missing = not re.search(rf"\b{deg}\b", rec["en"],
                                           re.I)
                # VI degree word can be a quantifier (phần lớn
                # hoạt động); when EN degree is missing the VI
                # restatement is appended regardless
                vi_missing = en_missing or \
                    dvi not in rec["vi"].lower()
                if not en_missing and not vi_missing:
                    continue
                rest = _degree_restatement(year, de, stance, sv)
                if rest is None:
                    warnings.append(
                        f"degree restatement missing {year} {de} "
                        f"{stance}")
                    continue
                path = (f"{year}.json/{de}/stances/{stance}/"
                        f"conclusion/conclusion")
                if en_missing:
                    _set_field(path, rec, "en",
                               rec["en"].strip() + " " + rest[0])
                if vi_missing and rest[1] not in rec["vi"]:
                    _set_field(path, rec, "vi",
                               rec["vi"].strip() + " " + rest[1])
                cue = f"{deg} {verb}"
                if cue not in rec["words"]:
                    rec["words"] = [cue] + rec["words"]
                counts["conclusion_degree_restated"] += 1


# ------------------------------------------------------------- idea/words
IDEA_META = {
    "Luận điểm chính khớp câu hỏi quan trọng hơn":
        "Giáo dục quan trọng hơn tiến bộ kinh tế vì mở rộng năng "
        "lực con người",
    "Luận điểm chính đúng mục đích chính":
        "Mục đích chính của quảng cáo là tạo ham muốn nhân tạo, "
        "không chỉ cung cấp thông tin",
}
CUE_EXTEND = {
    "viewers copy what": "viewers copy what they see",
    "environmental cost with little":
        "environmental cost with little consumer benefit",
}


def fix_idea_words():
    for path, rec in records():
        if rec["idea"].strip() in IDEA_META:
            rec["idea"] = IDEA_META[rec["idea"].strip()]
            counts["idea_meta_replaced"] += 1
        words = []
        for cue in rec["words"]:
            if cue in CUE_EXTEND and CUE_EXTEND[cue].lower() in \
                    rec["en"].lower():
                cue = CUE_EXTEND[cue]
                counts["words_severed_extended"] += 1
            # general dangling-cue repair (round-23 detector)
            new, kind = _r23.repair_cue(rec["en"], cue)
            if kind:
                counts[f"words_repaired_{kind}"] += 1
                cue = new
            if cue not in words:
                words.append(cue)
        # drop nested duplicates: a cue contained in a longer cue
        out = [c for c in words
               if not any(c != o and c.lower() in o.lower()
                          for o in words)]
        if len(out) < len(words):
            counts["words_nested_dropped"] += len(words) - len(out)
            counts["words_nested_slots"] += 1
        if out and out != rec["words"]:
            rec["words"] = out


# -------------------------------------------------------------- structure
COMPARATIVES = set(
    "easier harder wider narrower older younger smaller larger "
    "bigger stronger weaker faster slower broader cheaper safer "
    "clearer shorter longer stricter poorer richer healthier "
    "happier busier wealthier lonelier riskier steadier cleaner "
    "closer quieter deeper newer fairer fuller simpler greater "
    "higher lower fewer better worse further farther earlier "
    "later sooner longer".split())
SUPERLATIVES = set(
    "largest smallest nearest youngest oldest greatest strongest "
    "weakest fastest slowest broadest cheapest safest clearest "
    "shortest longest strictest poorest richest healthiest "
    "happiest busiest cleanest closest quietest deepest newest "
    "fairest simplest biggest easiest hardest widest narrowest "
    "best worst most least".split())
PARTICIPLES = set(
    "drawn undertaken written given taken shown known seen done "
    "gone chosen broken spoken forgotten hidden driven ridden "
    "risen fallen grown thrown worn born beaten become begun "
    "brought bought caught taught thought sold told paid sent "
    "built spent left kept held stood sat slept woke eaten "
    "flown swum won lost made found heard felt meant dealt led "
    "read set put cut hit let shut cost hurt understood left "
    "kept held".split())
SUBJECT_WORDS = set(
    "someone everyone anyone somebody everybody anybody people "
    "children".split())
SUBJECT_ADVERBS = set(
    "now today then often always also still just even increasingly "
    "generally usually sometimes rarely already".split())
EXTRA_VERB_BASES = (
    "judge internalise internalize master copy persist admire "
    "progress type destroy book widen narrow register express "
    "enjoy dislike outweigh undermine reinforce foster nurture "
    "cultivate facilitate hinder hamper impede obstruct accelerate "
    "trigger spark prompt provoke generate yield").split()
EXTRA_VERB_FORMS = set()
for _b in EXTRA_VERB_BASES:
    EXTRA_VERB_FORMS |= _r23._verb_forms(_b)
ALL_VERB_FORMS = _r23.ALL_VERB_FORMS | EXTRA_VERB_FORMS


def _align(en, st):
    """Token-align structure to EN; return (en_tokens, runs, starts)
    where runs are the masked token runs behind each placeholder."""
    et = _r23.STRUCT_TOKEN_RE.findall(en.strip())
    parts = re.findall(r"\[nội dung\]|[^\s]+", st)
    stoks = []
    for p in parts:
        if p == "[nội dung]":
            stoks.append(p)
        else:
            stoks.extend(_r23.STRUCT_TOKEN_RE.findall(p))
    runs, starts, i = [], [], 0
    for idx, t in enumerate(stoks):
        if t == "[nội dung]":
            nxt = next((u for u in stoks[idx + 1:]
                        if u != "[nội dung]"), None)
            start, run = i, []
            if nxt is None:
                run, i = et[i:], len(et)
            else:
                while i < len(et) and et[i].lower() != nxt.lower():
                    run.append(et[i])
                    i += 1
            runs.append(run)
            starts.append(start)
        else:
            while i < len(et) and et[i].lower() != t.lower():
                i += 1
            i += 1
    return et, runs, starts


def structure_defects(en, st):
    """Detector kinds for mask collapse in one slot."""
    et, runs, starts = _align(en, st)
    masked = set()
    for s, r in zip(starts, runs):
        masked.update(range(s, s + len(r)))
    kinds = set()
    for start, run in zip(starts, runs):
        low = [t.lower() for t in run]
        if any(t in COMPARATIVES or t in SUPERLATIVES for t in low):
            kinds.add("comparative")
        if any(t in PARTICIPLES or t.endswith(("ing", "ed"))
               for t in low if t[0].isalpha()):
            kinds.add("participle")
        if "," in run:
            ci = run.index(",")
            after = [t for t in run[ci + 1:] if t[0].isalnum()]
            nxt = (et[start + len(run)].lower()
                   if start + len(run) < len(et) else "")
            if after and not ({"and", "or"} &
                              {t.lower() for t in after}) and (
                    nxt in _r23.AUX or nxt in ALL_VERB_FORMS
                    or nxt.endswith("s")):
                kinds.add("cross_comma_clause")
    for i, t in enumerate(et):
        if i not in masked or not t[0].isalpha():
            continue
        low = t.lower()
        nxt = et[i + 1].lower() if i + 1 < len(et) else ""
        prev = et[i - 1].lower() if i > 0 else ""
        if low in SUBJECT_WORDS and (
                nxt in _r23.AUX or nxt in ALL_VERB_FORMS
                or nxt in SUBJECT_ADVERBS or nxt in PARTICIPLES):
            kinds.add("subject")
        if low in SUBJECT_ADVERBS and prev in SUBJECT_WORDS:
            kinds.add("subject")
        if low in EXTRA_VERB_FORMS and prev not in (
                "the", "a", "an", "of", "for", "to", "in", "on",
                "with", "their", "its", "his", "her", "our", "your",
                "my", "this", "these", "those", "each", "every",
                "any", "some", "no"):
            kinds.add("clause_verb")
    return kinds


def _retain24(tok, prev_low, next_low):
    if not tok[0].isalnum():
        return True
    low = tok.lower().replace("’", "'")
    if low in COMPARATIVES or low in SUPERLATIVES:
        return True
    if low in PARTICIPLES:
        return True
    if low in SUBJECT_WORDS and (
            next_low in _r23.AUX or next_low in ALL_VERB_FORMS
            or next_low in SUBJECT_ADVERBS
            or next_low in PARTICIPLES):
        return True
    if low in SUBJECT_ADVERBS and prev_low in SUBJECT_WORDS:
        return True
    if low == "else" and prev_low in SUBJECT_WORDS:
        return True
    if low in EXTRA_VERB_FORMS and prev_low not in (
            "the", "a", "an", "of", "for", "to", "in", "on", "with",
            "their", "its", "his", "her", "our", "your", "my",
            "this", "these", "those", "each", "every", "any",
            "some", "no"):
        return True
    return _r23._retain(tok, prev_low)


def make_structure24(en):
    toks = _r23.STRUCT_TOKEN_RE.findall(en.strip())
    retain = []
    prev = ""
    for i, tok in enumerate(toks):
        nxt = toks[i + 1].lower() if i + 1 < len(toks) else ""
        keep = _retain24(tok, prev, nxt)
        if not keep and tok[0].isalpha():
            low = tok.lower()
            if prev in ("they", "we", "you", "i", "who") or (
                    prev in SUBJECT_WORDS) or (
                    prev.endswith("s") and prev not in _r23.FUNCTION
                    and nxt not in _r23.AUX and not tok[0].isupper()):
                keep = True
            elif low in EXTRA_VERB_BASES and prev not in (
                    _r23.FUNCTION | _r23.AUX) and prev:
                keep = True
            elif low in EXTRA_VERB_BASES and prev in ("and", "or"):
                keep = True
        retain.append(keep)
        if tok[0].isalnum():
            prev = tok.lower()
    if all(retain):
        # mask the longest plain content noun: never a verb,
        # participle, comparative or subject word
        cand = [i for i, t in enumerate(toks)
                if t[0].isalpha() and t.lower() not in _r23.FUNCTION
                and t.lower() not in _r23.AUX
                and t.lower() not in ALL_VERB_FORMS
                and t.lower() not in PARTICIPLES
                and t.lower() not in COMPARATIVES
                and t.lower() not in SUPERLATIVES
                and t.lower() not in SUBJECT_WORDS
                and not t.lower().endswith(("ing", "ed", "ly"))]
        if cand:
            retain[max(cand, key=lambda i: len(toks[i]))] = False
        else:
            headed = [i for i, t in enumerate(toks)
                      if t[0].isalpha() and i > 0
                      and toks[i - 1].lower() in (
                          "the", "a", "an", "of", "for", "to", "in",
                          "on", "with", "their", "its", "his", "her",
                          "our", "your", "my", "this", "these",
                          "those", "each", "every", "any", "some",
                          "no")
                      and t.lower() not in _r23.FUNCTION
                      and t.lower() not in _r23.AUX
                      and t.lower() not in PARTICIPLES
                      and t.lower() not in COMPARATIVES]
            if headed:
                retain[max(headed, key=lambda i: len(toks[i]))] = False
    parts = []
    i = 0
    while i < len(toks):
        if retain[i]:
            parts.append((toks[i], False))
            i += 1
        else:
            j = i
            while j < len(toks) and not retain[j]:
                j += 1
            # never merge a masked run across a comma into the
            # following clause: the comma stays a retained token
            parts.append(("[nội dung]", True))
            i = j
    out = ""
    dash_styles = [(bool(m.group(1)), bool(m.group(3)))
                   for m in re.finditer(r"(\s*)([—–])(\s*)", en)]
    dash_idx = 0
    quote_open = False
    just_opened = False
    for text, _ph in parts:
        if text in ("'", '"', "‘", "“"):
            if quote_open:
                out += text
                quote_open = False
            else:
                out = (out + " " + text) if out and not out.endswith(
                    ("(", " ")) else out + text
                quote_open = True
                just_opened = True
                continue
            just_opened = False
            continue
        if text in ("’", "”"):
            out += text
            quote_open = False
            just_opened = False
            continue
        if text in ("—", "–", "-"):
            spaced_before, spaced_after = (
                dash_styles[dash_idx]
                if dash_idx < len(dash_styles) else (False, False))
            dash_idx += 1
            out += (" " if spaced_before and out
                    and not out.endswith(" ") else "") + text
            just_opened = True
            if spaced_after:
                out += " "
            continue
        if not out:
            out = text
        elif text in ".,;:!?%)" or text.startswith("'"):
            out += text
        elif just_opened or out.endswith("("):
            out += text
        else:
            out += " " + text
        just_opened = False
    return out


def fix_structures(changed_en_paths):
    for path, rec in records():
        kinds = structure_defects(rec["en"], rec.get("structure", ""))
        if kinds or path in changed_en_paths:
            new = make_structure24(rec["en"])
            if new != rec.get("structure"):
                rec["structure"] = new
                counts["structure_regenerated"] += 1
                for k in kinds:
                    counts[f"structure_fixed_{k}"] += 1
                if path in changed_en_paths and not kinds:
                    counts["structure_regenerated_en_changed"] += 1


# ---------------------------------------------------------------- guards
def guards():
    g = collections.Counter()
    for path, rec in records():
        g["records"] += 1
        for k in structure_defects(rec["en"],
                                   rec.get("structure", "")):
            g[f"structure_{k}"] += 1
        if re.search(r"\[nội dung\]\s+\[nội dung\]",
                     rec.get("structure", "")):
            g["structure_adjacent_placeholders"] += 1
        if not re.search(r"\[[^\]]+\]",
                         rec.get("structure", "")):
            g["structure_no_placeholder"] += 1
        words = rec["words"]
        if any(a != b and a.lower() in b.lower()
               for a in words for b in words):
            g["words_nested_slots"] += 1
        for cue in words:
            if _r23.cue_defect(rec["en"], cue):
                g["words_dangling"] += 1
            if cue.lower() not in rec["en"].lower():
                g["words_not_in_en"] += 1
        if rec["idea"].strip() in IDEA_META:
            g["idea_meta"] += 1
        if re.search(r"\bthis essay\b", rec["en"], re.I):
            g["this_essay_meta"] += 1
    for year in (2025, 2026):
        for de, topic in DATA[f"{year}.json"].items():
            for stance, sv in topic["stances"].items():
                if stance.startswith(("largely_", "completely_")):
                    g[f"conclusions_{year}"] += 1
                    deg = stance.split("_")[0]
                    if not re.search(
                            rf"\b{deg}\b",
                            sv["conclusion"]["conclusion"]["en"],
                            re.I):
                        g[f"conclusion_degree_missing_{year}"] += 1
    return g


def propagate_overlay_titles_formula():
    """Section E (integrator): apply round24_overlay TITLE_EDITS /
    FORMULA_EDITS / adjective-slot relabels to the source records
    so the source -> overlay sync preserves them and overlay
    slot title/structure/idea stay equal to source."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import round24_overlay as r24o
    import round23_overlay as r23o

    def stance_records(year, de):
        for stance, sv in DATA[f"{year}.json"][de]["stances"].items():
            for section in ("intro", "conclusion"):
                for slot, rec in sv.get(section, {}).items():
                    yield stance, slot, rec
            for section in ("body1", "body2"):
                for slots in sv.get(section, {}).values():
                    for slot, rec in slots.items():
                        yield stance, slot, rec

    for year, de, stance, slot, en, title in r24o.TITLE_EDITS:
        for st, sl, rec in stance_records(year, de):
            if stance and st != stance:
                continue
            if slot and sl != slot:
                continue
            if en and rec["en"].strip() != en:
                continue
            if rec["title"] != title:
                old = rec["title"]
                rec["title"] = title
                if rec.get("idea", "").startswith(old + ":"):
                    rec["idea"] = title + rec["idea"][len(old):]
                counts["title_propagated_to_source"] += 1
    for (year, de, stance, slot), formula in \
            r24o.FORMULA_EDITS.items():
        for st, sl, rec in stance_records(year, de):
            if st != stance or sl != slot:
                continue
            ok, spans = r23o.formula_align(formula, rec["en"])
            if ok and all(s[1] for s in spans) \
                    and rec["structure"] != formula:
                rec["structure"] = formula
                counts["formula_propagated_to_source"] += 1
    for _path, rec in records():
        new_structure, n = r24o.relabel_adj_slots(
            rec["structure"], rec["en"])
        if n and new_structure != rec["structure"]:
            rec["structure"] = new_structure
            counts["adj_slot_relabelled_in_source"] += n


def main():
    before = guards()
    exacts_2025()
    exacts_2026()
    fix_conclusion_degree()
    fix_idea_words()
    changed_en = {p for p, f in envi_changes if f == "en"}
    fix_structures(changed_en)
    # words may have been extended into nested form; re-run once
    fix_idea_words()
    # Title/formula propagation last: structure regeneration above
    # must not undo the overlay formula edits / adj relabels.
    propagate_overlay_titles_formula()
    after = guards()
    for fn in FILES:
        (ROOT / fn).write_text(
            json.dumps(DATA[fn], ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
    print("guards before:", dict(sorted(before.items())))
    print("guards after: ", dict(sorted(after.items())))
    print("counts:", dict(sorted(counts.items())))
    print(f"EN/VI/label slots changed: {len(envi_changes)}")
    for path, field in envi_changes:
        print(f"  {field}: {path}")
    for w in warnings:
        print("WARNING:", w)


if __name__ == "__main__":
    main()
