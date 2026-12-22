#!/usr/bin/env python3
"""Round 7 semantic fixes (source 2025/2026 + academic-v2 tab1/tab3/tab4).

Scope (parent task, 2026-12-21):
2025 de49 grouping vs selective admission EN/VI, de43 'thanh pho doc',
de59 'text alone', de23 tab1, verbatim intro1 corpus -> tab1 paraphrase,
de97 strawman/free, de81 healthier-food scope;
2026 de5 domestic examples, de128 overall rate, de117 best comparison,
de132 only/stopped. Sync academic slots/tab3/tab4. No commit.

Idempotent-ish: re-running after success is a no-op for exact-match edits
(they simply find nothing), except intro1 replacement which then finds no
verbatim intro1. Run: python3 fix/round7_content.py && python3 fix/cloze_assembly.py && python3 fix/round3_exercises.py && python3 fix/round3b_frames.py && node check.js
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = {2025: json.loads((ROOT / "2025.json").read_text(encoding="utf-8")),
       2026: json.loads((ROOT / "2026.json").read_text(encoding="utf-8"))}
ACAD = json.loads((ROOT / "academic-v2.json").read_text(encoding="utf-8"))
PROMPTS = {(p["year"], p["id"]): p for p in ACAD["prompts"]}

touched = []          # (year, de, stance, section, route, slot)
tab4_pairs = {}       # (year, de) -> [(old, new)] applied to position + tab4
positions = {}        # (year, de, stance) -> new position


def add_pair(year, de, old, new):
    if old and new and old != new:
        tab4_pairs.setdefault((year, de), []).append((old, new))


def rec(year, de, stance, section, route, slot):
    sv = SRC[year][de]["stances"][stance]
    if section in ("intro", "conclusion"):
        return sv[section][slot]
    return sv[section][route][slot]


def set_rec(year, de, stance, section, route, slot, en=None, vi=None,
            idea=None, words=None, structure=None):
    r = rec(year, de, stance, section, route, slot)
    old_en, old_vi = r["en"], r["vi"]
    if en is not None:
        r["en"] = en
    if vi is not None:
        r["vi"] = vi
    if idea is not None:
        r["idea"] = idea
    elif vi is not None and old_vi.rstrip(".") in r["idea"]:
        r["idea"] = r["idea"].replace(old_vi.rstrip("."), vi.rstrip("."))
    if words is not None:
        r["words"] = words
    else:
        r["words"] = [w for w in r["words"] if w.lower() in r["en"].lower()]
        if not r["words"]:
            # derive an attested cue from the tail of the sentence
            tail = re.sub(r"[^A-Za-z' -]", "", r["en"]).split()
            r["words"] = [" ".join(tail[-2:])]
    if structure is not None:
        r["structure"] = structure
    # keep structure cue attested
    m = re.search(r"cụm then chốt: (.+)\.$", r.get("structure", ""))
    if m and m.group(1).lower() not in r["en"].lower() and r["words"]:
        r["structure"] = r["structure"].replace(
            f"cụm then chốt: {m.group(1)}.", f"cụm then chốt: {r['words'][0]}.")
    for w in r["words"]:
        assert w.lower() in r["en"].lower(), (year, de, stance, slot, w, r["en"])
    assert r["idea"] != r["vi"], (year, de, stance, slot)
    touched.append((year, de, stance, section, route, slot))
    # tab4/position fragment pairs from the VI change
    if vi is not None and vi != old_vi:
        add_pair(year, de, old_vi.rstrip("."), vi.rstrip("."))
        add_pair(year, de, old_vi.rstrip(".")[0].lower() + old_vi.rstrip(".")[1:],
                 vi.rstrip(".")[0].lower() + vi.rstrip(".")[1:])
    return r


def all_records(year, de):
    out = []
    for stance, sv in SRC[year][de]["stances"].items():
        for section in ("intro", "body1", "body2", "conclusion"):
            if section not in sv:
                continue
            if section in ("intro", "conclusion"):
                for slot in sv[section]:
                    out.append((stance, section, None, slot))
            else:
                for route, slots in sv[section].items():
                    if isinstance(slots, dict):
                        for slot in slots:
                            out.append((stance, section, route, slot))
    return out


def replace_matching(year, de, old_en, en=None, vi=None, idea=None, words=None,
                     structure=None, stances=None):
    n = 0
    for stance, section, route, slot in all_records(year, de):
        if stances and stance not in stances:
            continue
        if rec(year, de, stance, section, route, slot)["en"] == old_en:
            set_rec(year, de, stance, section, route, slot,
                    en=en, vi=vi, idea=idea, words=words, structure=structure)
            n += 1
    return n


def phrase_replace(year, de, en_pairs=(), vi_pairs=(), idea_pairs=()):
    """Substring replacements inside en/vi/idea of every record of a prompt."""
    for stance, section, route, slot in all_records(year, de):
        r = rec(year, de, stance, section, route, slot)
        en, vi, idea = r["en"], r["vi"], r["idea"]
        for a, b in en_pairs:
            en = en.replace(a, b)
        for a, b in vi_pairs:
            vi = vi.replace(a, b)
        for a, b in (idea_pairs or vi_pairs):
            idea = idea.replace(a, b)
        if (en, vi, idea) != (r["en"], r["vi"], r["idea"]):
            set_rec(year, de, stance, section, route, slot,
                    en=en, vi=vi, idea=idea)


# =====================================================================
# 2025 de23 tab1 (before corpus intro1 replacement uses it)
# =====================================================================
p = PROMPTS[(2025, "de23")]["tab1_paraphrase"]["paraphrases"][0]
p["en"] = ("In some countries today, many people choose to delay having "
           "their first child until later in life.")
p["vi"] = ("Ở một số quốc gia ngày nay, nhiều người chọn trì hoãn sinh con "
           "đầu lòng đến giai đoạn muộn hơn trong đời.")
# note already says: keep many/choosing/first child; do not add increasingly.

# 2025 de81 tab1 paraphrase 2: subsidy scope is fruit and vegetables
p = PROMPTS[(2025, "de81")]["tab1_paraphrase"]["paraphrases"][1]
p["en"] = ("The choice is between making fruit and vegetables cheaper "
           "through subsidies and making unhealthy food dearer through taxes.")
p["vi"] = ("Lựa chọn là giữa làm trái cây và rau quả rẻ hơn bằng trợ cấp "
           "và làm thực phẩm không lành mạnh đắt hơn bằng thuế.")

# =====================================================================
# 2025 de49 grouping vs selective admission (EN/VI)
# =====================================================================
Y, DE = 2025, "de49"
set_rec(Y, DE, "view_a_stronger", "intro", None, "intro2",
        vi="Dù một số người cho rằng lớp học có trình độ hỗn hợp hỗ trợ bình đẳng và chuẩn bị cho môi trường xã hội đa dạng, tôi tin tuyển chọn đầu vào theo năng lực học tập có thể giúp trường học điều chỉnh mức thử thách sát với nhu cầu học sinh hơn.",
        idea="Lập trường của bài: tuyển chọn đầu vào theo năng lực giúp khớp mức thử thách với nhu cầu học sinh")
set_rec(Y, DE, "view_a_stronger", "body2", "primary", "b2s1",
        vi="Tôi cho rằng tuyển chọn học sinh theo năng lực học tập cho phép trường học đưa ra bài học có mức thách thức phù hợp cho lớp có dải thành tích hẹp hơn.",
        idea="Tuyển chọn đầu vào giúp bài học vừa sức thách thức")
replace_matching(
    Y, DE,
    "Matching lessons to the attainment range of an admitted class can help avoid work that is too easy or too difficult, provided selection is reviewed and pupils can transfer if their attainment changes.",
    vi="Điều chỉnh bài học theo dải thành tích của lớp đã được tuyển chọn có thể giúp tránh bài quá dễ hoặc quá khó, với điều kiện việc tuyển chọn được rà soát và học sinh có thể chuyển trường nếu thành tích thay đổi.",
    idea="Cơ chế: điều chỉnh bài học theo dải thành tích của lớp đã tuyển chọn; rà soát tuyển chọn và chuyển trường khi thành tích thay đổi")
set_rec(Y, DE, "view_b_stronger", "intro", None, "intro2",
        vi="Dù một số người cho rằng tuyển chọn học sinh theo năng lực học tập giúp trường học đưa ra mức thử thách phù hợp hơn, tôi tin lớp học trình độ hỗn hợp thường tốt hơn vì hỗ trợ bình đẳng và giúp học sinh làm việc trong môi trường đa dạng.",
        idea="Lập trường của bài: lớp trình độ hỗn hợp tốt hơn vì bình đẳng và môi trường đa dạng")
replace_matching(
    Y, DE,
    "Supporters of selecting students by ability argue that selecting students by academic ability allows schools to deliver more appropriately challenging lessons.",
    vi="Người ủng hộ tuyển chọn học sinh theo năng lực cho rằng tuyển chọn học sinh theo năng lực học tập cho phép trường học đưa ra bài học có mức thách thức phù hợp hơn.")
# idea fragments for the copies above
phrase_replace(Y, DE, idea_pairs=[("phân nhóm giúp bài học", "tuyển chọn đầu vào giúp bài học"),
                                  ("Người ủng hộ phân nhóm học sinh theo năng lực cho rằng phân nhóm học sinh theo năng lực",
                                   "Người ủng hộ tuyển chọn học sinh theo năng lực cho rằng tuyển chọn học sinh theo năng lực học tập")])
set_rec(Y, DE, "view_a_stronger", "conclusion", None, "conclusion",
        vi="Xét tổng thể, tuyển chọn đầu vào theo năng lực học tập có thể giúp trường học tạo bài học có mức thử thách phù hợp, với điều kiện việc tuyển chọn được đánh giá lại và học sinh vẫn có thể chuyển trường.",
        idea="Tuyển chọn đầu vào giúp bài học vừa sức thách thức, với đánh giá lại và chuyển trường")
phrase_replace(Y, DE,
               vi_pairs=[("mô hình chọn lọc có thể tạo thử thách", "tuyển chọn đầu vào có thể tạo thử thách"),
                         ("một trường chọn lọc có thể", "một trường tuyển chọn đầu vào có thể"),
                         ("Hệ thống chọn lọc thường", "Hệ thống tuyển chọn đầu vào thường")],
               idea_pairs=[("mô hình chọn lọc có thể tạo thử thách", "tuyển chọn đầu vào có thể tạo thử thách"),
                           ("Ví dụ trường chọn lọc", "Ví dụ trường tuyển chọn đầu vào"),
                           ("Hệ thống chọn lọc thường", "Hệ thống tuyển chọn đầu vào thường")])
# alternative-route grouping examples inside selective-admission bodies
ALT3 = dict(
    en="Because an admitted class starts from a narrower attainment range, teachers can pitch explanations and practice at a level most pupils are ready for.",
    vi="Vì lớp được tuyển chọn bắt đầu từ một dải thành tích hẹp hơn, giáo viên có thể đặt phần giải thích và bài luyện ở mức hầu hết học sinh đã sẵn sàng tiếp nhận.",
    idea="Cơ chế: dải thành tích hẹp hơn giúp đặt bài học đúng mức sẵn sàng",
    words=["narrower attainment range", "pitch explanations"])
ALT4 = dict(
    en="For example, a selective school can move quickly to demanding algebra problems for pupils admitted with strong mathematics results, instead of spending weeks revising material they have already mastered.",
    vi="Ví dụ, một trường tuyển chọn đầu vào có thể nhanh chóng chuyển sang bài đại số đòi hỏi cao cho học sinh được nhận với kết quả toán mạnh, thay vì dành nhiều tuần ôn lại nội dung các em đã nắm vững.",
    idea="Ví dụ trường tuyển chọn đầu vào chuyển nhanh sang đại số khó",
    words=["selective school", "demanding algebra problems"])
ALT5 = dict(
    en="Pupils who need more support can likewise be admitted to schools that concentrate staff and resources on their current level, rather than being left behind in lessons aimed far above it.",
    vi="Học sinh cần hỗ trợ nhiều hơn cũng có thể được nhận vào trường tập trung giáo viên và nguồn lực vào trình độ hiện tại của các em, thay vì bị bỏ lại trong những tiết học đặt mục tiêu cao hơn nhiều.",
    idea="Hệ quả: trường tuyển chọn theo mức thành tích tập trung hỗ trợ đúng trình độ",
    words=["concentrate staff and resources", "current level"])
for old, new in [
    ("Grouping learners temporarily by their current understanding can let teachers respond to specific misconceptions more precisely.", ALT3),
    ("Placing learners in classes matched to their current attainment can let teachers respond to specific misconceptions more precisely.", ALT3),
    ("For instance, a mathematics teacher might provide a short lesson on fractions to one group while another explores more complex applications.", ALT4),
    ("Both groups can then receive tasks at an appropriate level instead of repeating work they have already mastered or cannot yet follow.", ALT5),
]:
    replace_matching(Y, DE, old, **new)
# integrated stance: answer selective admission, not temporary grouping
set_rec(Y, DE, "integrated", "intro", None, "intro2",
        en="Mixed-ability schools should remain the default because they support inclusion and social learning, while selective admission should be limited to cases where a school's programme genuinely requires a particular level of prior attainment.",
        vi="Trường học đa năng lực nên là mô hình mặc định vì hỗ trợ hòa nhập và học hỏi xã hội, còn tuyển chọn đầu vào chỉ nên giới hạn ở trường hợp chương trình của trường thực sự đòi hỏi một mức thành tích trước nhất định.",
        idea="Lập trường của bài: trường đa năng lực là mặc định, tuyển chọn đầu vào chỉ giới hạn khi chương trình thực sự đòi hỏi",
        words=["Mixed-ability schools", "selective admission"],
        structure="[lập trường của bạn] + because [lý do] + while [mệnh đề đối chiếu] — cụm then chốt: selective admission.")
replace_matching(
    Y, DE,
    "Any grouping by attainment should be temporary, regularly reviewed and reversible, so that additional support never becomes a permanent label limiting a student’s opportunities.",
    en="Any selective admission should be reviewed regularly, with later entry and transfer kept open, so that an early selection decision never becomes a permanent label limiting a student's opportunities.",
    vi="Mọi tuyển chọn đầu vào nên được rà soát thường xuyên, đồng thời giữ cơ hội nhập học muộn và chuyển trường, để quyết định tuyển chọn sớm không trở thành nhãn cố định giới hạn cơ hội của học sinh.",
    idea="Tổng hợp hai phía: rà soát tuyển chọn đầu vào, giữ nhập học muộn và chuyển trường",
    words=["selective admission", "later entry and transfer"],
    structure="[tổng hợp hai phía] + with [điều kiện đi kèm] + so that [mục đích/hệ quả] — cụm then chốt: selective admission.")
set_rec(Y, DE, "integrated", "conclusion", None, "conclusion",
        en="Mixed-ability schooling should remain the norm for inclusion, with selective admission used only where a programme genuinely requires it and later transfer remains possible.",
        vi="Học tập đa năng lực nên là chuẩn mực để bảo đảm hòa nhập, còn tuyển chọn đầu vào chỉ nên dùng khi chương trình thực sự đòi hỏi và học sinh vẫn có thể chuyển trường sau này.",
        idea="Khép lập luận: đa năng lực là mặc định, tuyển chọn đầu vào giới hạn và vẫn có chuyển trường",
        words=["selective admission", "later transfer"],
        structure="[kết luận: nhắc lại lập trường và hai ý chính] + with [điều kiện đi kèm] — cụm then chốt: selective admission.")
positions[(Y, DE, "view_a_stronger")] = ("Tuyển chọn đầu vào theo năng lực học tập giúp khớp mức thử thách, với đánh giá lại và chuyển trường.")
positions[(Y, DE, "integrated")] = ("Trường đa năng lực là mặc định; tuyển chọn đầu vào chỉ giới hạn khi chương trình thực sự đòi hỏi mức thành tích trước, với rà soát, nhập học muộn và chuyển trường.")
add_pair(Y, DE, "phân nhóm theo mức đạt được hiện tại giúp khớp thách thức, với đánh giá lại và chuyển nhóm; phân biệt với tuyển chọn đầu vào",
         "tuyển chọn đầu vào theo năng lực học tập giúp khớp mức thử thách, với đánh giá lại và chuyển trường")
add_pair(Y, DE, "lớp đa năng lực là mặc định; phân nhóm tạm thời, có xét lại, khi nhu cầu khác biệt rõ",
         "trường đa năng lực là mặc định; tuyển chọn đầu vào chỉ giới hạn khi chương trình thực sự đòi hỏi, với rà soát và chuyển trường")
add_pair(Y, DE, "phân nhóm theo trình độ hiện tại", "tuyển chọn đầu vào theo năng lực học tập")
add_pair(Y, DE, "chuyển nhóm", "chuyển trường")
add_pair(Y, DE, "phía thứ nhất: phân nhóm giúp bài học", "phía thứ nhất: tuyển chọn đầu vào giúp bài học")
add_pair(Y, DE, "ví dụ trường chọn lọc giao bài toán khó", "ví dụ trường tuyển chọn đầu vào giao bài toán khó")
add_pair(Y, DE, "mọi cách xếp nhóm theo thành tích nên có tính tạm thời, được rà soát thường xuyên và có thể điều chỉnh",
         "mọi tuyển chọn đầu vào nên được rà soát thường xuyên, giữ nhập học muộn và chuyển trường")
# route_labels (added by parallel route-label work) must not keep grouping
for _sv in SRC[Y][DE]["stances"].values():
    for _sec in (_sv.get("route_labels") or {}).values():
        for _route, _label in list(_sec.items()):
            _sec[_route] = (_label
                .replace("điều chỉnh bài học theo trình độ hiện tại có thể giúp tránh nhiệm vụ quá dễ hoặc quá khó, với điều kiện đánh giá được cập nhật và học sinh có thể chuyển nhóm",
                         "điều chỉnh bài học theo dải thành tích của lớp đã được tuyển chọn, với rà soát tuyển chọn và chuyển trường")
                .replace("nhóm theo mức đạt được hiện tại giúp bài học vừa sức thách thức",
                         "tuyển chọn đầu vào giúp bài học vừa sức thách thức")
                .replace("phân nhóm tạm thời theo mức hiểu bài hiện tại giúp giáo viên xử lý những nhận thức sai cụ thể chính xác hơn",
                         "lớp được tuyển chọn có dải thành tích hẹp hơn giúp đặt bài học đúng mức sẵn sàng"))

# =====================================================================
# 2025 de43 'thanh pho doc' in learner-facing VI/idea (tab1 warning kept)
# =====================================================================
phrase_replace(2025, "de43",
               vi_pairs=[("Thành phố dọc có thể", "Đô thị phát triển theo chiều cao có thể")],
               idea_pairs=[("Thành phố dọc có thể", "Đô thị phát triển theo chiều cao có thể")])
add_pair(2025, "de43", "thành phố dọc có thể đạt", "đô thị phát triển theo chiều cao có thể đạt")

# =====================================================================
# 2025 de59 'text alone' strawman in completely_agree conclusion
# =====================================================================
set_rec(2025, "de59", "completely_agree", "conclusion", None, "conclusion",
        en="Films and video recordings are the stronger learning medium for understanding past lives because they make physical settings easier to visualise and convey lived experience more immediately than written documents.",
        vi="Phim và bản ghi hình giúp tìm hiểu đời sống quá khứ hiệu quả hơn vì chúng giúp người học dễ hình dung không gian sống và cảm nhận trực tiếp hơn cách con người từng sống so với tài liệu viết.",
        idea="Khép lập luận: phim và bản ghi hình truyền tải trải nghiệm sống trực tiếp hơn tài liệu viết")

# =====================================================================
# 2025 de97 strawman / free education
# =====================================================================
Y, DE = 2025, "de97"
# free: publicly funded place / no tuition fees assumed
replace_matching(
    Y, DE,
    "A publicly funded upper-secondary place protects continued study when household income is unstable.",
    en="Keeping a school place open until 18 protects continued study when household income is unstable, so a temporary crisis need not end a pupil's education.",
    vi="Giữ chỗ học ở trường tới 18 tuổi giúp duy trì việc học khi thu nhập gia đình bấp bênh, để một khủng hoảng tạm thời không chấm dứt việc học của học sinh.",
    idea="Cơ chế: giữ chỗ học tới 18 tuổi giúp duy trì việc học khi thu nhập bấp bênh",
    words=["school place", "continued study"])
replace_matching(
    Y, DE,
    "For instance, a teenager whose parent loses work may still attend lessons without paying additional tuition fees.",
    en="For instance, a teenager whose parent loses work can remain on course for a qualification instead of leaving school immediately to earn money.",
    vi="Ví dụ, một thiếu niên có cha hoặc mẹ mất việc vẫn có thể tiếp tục theo đuổi bằng cấp thay vì rời trường ngay để kiếm tiền.",
    idea="Ví dụ: cha mẹ mất việc, học sinh vẫn tiếp tục theo đuổi bằng cấp",
    words=["remain on course", "leaving school immediately"],
    structure="For instance, [trường hợp cụ thể minh họa luận điểm] + instead of + V-ing [lựa chọn bị thay thế] — cụm then chốt: remain on course.")
add_pair(Y, DE, "một chỗ học trung học phổ thông được tài trợ công giúp duy trì việc học khi thu nhập gia đình bấp bênh",
         "giữ chỗ học ở trường tới 18 tuổi giúp duy trì việc học khi thu nhập gia đình bấp bênh")
add_pair(Y, DE, "một thiếu niên có cha hoặc mẹ mất việc vẫn có thể đi học mà không phải đóng thêm học phí",
         "một thiếu niên có cha hoặc mẹ mất việc vẫn có thể tiếp tục theo đuổi bằng cấp thay vì rời trường ngay để kiếm tiền")
# strawman: completely_disagree framed as same setting / conventional school
set_rec(Y, DE, "completely_disagree", "intro", None, "intro2",
        en="I completely disagree that everyone should be required to stay at school until 18: recognised vocational training and work-based learning outside school can suit practical learners better, and a universal rule delays their entry into the route that fits them.",
        vi="Tôi hoàn toàn không đồng ý rằng mọi người nên bị yêu cầu ở trường tới 18 tuổi: đào tạo nghề được công nhận và học qua công việc ngoài trường có thể phù hợp hơn với người học thực hành, còn quy định áp dụng cho mọi người làm chậm việc các em bước vào lộ trình phù hợp.",
        idea="Lập trường của bài: phản đối yêu cầu mọi người ở trường tới 18 tuổi vì đào tạo nghề ngoài trường hợp người học thực hành hơn",
        words=["required to stay at school until 18", "work-based learning"],
        structure="[lập trường hoàn toàn không đồng ý] + : [lý do] — cụm then chốt: required to stay at school until 18.")
set_rec(Y, DE, "completely_disagree", "conclusion", None, "conclusion",
        en="I oppose a universal requirement to stay at school until 18 because supervised vocational routes outside school can meet educational aims while fitting practical learners better than continued schooling does.",
        vi="Tôi phản đối yêu cầu áp dụng cho mọi người phải ở trường tới 18 tuổi, vì lộ trình nghề có giám sát ngoài trường có thể đáp ứng mục tiêu giáo dục đồng thời phù hợp với người học thực hành hơn việc tiếp tục ở trường.",
        idea="Khép lập luận: phản đối yêu cầu phổ quát ở trường tới 18 tuổi, lộ trình nghề ngoài trường phù hợp hơn",
        words=["universal requirement", "vocational routes outside school"],
        structure="[kết luận: nhắc lại lập trường và hai ý chính] + because [lý do] — cụm then chốt: universal requirement.")
positions[(Y, DE, "completely_disagree")] = ("Tôi hoàn toàn không đồng ý rằng mọi người nên bị yêu cầu ở trường tới 18 tuổi: đào tạo nghề được công nhận và học qua công việc ngoài trường có thể phù hợp hơn với người học thực hành, còn quy định áp dụng cho mọi người làm chậm việc các em bước vào lộ trình phù hợp.")
phrase_replace(Y, DE,
               en_pairs=[("so learning continues beyond conventional classrooms",
                          "so learning continues outside school")],
               vi_pairs=[("nhờ đó việc học vẫn tiếp diễn ngoài lớp học truyền thống",
                          "nhờ đó việc học vẫn tiếp diễn ngoài trường")])
replace_matching(
    Y, DE,
    "Requiring disengaged teenagers to remain in an unsuitable classroom can also undermine the learning environment for them and their classmates.",
    en="A universal school-leaving age can also hold back teenagers who are ready for recognised training outside school.",
    vi="Tuổi rời trường áp dụng cho mọi người cũng có thể kìm lại thiếu niên đã sẵn sàng cho đào tạo được công nhận ngoài trường.",
    idea="Luận điểm chính: tuổi rời trường phổ quát kìm lại thiếu niên sẵn sàng đào tạo ngoài trường",
    words=["universal school-leaving age", "recognised training outside school"])
replace_matching(
    Y, DE,
    "A fixed attendance rule does not necessarily address why a student struggles with the curriculum or classroom setting.",
    en="Age alone does not show whether continued schooling or supervised work-based learning will develop a particular teenager's skills more effectively.",
    vi="Tuổi đơn thuần không cho thấy việc tiếp tục ở trường hay học qua công việc có giám sát sẽ phát triển kỹ năng của một thiếu niên cụ thể hiệu quả hơn.",
    idea="Lý do trực tiếp: tuổi đơn thuần không cho thấy lộ trình nào phát triển kỹ năng hiệu quả hơn",
    words=["Age alone", "work-based learning"])
replace_matching(
    Y, DE,
    "When a timetable provides no suitable practical route, some pupils may lose motivation despite regular attendance.",
    en="When the rule delays entry into a suitable apprenticeship, some pupils may lose motivation despite regular attendance at school.",
    vi="Khi quy định làm chậm việc bước vào chương trình học nghề phù hợp, một số học sinh có thể mất động lực dù vẫn đi học đều.",
    idea="Cơ chế: quy định làm chậm học nghề phù hợp khiến học sinh mất động lực",
    words=["delays entry into a suitable apprenticeship", "lose motivation"])
replace_matching(
    Y, DE,
    "Without a recognised alternative, the pupil may withdraw from class activities rather than build demonstrable competence.",
    en="Without access to that recognised alternative until 18, the pupil may withdraw from class activities rather than build demonstrable competence.",
    vi="Nếu không được tiếp cận phương án được công nhận ấy cho tới 18 tuổi, em có thể rút lui khỏi hoạt động lớp thay vì phát triển năng lực có thể chứng minh.",
    idea="Hệ quả: không được tiếp cận phương án được công nhận tới 18 tuổi khiến em rút lui khỏi hoạt động lớp",
    words=["recognised alternative", "demonstrable competence"])
replace_matching(
    Y, DE,
    "For example, a learner keen on construction skills may repeatedly fail abstract assessments while doing well in supervised workshops.",
    en="For example, a learner keen on construction skills may make little progress in subjects unrelated to construction while doing well in supervised workshops.",
    vi="Ví dụ, người học thích kỹ năng xây dựng có thể ít tiến bộ ở những môn không liên quan tới xây dựng dù làm tốt trong xưởng thực hành có giám sát.",
    idea="Ví dụ: ít tiến bộ ở môn không liên quan, làm tốt trong xưởng có giám sát",
    words=["construction skills", "supervised workshops"])
replace_matching(
    Y, DE,
    "An inflexible attendance policy can also make classroom behaviour harder to manage when underlying learning needs go unmet.",
    en="Delaying a suitable training place can also waste years in which practical skills could have been built under supervision.",
    vi="Làm chậm một suất đào tạo phù hợp cũng có thể lãng phí những năm mà kỹ năng thực hành lẽ ra đã được xây dựng dưới sự giám sát.",
    idea="Cơ chế: làm chậm suất đào tạo phù hợp lãng phí năm xây dựng kỹ năng thực hành",
    words=["suitable training place", "practical skills"])
replace_matching(
    Y, DE,
    "A student who cannot follow a fast-paced academic course may interrupt lessons rather than admit they need a different pathway.",
    en="A teenager ready to train as an electrician, for example, may spend two years waiting for a place that supervised training could have filled productively.",
    vi="Chẳng hạn, một thiếu niên sẵn sàng học nghề điện có thể dành hai năm chờ một suất mà đào tạo có giám sát lẽ ra đã lấp đầy một cách hiệu quả.",
    idea="Ví dụ: chờ hai năm thay vì đào tạo nghề điện có giám sát",
    words=["train as an electrician", "supervised training"])
replace_matching(
    Y, DE,
    "Repeated disruptions reduce teaching time for classmates and do little to develop the original pupil’s strengths.",
    en="Those lost years cannot be recovered simply by starting the same training later.",
    vi="Những năm đã mất ấy không thể lấy lại chỉ bằng cách bắt đầu cùng chương trình đào tạo muộn hơn.",
    idea="Hệ quả: năm đã mất không lấy lại được bằng cách bắt đầu đào tạo muộn hơn",
    words=["lost years", "starting the same training later"])
# largely_disagree forced / same route
replace_matching(
    Y, DE,
    "However, I largely disagree that everyone should be forced to stay until 18, as some teenagers are better suited to vocational training or work-based learning.",
    en="However, I largely disagree that everyone should be required to stay at school until 18, as some teenagers are better suited to vocational training or work-based learning outside school.",
    vi="Tuy nhiên, tôi phần lớn không đồng ý rằng mọi người nên bị yêu cầu ở trường tới 18 tuổi, vì một số thiếu niên phù hợp hơn với đào tạo nghề hoặc học qua công việc ngoài trường.",
    idea="Luận điểm chính: phần lớn không đồng ý yêu cầu mọi người ở trường tới 18 tuổi",
    words=["required to stay at school until 18", "work-based learning outside school"])
set_rec(Y, DE, "largely_disagree", "conclusion", None, "conclusion",
        en="I therefore largely oppose requiring everyone to stay at school until 18: the benefits for many students do not justify delaying suitable vocational training or work-based learning for those better suited to it.",
        vi="Vì vậy, tôi phần lớn phản đối việc yêu cầu mọi người ở trường tới 18 tuổi: lợi ích cho nhiều học sinh không biện minh cho việc làm chậm đào tạo nghề hoặc học qua công việc phù hợp đối với những em hợp với lộ trình đó hơn.",
        idea="Khép lập luận: phần lớn phản đối yêu cầu mọi người ở trường tới 18 tuổi",
        words=["requiring everyone to stay at school until 18", "delaying suitable vocational training"])
# largely_agree concession: conditional, not a strawman single route
replace_matching(
    Y, DE,
    "Admittedly, a single academic route would not suit some teenagers, who learn better through practical subjects.",
    en="Admittedly, schooling until 18 would not suit some teenagers if it meant only academic subjects, because they learn better through practical programmes.",
    vi="Phải thừa nhận rằng học ở trường tới 18 tuổi sẽ không hợp một số thiếu niên nếu chỉ gồm môn học thuật, vì các em học tốt hơn qua chương trình thực hành.",
    idea="Nhượng bộ: học tới 18 tuổi chỉ gồm môn học thuật sẽ không hợp một số thiếu niên",
    words=["schooling until 18", "practical programmes"])
replace_matching(
    Y, DE,
    "Admittedly, a single academic route would not suit some teenagers, who need practical vocational programmes within their schooling until 18.",
    en="Admittedly, schooling until 18 would not suit some teenagers if it meant only academic subjects, because they need practical vocational programmes within their schooling.",
    vi="Phải thừa nhận rằng học ở trường tới 18 tuổi sẽ không hợp một số thiếu niên nếu chỉ gồm môn học thuật, vì các em cần chương trình hướng nghiệp thực tế trong thời gian học ở trường.",
    idea="Nhượng bộ: học tới 18 tuổi chỉ gồm môn học thuật sẽ không hợp một số thiếu niên",
    words=["schooling until 18", "practical vocational programmes"])
phrase_replace(Y, DE,
               en_pairs=[("provided schools offer suitable practical options rather than a single academic route",
                          "provided schools offer suitable practical options alongside academic subjects")],
               vi_pairs=[("với điều kiện trường học có các lựa chọn thực hành phù hợp thay vì chỉ một lộ trình học thuật",
                          "với điều kiện trường học có các lựa chọn thực hành phù hợp bên cạnh môn học thuật")])
add_pair(Y, DE, "buộc thanh thiếu niên mất hứng thú tiếp tục ở trong lớp học không phù hợp còn có thể làm suy giảm môi trường học tập của chính các em và bạn cùng lớp",
         "tuổi rời trường áp dụng cho mọi người cũng có thể kìm lại thiếu niên đã sẵn sàng cho đào tạo được công nhận ngoài trường")
add_pair(Y, DE, "quy định đi học cố định không nhất thiết giải quyết được nguyên nhân khiến học sinh khó theo kịp chương trình hoặc không phù hợp với môi trường lớp học",
         "tuổi đơn thuần không cho thấy việc tiếp tục ở trường hay học qua công việc có giám sát sẽ phát triển kỹ năng hiệu quả hơn")
add_pair(Y, DE, "một lộ trình học thuật duy nhất sẽ không hợp một số thanh thiếu niên",
         "học ở trường tới 18 tuổi chỉ gồm môn học thuật sẽ không hợp một số thiếu niên")
add_pair(Y, DE, "tôi phần lớn không đồng ý rằng mọi người nên bị buộc ở lại đến 18 tuổi",
         "tôi phần lớn không đồng ý rằng mọi người nên bị yêu cầu ở trường tới 18 tuổi")
add_pair(Y, DE, "tôi hoàn toàn không đồng ý rằng mọi người phải ở cùng một môi trường học đường đến 18 tuổi",
         "tôi hoàn toàn không đồng ý rằng mọi người nên bị yêu cầu ở trường tới 18 tuổi")

# =====================================================================
# 2025 de81 healthier-food scope (subsidy = fruit and vegetables)
# =====================================================================
Y, DE = 2025, "de81"
set_rec(Y, DE, "view_b_stronger", "conclusion", None, "conclusion",
        en="On balance, taxing unhealthy products is a more effective and financially sustainable way to improve public nutrition, even though subsidising fruit and vegetables has merit.",
        vi="Xét tổng thể, đánh thuế sản phẩm không lành mạnh là cách hiệu quả và bền vững tài chính hơn để cải thiện dinh dưỡng cộng đồng, dù trợ giá trái cây và rau quả cũng có giá trị.",
        idea="Đánh thuế sản phẩm không lành mạnh hiệu quả hơn, dù trợ giá trái cây và rau quả cũng có giá trị")
set_rec(Y, DE, "integrated", "intro", None, "intro2",
        en="Governments should combine subsidies that lower the price of fruit and vegetables with targeted taxes on clearly unhealthy products, using part of the tax revenue to help lower-income consumers afford fruit and vegetables.",
        vi="Chính phủ nên kết hợp trợ cấp để giảm giá rau quả với thuế có mục tiêu đối với các sản phẩm rõ ràng không lành mạnh, đồng thời dùng một phần nguồn thu để giúp người tiêu dùng thu nhập thấp mua được trái cây và rau quả.",
        idea="Lập trường của bài: kết hợp trợ cấp rau quả với thuế có mục tiêu, dùng nguồn thu giúp người thu nhập thấp mua rau quả",
        words=["targeted taxes", "afford fruit and vegetables"])
replace_matching(
    Y, DE,
    "By applying taxes on junk food, governments can both reduce consumption and use the revenue to subsidise healthy alternatives.",
    en="By taxing clearly unhealthy products, governments can both reduce consumption and use the revenue to subsidise fruit and vegetables.",
    vi="Bằng cách đánh thuế các sản phẩm rõ ràng không lành mạnh, chính phủ có thể vừa giảm tiêu thụ vừa dùng doanh thu để trợ giá trái cây và rau quả.",
    idea="Cơ chế: thuế sản phẩm không lành mạnh giảm tiêu thụ và tài trợ trợ giá rau quả",
    words=["taxing clearly unhealthy products", "subsidise fruit and vegetables"])
replace_matching(
    Y, DE,
    "Linking revenue from carefully targeted sugar taxes to produce vouchers could make the policy more equitable by easing the healthy-food costs borne by low-income households.",
    en="Linking revenue from carefully targeted sugar taxes to produce vouchers could make the policy more equitable by easing the cost of fruit and vegetables borne by low-income households.",
    vi="Dùng nguồn thu từ thuế đường được thiết kế có mục tiêu để hỗ trợ phiếu mua rau quả có thể khiến chính sách công bằng hơn, vì giúp giảm chi phí trái cây và rau quả đối với các hộ thu nhập thấp.",
    idea="Tổng hợp hai phía: nguồn thu thuế đường hỗ trợ phiếu mua rau quả, giảm chi phí rau quả cho hộ thu nhập thấp",
    words=["produce vouchers", "cost of fruit and vegetables"])
set_rec(Y, DE, "integrated", "conclusion", None, "conclusion",
        en="Combining fruit-and-vegetable subsidies with targeted taxes on clearly unhealthy products offers the strongest balance, especially if tax revenue is recycled into making fruit and vegetables affordable for lower-income consumers.",
        vi="Kết hợp trợ giá trái cây và rau quả với thuế có mục tiêu lên sản phẩm rõ ràng không lành mạnh tạo ra cân bằng tốt nhất, nhất là khi nguồn thu thuế được dùng để giúp người thu nhập thấp mua được trái cây và rau quả.",
        idea="Khép lập luận: kết hợp trợ giá trái cây và rau quả với thuế có mục tiêu tạo cân bằng tốt nhất",
        words=["fruit-and-vegetable subsidies", "targeted taxes"],
        structure="[kết luận: nhắc lại lập trường và hai ý chính] + if [điều kiện] — cụm then chốt: fruit-and-vegetable subsidies.")
positions[(Y, DE, "integrated")] = ("Chính phủ nên kết hợp trợ cấp để giảm giá rau quả với thuế có mục tiêu đối với các sản phẩm rõ ràng không lành mạnh, đồng thời dùng một phần nguồn thu để giúp người tiêu dùng thu nhập thấp mua được trái cây và rau quả.")
add_pair(Y, DE, "kết hợp trợ giá thực phẩm lành mạnh với thuế có mục tiêu",
         "kết hợp trợ giá trái cây và rau quả với thuế có mục tiêu")
add_pair(Y, DE, "trợ giá thực phẩm lành mạnh cũng có giá trị",
         "trợ giá trái cây và rau quả cũng có giá trị")
add_pair(Y, DE, "dùng doanh thu để trợ giá các lựa chọn lành mạnh",
         "dùng doanh thu để trợ giá trái cây và rau quả")
add_pair(Y, DE, "hỗ trợ lựa chọn lành mạnh hơn cho người có thu nhập thấp",
         "giúp người tiêu dùng thu nhập thấp mua được trái cây và rau quả")

# =====================================================================
# 2026 de5 domestic examples -> urgent global problems, national remedies
# =====================================================================
Y, DE = 2026, "de5"
replace_matching(
    Y, DE,
    "Housing shortages, school quality, local healthcare capacity and domestic inequality can often be improved through national budgets, institutions and regulation.",
    en="Urban air pollution, plastic waste, preventable disease and unsafe water are urgent problems worldwide, yet many of their causes can be tackled through national budgets, institutions and regulation.",
    vi="Ô nhiễm không khí đô thị, rác thải nhựa, bệnh có thể phòng ngừa và nước không an toàn là những vấn đề cấp bách trên toàn thế giới, nhưng nhiều nguyên nhân của chúng có thể được xử lý bằng ngân sách, thể chế và quy định quốc gia.",
    idea="Lý do trực tiếp: vấn đề cấp bách toàn cầu như ô nhiễm không khí, rác nhựa, bệnh phòng ngừa được, nước không an toàn có nhiều nguyên nhân xử lý được bằng chính sách quốc gia",
    words=["Urban air pollution", "national budgets, institutions and regulation"])
replace_matching(
    Y, DE,
    "If local rules prevent flats from being built near jobs, the government can change those rules without waiting for neighbouring countries.",
    en="If vehicle emissions are a major source of a city's air pollution, the government can tighten emission standards and expand public transport without waiting for neighbouring countries.",
    vi="Nếu khí thải phương tiện là nguồn chính gây ô nhiễm không khí của một thành phố, chính phủ có thể siết tiêu chuẩn khí thải và mở rộng giao thông công cộng mà không cần chờ các nước láng giềng.",
    idea="Cụ thể hóa: siết tiêu chuẩn khí thải và mở rộng giao thông công cộng xử lý ô nhiễm không khí đô thị",
    words=["vehicle emissions", "emission standards"])
replace_matching(
    Y, DE,
    "If more homes are then built where demand is greatest, households have more alternatives to competing for the same limited stock.",
    en="Cleaner air in that city then reduces a worldwide health risk locally, even before other countries adopt the same measures.",
    vi="Không khí sạch hơn ở thành phố đó khi ấy giảm tại chỗ một rủi ro sức khỏe mang tính toàn cầu, ngay cả trước khi các nước khác áp dụng biện pháp tương tự.",
    idea="Hệ quả: không khí sạch hơn giảm tại chỗ rủi ro sức khỏe toàn cầu",
    words=["Cleaner air", "worldwide health risk"])
replace_matching(
    Y, DE,
    "A government can direct teachers and transport funding towards rural districts where distance and staff shortages prevent regular attendance.",
    en="A government can fund shade, ventilation and heat warnings for schools and clinics in districts most exposed to extreme heat.",
    vi="Chính phủ có thể tài trợ bóng mát, thông gió và cảnh báo nắng nóng cho trường học và phòng khám ở khu vực chịu nắng nóng cực đoan nhất.",
    idea="Cụ thể hóa: tài trợ bóng mát, thông gió, cảnh báo nắng nóng cho trường học và phòng khám",
    words=["heat warnings", "extreme heat"])
replace_matching(
    Y, DE,
    "As more children can reach a staffed school, attendance can improve regardless of whether neighbouring countries adopt the same policy.",
    en="Fewer heat-related illnesses then occur in those districts, regardless of whether neighbouring countries adopt the same policy.",
    vi="Khi đó số ca bệnh liên quan nắng nóng ở các khu vực ấy giảm, dù nước láng giềng có áp dụng chính sách tương tự hay không.",
    idea="Hệ quả: số ca bệnh liên quan nắng nóng giảm dù nước láng giềng không áp dụng chính sách tương tự",
    words=["heat-related illnesses", "neighbouring countries"])
set_rec(Y, DE, "largely_agree", "intro", None, "intro2",
        en="Although national action can resolve some urgent global problems, I largely agree that international cooperation is indispensable for most urgent global problems because key causes and risks repeatedly cross national borders.",
        vi="Dù hành động quốc gia có thể giải quyết một số vấn đề toàn cầu cấp bách, tôi phần lớn đồng ý rằng hợp tác quốc tế là không thể thiếu đối với phần lớn vấn đề toàn cầu cấp bách, bởi những nguyên nhân và rủi ro quan trọng thường xuyên vượt qua biên giới.",
        idea="Lập trường của bài: hợp tác quốc tế không thể thiếu với phần lớn vấn đề toàn cầu cấp bách")
set_rec(Y, DE, "largely_agree", "conclusion", None, "conclusion",
        en="I largely agree that international cooperation is needed to solve most urgent global problems, since major risks frequently extend beyond any one country’s reach. National action remains decisive where the principal causes lie within one country.",
        vi="Tôi phần lớn đồng ý rằng cần hợp tác quốc tế để giải quyết phần lớn vấn đề toàn cầu cấp bách, vì những rủi ro lớn thường vượt ngoài khả năng ứng phó riêng của một quốc gia. Hành động quốc gia vẫn có vai trò quyết định nếu nguyên nhân chính nằm trong một quốc gia.",
        idea="Khép lập luận: cần hợp tác quốc tế với phần lớn vấn đề toàn cầu cấp bách; hành động quốc gia quyết định khi nguyên nhân chính trong nước")
set_rec(Y, DE, "largely_disagree", "intro", None, "intro2",
        en="Although international cooperation is essential for some cross-border threats, I largely disagree that most urgent global problems can only be solved this way: national institutions and policies can independently resolve many of their underlying causes.",
        vi="Dù hợp tác quốc tế là thiết yếu đối với một số mối đe dọa xuyên biên giới, tôi phần lớn không đồng ý rằng hầu hết vấn đề toàn cầu cấp bách chỉ có thể được giải quyết theo cách này: thể chế và chính sách quốc gia có thể tự xử lý nhiều nguyên nhân nền tảng.",
        idea="Lập trường của bài: phần lớn không đồng ý hợp tác quốc tế là cách duy nhất, chính sách quốc gia xử lý nhiều nguyên nhân nền tảng")
set_rec(Y, DE, "largely_disagree", "conclusion", None, "conclusion",
        en="I largely disagree that international cooperation is the only way to tackle most urgent global problems. Cooperation is essential for genuinely cross-border threats, but many urgent global problems have national causes that governments can address independently.",
        vi="Tôi phần lớn không đồng ý rằng hợp tác quốc tế là cách duy nhất để xử lý phần lớn vấn đề toàn cầu cấp bách. Hợp tác thiết yếu đối với các mối đe dọa thực sự xuyên biên giới, nhưng nhiều vấn đề toàn cầu cấp bách có nguyên nhân quốc gia mà chính phủ có thể tự xử lý.",
        idea="Khép lập luận: hợp tác quốc tế không phải cách duy nhất, nhiều vấn đề toàn cầu cấp bách có nguyên nhân quốc gia")
add_pair(Y, DE, "thiếu nhà ở, chất lượng trường học, năng lực y tế địa phương và bất bình đẳng trong nước thường có thể được cải thiện bằng ngân sách, thể chế và quy định quốc gia",
         "ô nhiễm không khí đô thị, rác thải nhựa, bệnh có thể phòng ngừa và nước không an toàn là vấn đề cấp bách toàn cầu nhưng nhiều nguyên nhân xử lý được bằng chính sách quốc gia")
add_pair(Y, DE, "chính phủ có thể sửa quy định mà không cần chờ các nước láng giềng",
         "chính phủ có thể siết tiêu chuẩn khí thải và mở rộng giao thông công cộng mà không cần chờ các nước láng giềng")
add_pair(Y, DE, "các hộ sẽ có thêm lựa chọn thay vì cạnh tranh cho cùng một lượng nhà hạn chế",
         "không khí sạch hơn giảm tại chỗ một rủi ro sức khỏe mang tính toàn cầu")

# =====================================================================
# 2026 de128 overall rate (net of displacement / new digital offending)
# =====================================================================
Y, DE = 2026, "de128"
set_rec(Y, DE, "largely_agree", "body2", "primary", "b2s1",
        en="Technology can lower the overall crime rate when detection and prevention are applied widely enough to outweigh displacement and new digital offending.",
        vi="Công nghệ có thể làm giảm tỷ lệ tội phạm tổng thể khi phát hiện và phòng ngừa được áp dụng đủ rộng để vượt qua sự dịch chuyển tội phạm và các hành vi phạm tội số mới.",
        idea="Luận điểm chính: công nghệ giảm tỷ lệ tội phạm tổng thể khi lợi ích vượt dịch chuyển và tội phạm số mới",
        words=["overall crime rate", "outweigh displacement"])
set_rec(Y, DE, "largely_agree", "body2", "primary", "b2s2",
        en="Cameras, digital records, biometric security and data analysis can provide evidence, identify patterns and deter offences across many settings, not only in places that happen to be monitored.",
        vi="Camera, hồ sơ số, bảo mật sinh trắc và phân tích dữ liệu có thể cung cấp bằng chứng, nhận diện mô hình và răn đe vi phạm trong nhiều bối cảnh, không chỉ ở nơi tình cờ được giám sát.",
        idea="Lý do trực tiếp: bằng chứng và răn đe trong nhiều bối cảnh, không chỉ nơi được giám sát",
        words=["data analysis", "deter offences"])
set_rec(Y, DE, "largely_agree", "body2", "primary", "b2_six_p_result",
        en="Repeated across many investigations, clearer evidence helps identify and stop repeat offenders, so offences prevented or solved can outnumber those merely displaced to another target.",
        vi="Lặp lại trong nhiều cuộc điều tra, bằng chứng rõ hơn giúp nhận diện và ngăn người phạm tội nhiều lần, nên số vụ được ngăn ngừa hoặc phá được có thể nhiều hơn số vụ chỉ dịch chuyển sang mục tiêu khác.",
        idea="Hệ quả: số vụ ngăn ngừa hoặc phá được nhiều hơn số vụ chỉ dịch chuyển mục tiêu",
        words=["repeat offenders", "outnumber those merely displaced"],
        structure="[hệ quả trực tiếp của cơ chế đã nêu] + so [hệ quả] — cụm then chốt: repeat offenders.")
set_rec(Y, DE, "largely_agree", "body2", "editorial_2026_alternative", "b2s1",
        en="Technology can lower the overall crime rate when detection and prevention are applied widely enough to outweigh displacement and new digital offending.",
        vi="Công nghệ có thể làm giảm tỷ lệ tội phạm tổng thể khi phát hiện và phòng ngừa được áp dụng đủ rộng để vượt qua sự dịch chuyển tội phạm và các hành vi phạm tội số mới.",
        idea="Luận điểm chính: công nghệ giảm tỷ lệ tội phạm tổng thể khi lợi ích vượt dịch chuyển và tội phạm số mới",
        words=["overall crime rate", "outweigh displacement"])
set_rec(Y, DE, "largely_agree", "body2", "editorial_2026_alternative", "b2s2",
        en="Cameras, digital records, biometric security and data analysis can provide evidence, identify patterns and deter offences across many settings, not only in places that happen to be monitored.",
        vi="Camera, hồ sơ số, bảo mật sinh trắc và phân tích dữ liệu có thể cung cấp bằng chứng, nhận diện mô hình và răn đe vi phạm trong nhiều bối cảnh, không chỉ ở nơi tình cờ được giám sát.",
        idea="Lý do trực tiếp: bằng chứng và răn đe trong nhiều bối cảnh, không chỉ nơi được giám sát",
        words=["data analysis", "deter offences"])
set_rec(Y, DE, "largely_agree", "body2", "editorial_2026_alternative", "b2_six_a_result",
        en="Applied across many payment systems, such checks can prevent losses on a large scale, contributing to a lower overall rate rather than merely shifting fraud to one unprotected account.",
        vi="Áp dụng trên nhiều hệ thống thanh toán, các kiểm tra như vậy có thể ngăn tổn thất trên quy mô lớn, góp phần làm giảm tỷ lệ tổng thể thay vì chỉ chuyển gian lận sang một tài khoản không được bảo vệ.",
        idea="Hệ quả: ngăn tổn thất quy mô lớn góp phần giảm tỷ lệ tổng thể",
        words=["lower overall rate", "prevent losses on a large scale"])
add_pair(Y, DE, "công nghệ có thể giảm một số loại tội phạm bằng cách tăng khả năng bị phát hiện và khiến mục tiêu khó bị tấn công hơn",
         "công nghệ có thể làm giảm tỷ lệ tội phạm tổng thể khi phát hiện và phòng ngừa đủ rộng để vượt dịch chuyển và tội phạm số mới")
add_pair(Y, DE, "tái dựng rõ hơn cho người điều tra cơ sở tốt hơn để quyết định theo đầu mối nào",
         "số vụ được ngăn ngừa hoặc phá được có thể nhiều hơn số vụ chỉ dịch chuyển sang mục tiêu khác")

# =====================================================================
# 2026 de117 best comparison (agree stances must beat alternatives)
# =====================================================================
Y, DE = 2026, "de117"
set_rec(Y, DE, "largely_agree", "body2", "primary", "b2_six_p_result",
        en="A novice who is better able to resist that pressure may avoid a danger that vehicle-handling skills alone would not prevent. That advantage over training, enforcement and junction design is why the age rule can be the best overall measure: it removes the highest-risk combination from independent driving instead of only reducing its effects.",
        vi="Người mới chống được áp lực đó tốt hơn có thể tránh nguy hiểm mà riêng kỹ năng điều khiển xe không ngăn được. Ưu thế đó so với đào tạo, thực thi và thiết kế giao lộ là lý do quy định tuổi có thể là biện pháp tốt nhất xét tổng thể: nó loại bỏ tổ hợp rủi ro cao nhất khỏi việc lái độc lập thay vì chỉ giảm hệ quả của tổ hợp ấy.",
        idea="Hệ quả: quy định tuổi tốt nhất xét tổng thể vì loại bỏ tổ hợp rủi ro cao nhất khỏi lái độc lập, hơn đào tạo/thực thi/thiết kế giao lộ",
        words=["resist that pressure", "best overall measure"])
set_rec(Y, DE, "largely_agree", "body2", "alternative", "b2_six_a_result",
        en="The rule therefore reduces exposure to that situation during the restricted period even if the person still needs training later. Unlike training or enforcement alone, it removes that exposure altogether, which is why it can outperform measures that only reduce risk while the youngest novices still drive independently.",
        vi="Quy định giảm mức tiếp xúc với tình huống đó trong thời gian giới hạn dù người đó vẫn cần đào tạo sau này. Khác với riêng đào tạo hay thực thi, nó loại bỏ hoàn toàn sự tiếp xúc ấy, nên có thể hiệu quả hơn các biện pháp chỉ giảm rủi ro trong khi người mới trẻ nhất vẫn lái độc lập.",
        idea="Hệ quả: loại bỏ hoàn toàn tiếp xúc rủi ro, hiệu quả hơn biện pháp chỉ giảm rủi ro",
        words=["reduces exposure", "outperform measures"])
set_rec(Y, DE, "completely_agree", "body2", "primary", "b2s2",
        en="Training, graduated licensing and enforcement still leave the youngest novices driving independently in some conditions, whereas an age threshold delays that exposure and can be checked at the point of licensing.",
        vi="Đào tạo, cấp bằng theo giai đoạn và thực thi vẫn để người mới trẻ nhất lái độc lập trong một số điều kiện, trong khi ngưỡng tuổi trì hoãn sự tiếp xúc đó và có thể được kiểm tra ngay khi cấp bằng.",
        idea="Lý do trực tiếp: đào tạo/cấp bằng theo giai đoạn/thực thi vẫn để người mới trẻ nhất lái độc lập, ngưỡng tuổi trì hoãn tiếp xúc",
        words=["graduated licensing", "age threshold"])
set_rec(Y, DE, "completely_agree", "body2", "primary", "b2_six_p_result",
        en="A change in the threshold can therefore be put into practice through the existing licensing process. That combination of delayed exposure and simple enforcement is what makes it stronger than design or training measures that leave the youngest beginners on the road.",
        vi="Thay đổi ngưỡng có thể được thực hiện qua quy trình cấp bằng hiện có. Tổ hợp trì hoãn tiếp xúc và thực thi đơn giản ấy khiến nó mạnh hơn các biện pháp thiết kế hay đào tạo vẫn để người mới trẻ nhất tham gia giao thông.",
        idea="Hệ quả: trì hoãn tiếp xúc cộng thực thi đơn giản mạnh hơn thiết kế/đào tạo",
        words=["change in the threshold", "delayed exposure"])
set_rec(Y, DE, "completely_agree", "body2", "alternative", "b2_six_a_result",
        en="A common boundary also reduces disagreements about whether an individual applicant should receive an exception. Unlike graduated licensing or training, it delays independent driving itself, so the youngest beginners are not exposed to the highest-risk period at all.",
        vi="Một ngưỡng chung cũng giúp giảm bất đồng về việc có nên cho một ứng viên cụ thể hưởng ngoại lệ hay không. Khác với cấp bằng theo giai đoạn hay đào tạo, nó trì hoãn chính việc lái độc lập, nên người mới trẻ nhất không tiếp xúc với giai đoạn rủi ro cao nhất.",
        idea="Hệ quả: trì hoãn chính việc lái độc lập, khác cấp bằng theo giai đoạn hay đào tạo",
        words=["common boundary", "delays independent driving"])
add_pair(Y, DE, "chống áp lực tránh nguy hiểm kỹ năng không ngăn",
         "quy định tuổi tốt nhất xét tổng thể vì loại bỏ tổ hợp rủi ro cao nhất khỏi lái độc lập, hơn đào tạo/thực thi/thiết kế giao lộ")
add_pair(Y, DE, "các chương trình nhằm thay đổi hành vi cần người tham gia tiếp tục vận dụng những điều đã học, còn điều kiện tuổi có thể được kiểm tra ngay khi cấp bằng",
         "đào tạo, cấp bằng theo giai đoạn và thực thi vẫn để người mới trẻ nhất lái độc lập trong một số điều kiện, trong khi ngưỡng tuổi trì hoãn sự tiếp xúc đó")
add_pair(Y, DE, "triển khai qua quy trình cấp bằng hiện có",
         "trì hoãn tiếp xúc cộng thực thi đơn giản mạnh hơn thiết kế/đào tạo")

# =====================================================================
# 2026 de132 only / stopped
# =====================================================================
Y, DE = 2026, "de132"
replace_matching(
    Y, DE,
    "Supporters of economic growth argue that it can reduce hunger and poverty because it expands employment, tax revenue and the resources available for basic services.",
    en="Supporters of economic growth argue that it is the only way to end hunger and poverty because it expands employment, tax revenue and the resources available for basic services.",
    vi="Người ủng hộ tăng trưởng kinh tế cho rằng đó là cách duy nhất để chấm dứt đói nghèo vì nó mở rộng việc làm, nguồn thu thuế và nguồn lực dành cho dịch vụ cơ bản.",
    idea="Luận điểm chính: người ủng hộ tăng trưởng cho rằng đó là cách duy nhất chấm dứt đói nghèo",
    words=["only way to end hunger and poverty", "basic services"])
replace_matching(
    Y, DE,
    "Critics of unrestricted growth argue that unrestricted growth can damage the environment when higher output depends on fossil fuels, extraction and land conversion.",
    en="Critics of economic growth argue that it damages the environment and should be stopped when higher output depends on fossil fuels, extraction and land conversion.",
    vi="Người phê phán tăng trưởng kinh tế cho rằng nó gây hại môi trường và nên bị dừng lại khi sản lượng cao hơn phụ thuộc vào nhiên liệu hóa thạch, khai thác tài nguyên và chuyển đổi đất.",
    idea="Luận điểm chính: người phê phán tăng trưởng cho rằng nó hại môi trường và nên bị dừng lại",
    words=["should be stopped", "land conversion"])
replace_matching(
    Y, DE,
    "Critics who want growth stopped argue that unrestricted growth can damage the environment when higher output depends on fossil fuels, extraction and land conversion.",
    vi="Người phê phán muốn dừng tăng trưởng cho rằng tăng trưởng không kiểm soát có thể gây hại môi trường khi sản lượng cao hơn phụ thuộc vào nhiên liệu hóa thạch, khai thác tài nguyên và chuyển đổi đất.",
    idea="Luận điểm chính: người phê phán muốn dừng tăng trưởng vì hại môi trường")
set_rec(Y, DE, "view_b_stronger", "body2", "primary", "b2s1",
        en="Growth that damages the environment should be stopped where higher output depends on fossil fuels, extraction and land conversion.",
        vi="Tăng trưởng gây hại môi trường nên bị dừng lại ở nơi sản lượng cao hơn phụ thuộc vào nhiên liệu hóa thạch, khai thác tài nguyên và chuyển đổi đất.",
        idea="Luận điểm chính: tăng trưởng hại môi trường nên bị dừng lại",
        words=["should be stopped", "land conversion"])
set_rec(Y, DE, "view_b_stronger", "body2", "editorial_2026_alternative", "b2s1",
        en="Growth that damages the environment should be stopped where higher output depends on fossil fuels, extraction and land conversion.",
        vi="Tăng trưởng gây hại môi trường nên bị dừng lại ở nơi sản lượng cao hơn phụ thuộc vào nhiên liệu hóa thạch, khai thác tài nguyên và chuyển đổi đất.",
        idea="Luận điểm chính: tăng trưởng hại môi trường nên bị dừng lại",
        words=["should be stopped", "land conversion"])
for route in ("primary", "editorial_2026_alternative"):
    set_rec(Y, DE, "view_a_stronger", "body2", route, "b2s1",
            en="Economic growth is indispensable for ending hunger and poverty where jobs and services do not yet exist, because it expands employment, tax revenue and the resources available for basic services; redistribution alone cannot create what is missing.",
            vi="Tăng trưởng kinh tế là không thể thiếu để chấm dứt đói nghèo ở nơi việc làm và dịch vụ chưa tồn tại, vì nó mở rộng việc làm, nguồn thu thuế và nguồn lực dành cho dịch vụ cơ bản; phân phối lại đơn thuần không thể tạo ra những gì còn thiếu.",
            idea="Luận điểm chính: tăng trưởng không thể thiếu nơi việc làm/dịch vụ chưa tồn tại, phân phối lại đơn thuần không tạo ra chúng",
            words=["indispensable for ending hunger and poverty", "redistribution alone"])
set_rec(Y, DE, "integrated", "conclusion", None, "conclusion",
        en="Overall, growth is not the only way to end hunger and poverty, since redistribution and public services also matter, and it need not be stopped altogether; but environmentally destructive projects should be stopped, and productive growth should be cleaner and more inclusive.",
        vi="Nhìn chung, tăng trưởng không phải cách duy nhất để chấm dứt đói nghèo, vì phân phối lại và dịch vụ công cũng quan trọng, và nó không cần bị dừng hoàn toàn; nhưng các dự án phá hủy môi trường nên bị dừng lại, còn tăng trưởng sản xuất nên sạch và bao trùm hơn.",
        idea="Khép lập luận: tăng trưởng không phải cách duy nhất và không cần dừng hoàn toàn, nhưng dự án phá hủy môi trường nên bị dừng lại",
        words=["not the only way", "should be stopped"],
        structure="Overall, [tổng hợp hai thân bài + lập trường giữ nguyên mức độ] + since [lý do] + but [vế đối lập] — cụm then chốt: not the only way.")
r = rec(Y, DE, "view_a_stronger", "conclusion", None, "conclusion")
if "indispensable rather than optional" not in r["en"]:
    set_rec(Y, DE, "view_a_stronger", "conclusion", None, "conclusion",
            en=r["en"] + " That is why growth, though not sufficient on its own, is indispensable rather than optional in such societies.",
            vi=r["vi"] + " Đó là lý do tăng trưởng, dù tự nó chưa đủ, là không thể thiếu chứ không phải tùy chọn ở những xã hội như vậy.",
            idea="Khép lập luận: tăng trưởng không thể thiếu chứ không phải tùy chọn ở xã hội thiếu việc làm/dịch vụ")
r = rec(Y, DE, "view_b_stronger", "conclusion", None, "conclusion")
if "only route out of poverty" not in r["en"]:
    set_rec(Y, DE, "view_b_stronger", "conclusion", None, "conclusion",
            en=r["en"] + " Nor is growth the only route out of poverty where protecting land and water preserves the livelihoods people already depend on.",
            vi=r["vi"] + " Tăng trưởng cũng không phải con đường duy nhất thoát nghèo ở nơi bảo vệ đất và nước giữ được sinh kế mà người dân đang dựa vào.",
            idea="Khép lập luận: dừng tăng trưởng hại sinh kế; tăng trưởng không phải con đường duy nhất thoát nghèo")
add_pair(Y, DE, "tăng trưởng kinh tế có thể giảm đói nghèo vì mở rộng việc làm, nguồn thu thuế và nguồn lực dành cho dịch vụ cơ bản",
         "người ủng hộ tăng trưởng cho rằng đó là cách duy nhất để chấm dứt đói nghèo vì mở rộng việc làm, nguồn thu thuế và nguồn lực dành cho dịch vụ cơ bản")
add_pair(Y, DE, "tăng trưởng không kiểm soát có thể gây hại môi trường khi sản lượng cao hơn phụ thuộc vào nhiên liệu hóa thạch, khai thác tài nguyên và chuyển đổi đất",
         "người phê phán tăng trưởng cho rằng nó gây hại môi trường và nên bị dừng lại khi sản lượng cao hơn phụ thuộc vào nhiên liệu hóa thạch, khai thác tài nguyên và chuyển đổi đất")
add_pair(Y, DE, "tăng trưởng không kiểm soát có thể gây hại môi trường khi sản lượng cao hơn phụ thuộc vào nhiên liệu hóa thạch",
         "tăng trưởng gây hại môi trường nên bị dừng lại ở nơi sản lượng cao hơn phụ thuộc vào nhiên liệu hóa thạch")
add_pair(Y, DE, "xã hội nghèo cần tăng trưởng sản xuất, nhưng tăng trưởng đó phải sạch và bao trùm hơn để giảm nghèo không phá hủy các hệ thống tự nhiên mà phúc lợi phụ thuộc vào",
         "tăng trưởng không phải cách duy nhất để chấm dứt đói nghèo và không cần bị dừng hoàn toàn, nhưng dự án phá hủy môi trường nên bị dừng lại")

# =====================================================================
# Verbatim intro1 corpus -> tab1 paraphrase
# =====================================================================
def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()


# paraphrase index exceptions: [0] itself verbatim / wrong agent / bad VI
CHOICE = {(2025, "de26"): 1, (2025, "de86"): 1, (2025, "de110"): 1,
          (2026, "de100"): 1, (2026, "de118"): 1}
CUE = {
    (2025, "de5"): "domestic appliances", (2025, "de7"): "economic progress",
    (2025, "de9"): "grow all their own food", (2025, "de10"): "single specialism",
    (2025, "de11"): "keep everything they earn", (2025, "de13"): "Public art",
    (2025, "de18"): "learn equally well at home", (2025, "de21"): "Retail opening hours",
    (2025, "de22"): "Imprisonment for every offender",
    (2025, "de23"): "delay having their first child",
    (2025, "de24"): "Cosmetic surgery", (2025, "de25"): "Competition for university places",
    (2025, "de26"): "Animal and plant numbers", (2025, "de28"): "Long periods away from family",
    (2025, "de29"): "Crime committed by children and teenagers",
    (2025, "de30"): "Arts subjects", (2025, "de41"): "Museums should entertain visitors",
    (2025, "de81"): "subsidise fruit and vegetables", (2025, "de83"): "purchasing decisions",
    (2025, "de86"): "paid entirely by the state", (2025, "de87"): "work from home",
    (2025, "de89"): "Greater spending on public transport",
    (2025, "de110"): "homes without gardens, balconies or yards",
    (2025, "de112"): "more government investment",
    (2026, "de24"): "Hosting international sports events",
    (2026, "de38"): "electronic games on handheld devices",
    (2026, "de39"): "Western-style clothes", (2026, "de65"): "act at once",
    (2026, "de66"): "little or nothing to teach us",
    (2026, "de100"): "fare-free public transport",
    (2026, "de106"): "country of origin", (2026, "de116"): "greatest advantage of being rich",
    (2026, "de117"): "minimum legal age",
    (2026, "de118"): "spread outwards in low-rise form",
    (2026, "de119"): "mega-cities of over 20 million inhabitants",
}
intro_replaced = []
for year in (2025, 2026):
    for de, topic in SRC[year].items():
        qs = [norm(x) for x in re.split(r"(?<=[.?!])\s+", topic["question"]) if x.strip()]
        verbatim = [st for st, sv in topic["stances"].items()
                    if "intro1" in sv.get("intro", {})
                    and norm(sv["intro"]["intro1"]["en"]) in qs]
        if not verbatim:
            continue
        para = PROMPTS[(year, de)]["tab1_paraphrase"]["paraphrases"][CHOICE.get((year, de), 0)]
        assert norm(para["en"]) not in qs, (year, de, para["en"])
        cue = CUE[(year, de)]
        assert cue.lower() in para["en"].lower(), (year, de, cue, para["en"])
        for stance in verbatim:
            set_rec(year, de, stance, "intro", None, "intro1",
                    en=para["en"], vi=para["vi"],
                    idea="Diễn đạt lại đề: " + para["vi"].rstrip("."),
                    words=[cue],
                    structure=f"[phạm vi và lượng từ của đề giữ nguyên] — cụm then chốt: {cue}.")
            intro_replaced.append((year, de, stance))

# =====================================================================
# Sync academic slots / tab3 for touched primary records; tab4/position
# =====================================================================
def rep_route(year, de, stance, section):
    routes = SRC[year][de]["stances"][stance][section]
    return "primary" if "primary" in routes else next(iter(routes))


synced = set()
for year, de, stance, section, route, slot in touched:
    if section in ("body1", "body2") and route != rep_route(year, de, stance, section):
        continue
    key = (year, de, stance, slot)
    if key in synced:
        continue
    synced.add(key)
    src_r = rec(year, de, stance, section, route, slot)
    acad_stance = PROMPTS[(year, de)]["stances"].get(stance)
    if not acad_stance:
        continue
    for s in acad_stance["slots"]:
        if s["slot"] == slot:
            s["en"], s["vi"], s["idea"], s["words"] = (
                src_r["en"], src_r["vi"], src_r["idea"], list(src_r["words"]))
            m = re.search(r"cụm then chốt: (.+)\.$", s.get("structure", ""))
            if m and m.group(1).lower() not in s["en"].lower():
                s["structure"] = s["structure"].replace(
                    f"cụm then chốt: {m.group(1)}.", f"cụm then chốt: {s['words'][0]}.")
            # explicit structure edits in source win for intro/conclusion rewrites
            if section in ("intro", "conclusion"):
                s["structure"] = src_r["structure"]
            break
    for t in acad_stance["tab3_sentence_structure"]:
        if t["slot"] == slot:
            slot_rec = next(s for s in acad_stance["slots"] if s["slot"] == slot)
            t["example_en"] = slot_rec["en"]
            t["formula"] = slot_rec["structure"]
            t["function"] = slot_rec["title"]
            break

def _chain(text, pairs):
    for a, b in pairs:
        text = text.replace(a, b)
    return text


for (year, de), pairs in tab4_pairs.items():
    # longest first so full sentences win over fragments
    pairs = sorted(set(pairs), key=lambda x: -len(x[0]))
    for stance in PROMPTS[(year, de)]["stances"].values():
        for a, b in pairs:
            stance["position"] = stance["position"].replace(a, b)
        stance["tab4_argument_chain"] = [
            _chain(c, pairs) for c in stance["tab4_argument_chain"]]
for (year, de, stance), pos in positions.items():
    PROMPTS[(year, de)]["stances"][stance]["position"] = pos


(ROOT / "2025.json").write_text(
    json.dumps(SRC[2025], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(ROOT / "2026.json").write_text(
    json.dumps(SRC[2026], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(ROOT / "academic-v2.json").write_text(
    json.dumps(ACAD, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"touched records: {len(touched)}; synced academic slots: {len(synced)}; "
      f"verbatim intro1 replaced: {len(intro_replaced)} "
      f"({len({(y, d) for y, d, _ in intro_replaced})} prompts)")
