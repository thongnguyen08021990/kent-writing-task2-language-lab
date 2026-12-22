#!/usr/bin/env python3
"""Round-27 SOURCE-2025 fixes.  Owns ONLY 2025.json (+ this script).
Does not touch academic-v2.json / language-lab.js / index.html /
check.js / docs and does not commit: the integrator syncs overlay
slots from these source edits.  Prints EN/VI/title/label slots
changed (for that sync), new-route slots, idea/words/structure
counts, and detector counts before/after.

Labels (label taken from the route's own distinguishing sentence;
set by exact path, never corpus-replaced, because several stale
labels are correct in a sibling stance): de60 agree body2 main
(dyslexia absent from that route), de89 view_b body2 primary
(suburb fragment stale there; correct in view_a/integrated),
de38 completely_agree body2 g7_full_development +
g7_full_verifiable_rule (licence/DOB verification absent) and the
two age_check labels trimmed to their routes, de97
completely_disagree body2 disengage_2 (classroom management
absent), de100 default body1 primary, stale de22 view_a body2
primary, de93 largely_agree body2 primary (correct in
largely_disagree body1).  Corpus token-overlap scan of all 1,440
route labels (label VI tokens vs route VI tokens) additionally
verified and fixed: de3 alternative x3, de56, de110 (English
fragment), de76 body1 (meta 'khop intro2'), de27 distinct
(label opposite to its route).  Low-overlap paraphrase labels
verified accurate and left: de39, de14, de81, de113 x2, de66,
de33, de38 largely_agree body1, de71.

de69 largely_agree: alt parent_duty_1/2 developments collapsed
the stance trigger (repeat offending + unproven supervision)
into knowingly ignoring a specific risk / information-and-options
conditions; rewritten (s3-s5 + labels) onto repeat offending +
unproven supervision, duty_1 via notice through repetition,
duty_2 via what counts as showing supervision.  Primary example
(parent's own misconduct, knowingly keeping stolen goods) ->
repeat-offending example.  largely_disagree copies of the duty
routes are the opposing view and are untouched.

de52 completely_disagree: intro/conclusion promised overuse
mitigation but both bodies were advantages-only.  Two new body2
routes added (disadvantage -> mitigation -> weighing):
round27_overuse_mitigation, round27_displacement_mitigation;
existing body2 alt renumbered Thay the 1, new routes 2 and 3.

de10 completely_disagree conclusion: 'encouraged to focus'
dropped the free-choice qualifier and mirrored the rejected
encouragement; rewritten to not-encourage-broadening + students
remain free to choose outside subjects.

de22 alt b1s2: view_b + integrated alternative routes still
narrowed custody to serious violent offenders (primary fixed
round 26); both set to the primary every-lawbreaker text.

Minors, same prompts: de22 low-risk fragment labels x3 and de93
'vat lieu va may tinh' fragment labels x3 expanded to their
route sentences; de60 disagree body2 second alt renumbered;
de10 idea b1s2/b2s2 restored 'y khoa' (medicine) x6.

EN-changed/new slots get a regenerated structure frame via the
round-25 generator and explicit words cues.  Idempotent: every
edit is set-by-path; run twice, hashes stable.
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
        rec["title"] = title
        changes.append((path, "title"))
        counts["title"] += 1
    if en is not None and rec["en"] != en:
        rec["en"] = en
        changes.append((path, "en"))
        counts["en"] += 1
    if vi is not None and rec["vi"] != vi:
        rec["vi"] = vi
        changes.append((path, "vi"))
        counts["vi"] += 1
    if idea is not None and rec["idea"] != idea:
        rec["idea"] = idea
        counts["idea"] += 1
        aux_changed.add((path, "idea"))
    if words is not None and rec["words"] != list(words):
        rec["words"] = list(words)
        counts["words"] += 1
        aux_changed.add((path, "words"))


def rec_at(de, stance, section, route, slot):
    sv = DATA[de]["stances"][stance]
    if section in ("intro", "conclusion"):
        return f"{de}/{stance}/{section}/{slot}", sv[section][slot]
    return (f"{de}/{stance}/{section}/{route}/{slot}",
            sv[section][route][slot])


def set_at(de, stance, section, route, slot, **kw):
    path, rec = rec_at(de, stance, section, route, slot)
    if "idea" not in kw and "vi" in kw and kw["vi"] is not None:
        kw["idea"] = (f"{kw.get('title', rec['title'])}: "
                      f"{kw['vi'].strip().rstrip('.')}")
    set_rec(path, rec, **kw)


def set_label(de, stance, section, route, new):
    labels = DATA[de]["stances"][stance]["route_labels"][section]
    if route not in labels:
        warnings.append(f"label path missing {de}/{stance}/"
                        f"{section}/{route}")
        return
    if labels[route] != new:
        labels[route] = new
        changes.append((f"{de}/{stance}/route_labels/{section}/"
                        f"{route}", "label"))
        counts["label"] += 1


# ---------------------------------------------------------------- labels
LABELS = [
    # named candidates, label from the route itself
    ("de60", "agree", "body2", "g7_11_main",
     "Chính — một em thiếu năng khiếu đó có thể luyện tập chăm chỉ "
     "như bạn cùng lớp mà vẫn đạt điểm thấp hơn nhiều, không phải "
     "vì thiếu cố gắng"),
    ("de89", "view_b_stronger", "body2", "primary",
     "Chính — giao thông công cộng chạy theo tuyến và lịch cố định, "
     "nên không thể đáp ứng chuyến đi tận nơi tới nhà ở, nơi làm "
     "việc, trường học và kho bãi dàn trải"),
    ("de38", "completely_agree", "body2", "g7_full_development",
     "Thay thế 2 — mỗi năm trì hoãn đưa việc tự lái xa hơn khỏi độ "
     "tuổi mà mạo hiểm và áp lực bạn bè đạt đỉnh"),
    ("de38", "completely_agree", "body2", "g7_full_verifiable_rule",
     "Thay thế 3 — quy định tuổi ngăn những chuyến đi rủi ro nhất "
     "xảy ra ngay từ đầu, thay vì phạt hành vi nguy hiểm sau khi "
     "nó xảy ra"),
    ("de38", "completely_agree", "body2", "g7_n14_age_check_1",
     "Thay thế 4 — ngưỡng tuổi duy nhất cũng bảo vệ mọi người lái "
     "trẻ như nhau, kể cả những em mà gia đình có thể thúc ép lái "
     "xe trước khi sẵn sàng"),
    ("de38", "completely_agree", "body2", "g7_n14_age_check_2",
     "Thay thế 5 — việc trì hoãn cũng cho gia đình và trường dạy "
     "lái thời gian luyện tập có giám sát dài hơn trước khi việc "
     "tự lái bắt đầu"),
    ("de97", "completely_disagree", "body2",
     "g7_n13_edu_disengage_2",
     "Hướng 2 — làm chậm một suất đào tạo phù hợp cũng có thể lãng "
     "phí những năm mà kỹ năng thực hành lẽ ra đã được xây dựng "
     "dưới sự giám sát"),
    ("de100", "default", "body1", "primary",
     "Chính — quy hoạch phụ thuộc ô tô khiến hành trình hằng ngày "
     "kéo dài và ùn tắc cùng ô nhiễm không khí xấu đi"),
    ("de22", "view_a_stronger", "body2", "primary",
     "Chính — bản án tù rõ ràng cũng răn đe tái phạm không bạo lực "
     "bằng cách cho thấy mỗi tội mới mang lại mất tự do thật, "
     "không phải thêm một cảnh cáo"),
    ("de93", "largely_agree", "body2", "primary",
     "Chính — chi số tiền đó cho dịch vụ công cấp bách thay vào đó "
     "sẽ đáp ứng những nhu cầu mà công nghệ không gian không thể "
     "đáp ứng"),
    # corpus token-overlap scan: verified mismatches
    ("de3", "completely_agree", "body1", "alternative",
     "Thay thế 1 — những chương trình này cũng mang lại con đường "
     "đến việc làm nhanh hơn so với các bằng học thuật dài hạn"),
    ("de3", "largely_agree", "body2", "alternative",
     "Thay thế 1 — những chương trình này cũng mang lại con đường "
     "đến việc làm nhanh hơn so với các bằng học thuật dài hạn"),
    ("de3", "largely_disagree", "body1", "alternative",
     "Thay thế 1 — những chương trình này cũng mang lại con đường "
     "đến việc làm nhanh hơn so với các bằng học thuật dài hạn"),
    ("de56", "completely_agree", "body1", "primary",
     "Chính — hướng ngân sách hạn chế vào nghiên cứu khoa học tập "
     "trung nguồn tiền khan hiếm vào những công trình có lợi ích "
     "công tương đối lớn và đo lường được"),
    ("de110", "default", "body1", "primary",
     "Chính — sống với ít hoặc không có không gian ngoài trời có "
     "một số lợi thế thực tế cho hộ gia đình bận rộn"),
    ("de76", "default", "body1", "primary",
     "Chính — các cách phổ biến gồm chiến dịch giảm giá, chương "
     "trình khách hàng thân thiết, mở rộng phân phối và quảng cáo "
     "trực tuyến"),
    ("de27", "default", "body2",
     "g7_n22_de27_body2_distinct_development",
     "Thay thế — biên tập viên thay vào đó nên dành vị trí nổi bật "
     "thường xuyên cho diễn biến tích cực đáng tin"),
    # minors, same prompts: fragment labels expanded to route text
    ("de22", "view_a_stronger", "body1", "alternative",
     "Thay thế — đối với những trường hợp nguy cơ thấp phù hợp, "
     "hình phạt trong cộng đồng có giám sát có thể giảm nhu cầu "
     "giam giữ mà vẫn bảo đảm trách nhiệm pháp lý"),
    ("de22", "view_b_stronger", "body2", "alternative",
     "Thay thế — đối với những trường hợp nguy cơ thấp phù hợp, "
     "hình phạt trong cộng đồng có giám sát có thể giảm nhu cầu "
     "giam giữ mà vẫn bảo đảm trách nhiệm pháp lý"),
    ("de22", "integrated", "body2",
     "g7_n30_de22_integrated_body2_alternative",
     "Thay thế — đối với những trường hợp nguy cơ thấp phù hợp, "
     "hình phạt trong cộng đồng có giám sát có thể giảm nhu cầu "
     "giam giữ mà vẫn bảo đảm trách nhiệm pháp lý"),
    ("de93", "largely_agree", "body1", "primary",
     "Chính — chương trình không gian tạo ra đột phá mang lại lợi "
     "ích cho y tế, vật liệu và máy tính"),
    ("de93", "largely_disagree", "body2", "primary",
     "Chính — chương trình không gian tạo ra đột phá mang lại lợi "
     "ích cho y tế, vật liệu và máy tính"),
    ("de93", "completely_disagree", "body1", "primary",
     "Chính — chương trình không gian tạo ra đột phá mang lại lợi "
     "ích cho y tế, vật liệu và máy tính"),
    ("de60", "disagree", "body2", "g7_11_alt",
     "Thay thế 2 — kỹ năng ngôn ngữ cơ bản vẫn mở cơ hội nghề "
     "nghiệp khi dùng được thực tế"),
]


def labels():
    for de, st, sec, rt, new in LABELS:
        set_label(de, st, sec, rt, new)


# ---------------------------------------------------------------- de69
def de69():
    st, sec = "largely_agree", "body2"
    # primary example: own misconduct -> repeat-offending trigger
    set_at(
        "de69", st, sec, "primary", "b2s5",
        en=("For example, parents whose teenager is repeatedly "
            "caught shoplifting and who, despite repeated warnings, "
            "take no reasonable steps to supervise or guide the "
            "child could face a penalty, whereas parents who can "
            "show such steps would not."),
        vi=("Ví dụ, cha mẹ của một thiếu niên liên tục bị bắt quả "
            "tang trộm cắp ở cửa hàng, dù đã nhận cảnh báo lặp lại "
            "mà không thực hiện bước hợp lý nào để giám sát hoặc "
            "hướng dẫn con, có thể đối mặt chế tài, trong khi cha "
            "mẹ chứng minh được những bước như vậy thì không."),
        words=["repeatedly caught shoplifting", "face a penalty"])
    # alt duty_1: notice through repetition
    rt = "g7_n17_parent_duty_1"
    base = f"b2g7_n17_de69_largely_agree_body2_parent_duty_1"
    set_at(
        "de69", st, sec, rt, f"{base}_s3",
        en=("Repeated offending matters because each new offence "
            "gives parents clearer notice that their supervision "
            "and guidance are not working, so a penalty is "
            "justified only when that pattern is combined with an "
            "inability to show reasonable steps."),
        vi=("Tái phạm quan trọng vì mỗi vi phạm mới cho cha mẹ dấu "
            "hiệu rõ hơn rằng việc giám sát và hướng dẫn của họ "
            "không hiệu quả, nên chế tài chỉ chính đáng khi mô hình "
            "lặp lại ấy đi cùng việc không chứng minh được các "
            "bước hợp lý."),
        words=["Repeated offending", "show reasonable steps"])
    set_at(
        "de69", st, sec, rt, f"{base}_s4",
        en=("For example, if a teenager is repeatedly caught "
            "damaging property after warnings from a school or the "
            "police and the parents still take no reasonable steps "
            "to supervise or guide the child, their failure to "
            "show such supervision could trigger a penalty."),
        vi=("Ví dụ, nếu một thiếu niên liên tục bị bắt quả tang "
            "phá hoại tài sản sau những cảnh báo từ nhà trường "
            "hoặc cảnh sát mà cha mẹ vẫn không thực hiện bước hợp "
            "lý nào để giám sát hoặc hướng dẫn con, việc không "
            "chứng minh được sự giám sát ấy có thể dẫn tới chế "
            "tài."),
        words=["repeatedly caught damaging property",
               "trigger a penalty"])
    set_at(
        "de69", st, sec, rt, f"{base}_s5",
        en=("Tying the penalty to both repeated offending and "
            "unproven supervision therefore targets a demonstrated "
            "pattern of neglect rather than a single offence by "
            "the child alone."),
        vi=("Vì vậy, gắn chế tài với cả tái phạm lẫn việc không "
            "chứng minh được giám sát sẽ nhắm vào mô hình bỏ mặc "
            "đã được chứng minh, thay vì chỉ một vi phạm duy nhất "
            "của con."),
        words=["repeated offending and unproven supervision",
               "pattern of neglect"])
    set_label("de69", st, sec, rt,
              "Thay thế 1 — tái phạm cho cha mẹ dấu hiệu rõ hơn "
              "rằng việc giám sát và hướng dẫn của họ không hiệu "
              "quả")
    # alt duty_2: showing supervision as the safe harbour
    rt = "g7_n17_parent_duty_2"
    base = f"b2g7_n17_de69_largely_agree_body2_parent_duty_2"
    set_at(
        "de69", st, sec, rt, f"{base}_s3",
        en=("Parents should nevertheless be able to avoid a "
            "penalty, even after repeated offending, by showing "
            "reasonable supervision, such as seeking help, "
            "cooperating with the school and setting and enforcing "
            "clear boundaries."),
        vi=("Tuy vậy, cha mẹ vẫn nên tránh được chế tài, ngay cả "
            "sau khi con tái phạm, bằng cách chứng minh việc giám "
            "sát hợp lý, chẳng hạn tìm kiếm hỗ trợ, phối hợp với "
            "nhà trường và đặt ra rồi thực thi các giới hạn rõ "
            "ràng."),
        words=["avoid a penalty", "showing reasonable supervision"])
    set_at(
        "de69", st, sec, rt, f"{base}_s4",
        en=("For instance, a family repeatedly alerted to a "
            "child's violence at school that meets staff, arranges "
            "counselling and monitors the child's movements has "
            "shown reasonable supervision, even if the child "
            "offends again."),
        vi=("Chẳng hạn, một gia đình liên tục được báo về hành vi "
            "bạo lực của con ở trường mà gặp nhà trường, sắp xếp "
            "tư vấn và theo dõi việc đi lại của con đã chứng minh "
            "được việc giám sát hợp lý, ngay cả khi con lại phạm "
            "tội."),
        words=["shown reasonable supervision", "offends again"])
    set_at(
        "de69", st, sec, rt, f"{base}_s5",
        en=("Where no such supervision can be shown despite "
            "repeated offending, by contrast, a penalty responds "
            "to the parents' own unproven supervision rather than "
            "punishing them automatically for the child's "
            "conduct."),
        vi=("Ngược lại, khi không chứng minh được việc giám sát "
            "như vậy dù con đã tái phạm, chế tài đáp lại chính "
            "việc giám sát không chứng minh được của cha mẹ, thay "
            "vì phạt họ tự động vì hành vi của con."),
        words=["no such supervision can be shown",
               "unproven supervision"])
    set_label("de69", st, sec, rt,
              "Thay thế 2 — cha mẹ vẫn nên tránh được chế tài, "
              "ngay cả sau khi con tái phạm, bằng cách chứng minh "
              "việc giám sát hợp lý")


# ---------------------------------------------------------------- de52
NEW_ROUTES = {
    "round27_overuse_mitigation": (
        "Thay thế 2 — rủi ro sử dụng quá mức có thể giảm bằng "
        "thiết kế và thói quen phù hợp, chẳng hạn tắt thông báo "
        "không khẩn cấp và dành thời gian không thiết bị",
        [
            ("b2s1", "S1", "Luận điểm chính (nhượng bộ)",
             "Admittedly, communication technology has real "
             "disadvantages, because constant notifications and "
             "excessive checking can interrupt attention and "
             "disturb sleep.",
             "Phải thừa nhận công nghệ truyền thông có những bất "
             "lợi thực sự, vì thông báo liên tục và việc kiểm tra "
             "thiết bị quá mức có thể làm gián đoạn sự chú ý và "
             "ảnh hưởng giấc ngủ.",
             ["constant notifications", "interrupt attention"]),
            ("b2s2", "S2", "Lý do trực tiếp",
             "Each alert can pull a person away from work, study "
             "or conversation, and repeated late-night use can "
             "leave users tired the next day.",
             "Mỗi thông báo có thể kéo một người khỏi công việc, "
             "học tập hoặc trò chuyện, và việc dùng thiết bị khuya "
             "lặp lại có thể khiến người dùng mệt mỏi vào ngày hôm "
             "sau.",
             ["pull a person away", "repeated late-night use"]),
            ("b2round27_de52_completely_disagree_body2_overuse_s3",
             "S3", "Giới hạn/điều kiện",
             "These overuse risks can nevertheless be reduced "
             "through appropriate design and habits, such as "
             "silencing non-urgent notifications and keeping "
             "device-free periods for work, meals and sleep.",
             "Tuy vậy, những rủi ro sử dụng quá mức ấy có thể giảm "
             "bằng thiết kế và thói quen phù hợp, chẳng hạn tắt "
             "thông báo không khẩn cấp và dành thời gian không "
             "thiết bị cho công việc, bữa ăn và giấc ngủ.",
             ["overuse risks", "device-free periods"]),
            ("b2round27_de52_completely_disagree_body2_overuse_s4",
             "S4", "Minh họa",
             "For example, a student who batches messages and "
             "leaves a phone outside the bedroom can retain online "
             "learning and contact with friends without being "
             "interrupted throughout the evening.",
             "Ví dụ, một học sinh gom tin nhắn để xử lý theo đợt "
             "và để điện thoại ngoài phòng ngủ vẫn có thể giữ việc "
             "học trực tuyến và liên lạc với bạn bè mà không bị "
             "gián đoạn suốt buổi tối.",
             ["batches messages", "outside the bedroom"]),
            ("b2round27_de52_completely_disagree_body2_overuse_s5",
             "S5", "Cân trọng lượng",
             "Because this disadvantage is therefore manageable "
             "without giving up access to essential services and "
             "economic opportunities, it does not outweigh those "
             "advantages.",
             "Vì bất lợi này do đó có thể kiểm soát mà không phải "
             "từ bỏ khả năng tiếp cận dịch vụ thiết yếu và cơ hội "
             "kinh tế, nó không lớn hơn những lợi ích ấy.",
             ["essential services", "does not outweigh"]),
        ]),
    "round27_displacement_mitigation": (
        "Thay thế 3 — kỳ vọng trả lời ngay có thể giảm bằng những "
        "quy ước rõ ràng về thời gian phản hồi và khoảng thời "
        "gian không thiết bị",
        [
            ("b2s1", "S1", "Luận điểm chính (nhượng bộ)",
             "Admittedly, constant messaging can also displace "
             "face-to-face interaction and create pressure to "
             "reply immediately, even outside working hours.",
             "Phải thừa nhận nhắn tin liên tục cũng có thể lấn át "
             "tương tác trực tiếp và tạo áp lực phải trả lời ngay, "
             "ngay cả ngoài giờ làm việc.",
             ["displace face-to-face interaction",
              "reply immediately"]),
            ("b2s2", "S2", "Lý do trực tiếp",
             "When messages arrive during meals, meetings or "
             "family time, attention is divided and people who "
             "are physically present may receive less "
             "consideration than absent contacts.",
             "Khi tin nhắn đến trong bữa ăn, cuộc họp hoặc thời "
             "gian gia đình, sự chú ý bị chia sẻ và người đang có "
             "mặt trực tiếp có thể nhận được ít sự quan tâm hơn "
             "những liên lạc vắng mặt.",
             ["attention is divided", "physically present"]),
            ("b2round27_de52_completely_disagree_body2_"
             "displacement_s3", "S3", "Giới hạn/điều kiện",
             "That pressure can be reduced by clear conventions "
             "about response times and device-free periods, so "
             "that urgent contact remains possible without making "
             "every message urgent.",
             "Áp lực ấy có thể giảm bằng những quy ước rõ ràng về "
             "thời gian phản hồi và khoảng thời gian không thiết "
             "bị, để liên lạc khẩn cấp vẫn khả thi mà không biến "
             "mọi tin nhắn thành khẩn cấp.",
             ["clear conventions about response times",
              "device-free periods"]),
            ("b2round27_de52_completely_disagree_body2_"
             "displacement_s4", "S4", "Minh họa",
             "For example, a workplace that reserves immediate "
             "messages for genuine emergencies and expects other "
             "replies within working hours can keep rapid "
             "coordination without extending demands into every "
             "evening.",
             "Ví dụ, một nơi làm việc dành tin nhắn tức thì cho "
             "tình huống khẩn cấp thực sự và kỳ vọng các phản hồi "
             "khác trong giờ làm việc có thể giữ sự phối hợp nhanh "
             "mà không kéo dài yêu cầu vào mọi buổi tối.",
             ["genuine emergencies", "rapid coordination"]),
            ("b2round27_de52_completely_disagree_body2_"
             "displacement_s5", "S5", "Cân trọng lượng",
             "Weighed against the access to services, work and "
             "information that the same devices provide, this "
             "mitigable displacement does not make the "
             "disadvantages greater than the advantages.",
             "Cân với khả năng tiếp cận dịch vụ, công việc và "
             "thông tin mà cùng những thiết bị ấy mang lại, sự lấn "
             "át có thể giảm nhẹ này không khiến bất lợi lớn hơn "
             "lợi ích.",
             ["access to services", "mitigable displacement"]),
        ]),
}


def de52():
    sv = DATA["de52"]["stances"]["completely_disagree"]
    body2 = sv["body2"]
    for route, (label, slots) in NEW_ROUTES.items():
        is_new = route not in body2
        if is_new:
            body2[route] = {}
            counts["new_routes"] += 1
        for slot, mark, title, en, vi, words in slots:
            path = (f"de52/completely_disagree/body2/{route}/"
                    f"{slot}")
            if slot not in body2[route]:
                body2[route][slot] = {
                    "section": "body2", "en": "", "vi": "",
                    "idea": "", "words": [], "mark": mark,
                    "title": "", "structure": ""}
                counts["new_route_slots"] += 1
            rec = body2[route][slot]
            if rec.get("mark") != mark:
                rec["mark"] = mark
                counts["mark"] += 1
                aux_changed.add((path, "mark"))
            set_rec(path, rec, en=en, vi=vi, title=title,
                    idea=f"{title}: {vi.strip().rstrip('.')}",
                    words=words)
        labels_d = sv.setdefault("route_labels", {}) \
            .setdefault("body2", {})
        if route not in labels_d:
            labels_d[route] = ""
        set_label("de52", "completely_disagree", "body2", route,
                  label)
    # renumber existing alt now that there are three alternatives
    set_label("de52", "completely_disagree", "body2", "g7_13_alt",
              "Thay thế 1 — dịch vụ tài chính di động có thể cho "
              "phép người dân sống xa chi nhánh ngân hàng thực "
              "hiện các khoản thanh toán thường ngày")


# ---------------------------------------------------------------- de10
def de10():
    set_at(
        "de10", "completely_disagree", "conclusion", None,
        "conclusion",
        en=("On balance, specialist depth, which supports both "
            "professional competence and advanced research, should "
            "not be diluted by actively encouraging broader "
            "study, although students should remain free to "
            "choose outside subjects for themselves. I completely "
            "disagree that universities should actively encourage "
            "broader study."),
        vi=("Xét tổng thể, chuyên môn sâu, yếu tố hỗ trợ cả năng "
            "lực nghề nghiệp lẫn nghiên cứu chuyên sâu, không nên "
            "bị pha loãng bởi việc chủ động khuyến khích học rộng "
            "hơn, dù sinh viên vẫn nên được tự do tự chọn môn "
            "ngoài ngành. Tôi hoàn toàn không đồng ý rằng đại học "
            "nên chủ động khuyến khích sinh viên học rộng hơn."),
        words=["completely disagree", "remain free to choose "
               "outside subjects"])
    # minor: idea dropped medicine (EN/VI have it), all de10 copies
    old = ("Lý do trực tiếp: Luật và kỹ thuật đòi hỏi nhiều năm "
           "học tập tập trung và đào tạo nghiêm ngặt để đạt được "
           "năng lực chuyên môn")
    new = ("Lý do trực tiếp: Các nghề như y khoa, luật và kỹ "
           "thuật đòi hỏi nhiều năm học tập tập trung và đào tạo "
           "nghiêm ngặt để đạt được năng lực chuyên môn")
    n = 0
    for path, rec in records("de10"):
        if rec["idea"] == old:
            set_rec(path, rec, idea=new)
            n += 1
    if n == 0:
        n = sum(1 for _, r in records("de10") if r["idea"] == new)
    if n != 6:
        warnings.append(f"de10 idea medicine: {n} slots, "
                        f"expected 6")


# ---------------------------------------------------------------- de22
def de22():
    _, primary = rec_at("de22", "view_b_stronger", "body1",
                        "primary", "b1s2")
    for stance, route in (
            ("view_b_stronger", "alternative"),
            ("integrated",
             "g7_n30_de22_integrated_body1_alternative")):
        set_at("de22", stance, "body1", route, "b1s2",
               en=primary["en"], vi=primary["vi"],
               idea=primary["idea"], words=list(primary["words"]))


# ---------------------------------------------------------------- scan
STOP = set("chính thay thế hướng và hoặc có thể là của cho trong "
           "với một những các này đó khi mà ở từ đến cũng còn đã "
           "sẽ bị được người việc sự cái như hơn rất ít nhiều nơi"
           .split())


def toks(s):
    s = re.sub(r"^(Chính|Thay thế \d+|Thay thế|Hướng \d+)\s*—\s*",
               "", s)
    return [t for t in re.findall(r"[a-zà-ỹ]+", s.lower())
            if t not in STOP and len(t) > 1]


def label_scan():
    rows = []
    for de, topic in DATA.items():
        for st, sv in topic["stances"].items():
            for sec, labs in sv.get("route_labels", {}).items():
                for rt, label in labs.items():
                    slots = sv.get(sec, {}).get(rt)
                    if not slots:
                        rows.append((0.0, de, st, sec, rt))
                        continue
                    rtoks = set()
                    for r in slots.values():
                        rtoks |= set(toks(r["vi"]))
                    lt = toks(label)
                    if lt:
                        rows.append((sum(1 for x in lt
                                         if x in rtoks) / len(lt),
                                     de, st, sec, rt))
    return rows


def detectors():
    g = collections.Counter()
    rows = label_scan()
    g["labels_total"] = len(rows)
    g["labels_overlap_lt_0.65"] = sum(1 for r in rows
                                      if r[0] < 0.65)
    g["labels_overlap_lt_0.50"] = sum(1 for r in rows
                                      if r[0] < 0.50)
    g["labels_overlap_0"] = sum(1 for r in rows if r[0] == 0.0)
    # named stale labels
    def lab(de, st, sec, rt):
        return DATA[de]["stances"][st]["route_labels"][sec][rt]
    if "khó đọc" in lab("de60", "agree", "body2", "g7_11_main"):
        g["de60_label_dyslexia"] += 1
    if "ngoại ô" in lab("de89", "view_b_stronger", "body2",
                        "primary"):
        g["de89_viewb_label_suburb"] += 1
    for rt in ("g7_full_development", "g7_full_verifiable_rule"):
        if "giấy phép" in lab("de38", "completely_agree", "body2",
                              rt):
            g["de38_label_licence"] += 1
    if "quản lý lớp" in lab("de97", "completely_disagree",
                            "body2", "g7_n13_edu_disengage_2"):
        g["de97_label_classroom"] += 1
    # de69 trigger
    sv = DATA["de69"]["stances"]["largely_agree"]["body2"]
    for rt in ("g7_n17_parent_duty_1", "g7_n17_parent_duty_2"):
        text = " ".join(r["en"] for r in sv[rt].values())
        if "repeated offending" not in text:
            g["de69_alt_no_repeat_trigger"] += 1
        if "unproven supervision" not in text and \
                "show" not in text:
            g["de69_alt_no_supervision_test"] += 1
    if "stolen goods" in sv["primary"]["b2s5"]["en"]:
        g["de69_primary_example_own_misconduct"] += 1
    # de52 new routes
    body2 = DATA["de52"]["stances"]["completely_disagree"]["body2"]
    for rt in NEW_ROUTES:
        if rt not in body2:
            g["de52_mitigation_routes_missing"] += 1
        else:
            text = " ".join(r["en"] for r in body2[rt].values())
            for needle in ("Admittedly", "reduced",
                           "outweigh" if rt.endswith("overuse_"
                                                     "mitigation")
                           else "Weighed against"):
                if needle not in text:
                    g["de52_route_incomplete"] += 1
    # de10 conclusion
    concl = DATA["de10"]["stances"]["completely_disagree"] \
        ["conclusion"]["conclusion"]["en"]
    if "encouraged to focus" in concl:
        g["de10_conclusion_encourage_focus"] += 1
    if "remain free to choose" not in concl:
        g["de10_conclusion_no_free_choice"] += 1
    # de22 alt narrowing
    for stance, route in (
            ("view_b_stronger", "alternative"),
            ("integrated",
             "g7_n30_de22_integrated_body1_alternative")):
        en = DATA["de22"]["stances"][stance]["body1"][route] \
            ["b1s2"]["en"]
        if "every lawbreaker" not in en:
            g["de22_alt_b1s2_narrow"] += 1
    return g


def main():
    before = detectors()
    labels()
    de69()
    de52()
    de10()
    de22()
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
                if cue.lower() not in rec["en"].lower():
                    warnings.append(
                        f"words not in EN {path}: {cue}")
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
