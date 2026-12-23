#!/usr/bin/env python3
"""Round-24 data-overlay fixer (audit round 18).

Owns ONLY academic-v2.json.  Idempotent: set-to-value edits keyed by
(year, id, stance, slot/term); assembly repair accepts a candidate
only when its extended defect score is strictly lower than the
current part, so a second run is a no-op (counts re-print only).

Pipeline (integrator round 24): ... round23_source ->
round23_sync -> round23_overlay -> round24_source ->
round24_sync -> round24_overlay -> node check.js.
The integrator syncs slot EN/VI from source before this runs
(round24_sync); slot en/vi are never edited here except
Tab1/Tab2 and title/relation (title/function/idea-prefix)
fields, which round24_source has already propagated into the
source records so the sync preserves them.  Assembly parts
whose join no longer matches the synced EN (EN changed under
them, incl. sentence-count changes) are regenerated here.
Assembly join per sentence must equal the sentence exactly;
formula/structure stay in sync.
"""
import copy
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import round23_overlay as r23  # chunker, detectors, lexicon

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"
words_of = r23.words_of


def clean(w):
    return r23.clean(w).strip(".,;:")
EXTRA_VERBS = {"record", "acquire", "attack", "trigger", "reuse",
               "belong", "preserve", "involve", "decline", "exist",
               "remain", "study", "meet", "live", "change", "occur"}
EXTRA_NOUN_HOM = {"breaks", "charges", "targets", "family"}
NOUN_HOM2 = r23.NOUN_HOM | EXTRA_NOUN_HOM
VERBS2 = r23.VERBS | EXTRA_VERBS

# ------------------------------------------------------------------ A Tab1
# (year, id, paraphrase_index) -> (en, vi, note)
TAB1_EDITS = {
    (2025, "de14", 0): (
        "In some cities, public parks and open spaces are being turned "
        "into gardens where local residents can grow their own fruit "
        "and vegetables.",
        "Ở một số thành phố, công viên và không gian mở công cộng đang "
        "được chuyển thành vườn nơi cư dân địa phương có thể trồng rau "
        "quả của mình.",
        "Một mệnh đề duy nhất giữ đủ public, local, can và their own; "
        "are being turned giữ quá trình chuyển đổi."),
    (2025, "de3", 0): (
        "It is argued that public spending should favour skills and "
        "vocational training for practical work over university "
        "education.",
        "Người ta cho rằng chi tiêu công nên ưu tiên kỹ năng và đào tạo "
        "nghề cho công việc thực tiễn hơn giáo dục đại học.",
        "Giữ skills, for practical work và so sánh ưu tiên favour...over "
        "tương đương spend more...than; vi khớp It is argued/public "
        "spending."),
    (2025, "de26", 0): (
        "Animal and plant populations are falling in many countries, "
        "which raises questions about why this is happening and what "
        "measures can be taken to address the problem.",
        "Quần thể động vật và thực vật đang suy giảm ở nhiều quốc gia, "
        "đặt ra câu hỏi vì sao điều này xảy ra và biện pháp nào có thể "
        "được thực hiện để giải quyết vấn đề.",
        "Giữ many countries, cả animal/plant và cả hai câu hỏi nguyên "
        "nhân + biện pháp. Chỉ diễn đạt lại đề, không kèm hướng bài."),
    (2025, "de94", 1): (
        "Some countries devote large amounts of money to preparing "
        "athletes for major international competitions such as the "
        "Olympic Games or the FIFA World Cup, although some argue that "
        "the money would be better spent on encouraging children to "
        "take part in sport from an early age.",
        "Một số nước dành khoản tiền lớn để chuẩn bị vận động viên cho "
        "các giải đấu quốc tế lớn như Olympic hay FIFA World Cup, nhưng "
        "có ý kiến cho rằng số tiền đó sẽ được dùng tốt hơn để khuyến "
        "khích trẻ em tham gia thể thao từ nhỏ.",
        "Giữ some countries, large amounts, major international "
        "competitions, hai ví dụ giải và so sánh better spent; không "
        "đổi thành tranh luận tiền công nói chung."),
    (2026, "de130", 1): (
        "Even in a world of advanced science and technology, artists "
        "are still highly valued, which raises the question of what "
        "the arts can reveal about life that science and technology "
        "cannot.",
        "Ngay cả trong thế giới khoa học và công nghệ tiên tiến, nghệ "
        "sĩ vẫn được đánh giá cao, đặt ra câu hỏi nghệ thuật có thể hé "
        "lộ điều gì về cuộc sống mà khoa học và công nghệ không thể.",
        "Giữ artists are still highly valued và câu hỏi what...that "
        "science and technology cannot."),
    (2026, "de154", 0): (
        "Everyone should own a car, a TV and a fridge, but it is "
        "debated whether the disadvantages of this for society "
        "outweigh the advantages.",
        "Mọi người nên sở hữu ô tô, tivi và tủ lạnh, nhưng việc bất lợi "
        "của điều này đối với xã hội có lớn hơn lợi ích hay không vẫn "
        "gây tranh luận.",
        "Giữ nguyên dạng everyone should own, cả ba vật và for society; "
        "không đổi should thành điều kiện sở hữu giả định."),
    (2026, "de154", 1): (
        "The claim that everyone should own a car, a TV and a fridge "
        "raises the question of whether the disadvantages for society "
        "outweigh the advantages.",
        "Nhận định rằng mọi người nên sở hữu ô tô, tivi và tủ lạnh đặt "
        "ra câu hỏi liệu bất lợi đối với xã hội có lớn hơn lợi ích hay "
        "không.",
        "Giữ nguyên dạng everyone should own và phép cân disadvantages "
        "outweigh advantages; không thêm cơ chế buộc sở hữu."),
    # Corpus scan: note claims kept X, paraphrase drops X (true cases).
    (2026, "de1", 0): (
        "Fewer and fewer people today write by hand with a pen, pencil "
        "or brush, which raises questions about the causes of this "
        "trend and whether it is a positive or negative development.",
        "Ngày càng ít người viết tay bằng bút, bút chì hay bút lông, "
        "đặt ra câu hỏi về nguyên nhân của xu hướng này và liệu đây là "
        "diễn biến tích cực hay tiêu cực.",
        "Giữ fewer and fewer (xu hướng giảm dần), đủ ba dụng cụ và đủ "
        "hai câu hỏi causes + positive or negative development. Chỉ "
        "diễn đạt lại đề, không kèm hướng bài."),
    (2025, "de59", 0): (
        "Films and video recordings are claimed to teach us about how "
        "people lived in the past better than written documents.",
        "Một số người tin rằng phim và bản ghi hình dạy chúng ta về "
        "cách con người sống trong quá khứ tốt hơn tài liệu viết.",
        "Giữ films and video recordings (cả phim dựng lẫn bản ghi hình) "
        "và how people lived (đời sống, không chỉ sự kiện)."),
    (2026, "de44", 0): (
        "Some people say advertisements amuse or annoy them but do "
        "not influence their shopping.",
        "Một số người nói quảng cáo làm họ thích thú hoặc khó chịu "
        "nhưng không ảnh hưởng việc mua sắm của họ.",
        "Giữ some people (không thu hẹp thành shoppers) và hai tính "
        "chất amusing/annoying; không thêm completely, không chép "
        "nguyên văn câu đề."),
    (2025, "de54", 0): (
        "Increasing business and cultural contact between countries "
        "is welcomed by some for its many positive effects and feared "
        "by others because it can lead to a loss of national identity.",
        "Tiếp xúc thương mại và văn hoá ngày càng tăng giữa các quốc "
        "gia được một số người đón nhận vì nhiều tác động tích cực và "
        "bị người khác lo ngại vì nó có thể dẫn đến mất bản sắc dân tộc.",
        "Giữ increasing, business and cultural contact (cả hai loại "
        "tiếp xúc) và can lead to (khả năng, không khẳng định chắc chắn)."),
    (2025, "de105", 0): (
        "Public museums and art galleries will no longer be needed, "
        "some claim, because people can view historical objects and "
        "works of art online.",
        "Một số người cho rằng bảo tàng và phòng trưng bày nghệ thuật "
        "công cộng sẽ không còn cần thiết vì mọi người có thể xem hiện "
        "vật lịch sử và tác phẩm nghệ thuật trực tuyến.",
        "Giữ public, will no longer be needed (tương lai) và lý do xem "
        "trực tuyến."),
    (2025, "de58", 0): (
        "News outlets should carry more positive news stories.",
        "Các cơ quan báo chí nên đưa thêm nhiều tin tức tích cực hơn.",
        "Giữ more (nhiều hơn hiện tại, không phải chỉ đưa tin tích "
        "cực) và news stories."),
    (2025, "de38", 0): (
        "Raising the minimum legal driving age for cars and motorbikes "
        "is claimed to be the best way to make roads safer.",
        "Nâng độ tuổi tối thiểu hợp pháp để lái ô tô và xe máy được cho "
        "là cách tốt nhất để làm đường sá an toàn hơn.",
        "Giữ best (so sánh nhất toàn cục), minimum legal age và cả cars "
        "lẫn motorbikes."),
}

# ------------------------------------------------------------------ B titles
# (year, id, stance or None=all, slot or None=by EN, en or None) -> title
TITLE_EDITS = [
    (2025, "de78", "largely_disagree", "b2s4", None, "Hệ quả"),
    (2025, "de101", None, "b1s4", None, "Lý do bổ sung"),
    (2025, "de27", None, "b2s4", None, "Tổng hợp hai phía"),
    # limitation-title, no condition marker, retitle true (6 records)
    (2025, "de37", "agree", "b2s4", None, "Tổng hợp hai phía"),
    (2025, "de69", None, None,
     "Teenagers often make choices in peer settings that lie beyond "
     "their parents’ direct control.", "Cơ chế"),
    (2025, "de60", "disagree", "b2s4", None, "Tổng hợp hai phía"),
    (2026, "de49", "largely_agree", "b2s2", None, "Nhượng bộ"),
    (2026, "de117", "completely_agree", "b2_six_p_branch", None,
     "Cụ thể hóa"),
    (2026, "de56", "completely_agree", "b2_six_p_branch", None, "Cơ chế"),
    # de35 branch consequence -> specification (all stances, by EN)
    (2026, "de35", None, None,
     "Interest can prompt someone to keep practising after the work "
     "required by a course is finished.", "Cụ thể hóa"),
    (2026, "de35", None, None,
     "Researching entry requirements can reveal a constraint before "
     "someone commits to an expensive course.", "Cụ thể hóa"),
    # de53 detail relation/title mismatch align (all stances, by EN)
    (2026, "de53", None, None,
     "By contrast, a proposal that repeats the same procedure "
     "without addressing any unresolved question may add little "
     "evidence.", "So sánh"),
    (2026, "de53", None, None,
     "By contrast, successive grants for essentially the same "
     "procedure without a new question can add little to what is "
     "already known.", "So sánh"),
    (2026, "de53", None, None,
     "For example, a team investigating how to detect a weak signal "
     "may publish a procedure that other researchers can test with "
     "their own data.", "Minh họa"),
]

# ------------------------------------------------------------------ E Tab2
# (year, id, term) -> field edits
TAB2_EDITS = {
    (2026, "de96", "upstream"): {"near_synonym_conditions":
        "Trái nghĩa — không thay thế: downstream là hạ nguồn, ngược "
        "upstream (thượng nguồn, phía nguồn nước chảy tới)."},
    (2025, "de10", "in addition to their main field"):
        {"near_synonym_conditions":
         "Trái nghĩa — không thay thế: instead of là thay thế; in "
         "addition to là bổ sung thêm."},
    (2026, "de20", "year-round availability"):
        {"near_synonym_conditions":
         "Trái nghĩa — không thay thế: seasonal supply là nguồn theo "
         "mùa, ngược ý year-round (quanh năm)."},
    (2026, "de87", "targeted limits"): {"near_synonym_conditions":
        "Trái nghĩa — không thay thế: broad restrictions là hạn chế "
        "rộng; targeted limits chỉ chạm loại chi tiết gây hại cụ thể."},
    (2026, "de95", "targeted restrictions"):
        {"near_synonym_conditions":
         "Trái nghĩa về mức độ — không thay thế: complete ban là cấm "
         "toàn bộ; targeted restrictions chỉ chạm thực hành gây hại "
         "cụ thể."},
    (2025, "de30", "subject choices"): {"near_synonym_conditions":
        "Cùng nghĩa: hai cụm thay nhau được trong ngữ cảnh này; "
        "choice of subjects là cụm diễn giải, subject choices gọn hơn "
        "và là thuật ngữ thường dùng cho lựa chọn môn học thực tế."},
    (2026, "de137", "chains of stores"): {"near_synonym_conditions":
        "Cùng nghĩa: hai cụm thay nhau được trong ngữ cảnh này; store "
        "chains là cụm cố định thông dụng hơn, chains of stores ít cố "
        "định hơn."},
    (2025, "de1", "embed within existing subjects"): {
        "example_en": "Major international events can embed within "
                      "existing subjects, rather than being taught "
                      "as a separate subject.",
        "example_vi": "Nhà trường có thể lồng ghép các sự kiện quốc tế "
                      "quan trọng vào các môn hiện có thay vì dạy chúng "
                      "thành một môn riêng."},
    (2025, "de113", "largely disagree"): {"near_synonym_conditions":
        "Mainly disagree cùng mức độ phần lớn; largely là trạng từ "
        "mức độ (phần lớn), không có nghĩa 'một cách lớn'. I largely "
        "disagree that... giữ phán quyết một phần, chưa bác bỏ toàn bộ."},
    (2026, "de78", "learning a foreign language"):
        {"pos": "gerund phrase"},
    (2026, "de77", "high-emission travel"): {
        "example_en": "A fuel charge falls most heavily on "
                      "high-emission travel, such as frequent short "
                      "flights.",
        "example_vi": "Khoản thu nhiên liệu tác động nặng nhất lên "
                      "việc đi lại phát thải cao, chẳng hạn các chuyến "
                      "bay ngắn thường xuyên."},
    (2025, "de82", "eco-conscious"): {"near_synonym_conditions":
        "Environmentally aware chỉ nhận thức về môi trường; "
        "eco-conscious hàm ý lựa chọn và hành vi thân thiện với môi "
        "trường, nên không thay trực tiếp khi câu nói về hành động."},
    (2025, "de112", "science education"): {"near_synonym_conditions":
        "The teaching of science chỉ là việc dạy trên lớp; science "
        "education rộng hơn, gồm chương trình học, học phi chính quy "
        "và hiểu biết khoa học của công chúng."},
    (2026, "de141", "essential access"): {
        "vi": "quyền tiếp cận thiết yếu",
        "example_vi": "Quyền tiếp cận thiết yếu của cư dân khuyết tật "
                      "và xe giao hàng phải được bảo vệ khi việc dùng ô "
                      "tô bị hạn chế."},
    (2026, "de136", "perceptions of risk"): {"near_synonym_conditions":
        "Tương phản — không thay thế: actual risk là rủi ro thực tế; "
        "perceptions of risk là cảm nhận của con người về rủi ro."},
}

# ------------------------------------------------------- assembly detectors
def has_finite2(text):
    if r23.has_finite(text):
        return True
    ws = [clean(w) for w in text.split()]
    if any(w in r23.MODALS | r23.AUX for w in ws):
        return True
    for i, w in enumerate(ws):
        if i == 0:
            continue
        prev = ws[i - 1]
        if prev in ("to",) or prev in r23.MODALS:
            continue
        # plural/base subject + base verb: when industries change,
        # where staff and their families live, bills that will continue
        if (w in r23.BASE or w in EXTRA_VERBS) \
                and prev not in r23.DET | r23.PREP | r23.ADV \
                and not prev.endswith("ly"):
            return True
        # 3sg -s verb after a noun/pronoun subject, incl. verbs
        # outside the round23 lexicon: offence occurs, alternative
        # exists, person attacks, households acquire (base, plural)
        if prev not in r23.DET | r23.PREP | r23.ADV \
                and not prev.endswith("ly") \
                and w.endswith(("s", "es")) and len(w) > 3 \
                and (w[:-1] in r23.BASE | EXTRA_VERBS
                     or w[:-2] in r23.BASE | EXTRA_VERBS
                     or w in ("remains", "changes", "declines",
                              "exists", "studies", "occurs",
                              "attacks", "targets", "belongs")
                     or (w[:-1].endswith("e")
                         and not prev.endswith("s"))):
            return True
    return False


def part_defects(part, sentence):
    """Extended defect set: round23 classes minus known false
    positives, plus severed-subject classes the audit named."""
    defects = set(r23.assembly_defects(part, sentence))
    chunks = part.get("chunks", [])
    # false positives: base-form finite verb the old detector missed
    if "clause_no_finite_verb" in defects and all(
            has_finite2(c["text"]) for c in chunks
            if c["role"] in r23.CLAUSE_ROLES):
        defects.discard("clause_no_finite_verb")
    if "relative_clause_no_marker" in defects and any(
            re.match(r"(on|in|at|for|with|from|by|to)\s+"
                     r"(which|whom)\b", c["text"], re.I)
            for c in chunks if c["role"] == "relative_clause"):
        defects.discard("relative_clause_no_marker")
    # comma-list: coordinate VP conjunct after comma is not severed NP
    if "comma_list_severed" in defects:
        true_severed = False
        for i, c in enumerate(chunks[:-1]):
            nxt = chunks[i + 1]["text"]
            if c["text"].rstrip().endswith(",") and re.match(
                    r"(and|or)\b", nxt, re.I):
                ws = words_of(nxt)
                body = ws[1:]
                if body and body[0] in ("then", "also", "still"):
                    body = body[1:]
                if not body or body[0] not in r23.VERBS \
                        or body[0].endswith("ing"):
                    if r23.clause_subject_verb(
                            nxt.split(), 1, len(nxt.split())) is None:
                        true_severed = True
        if not true_severed:
            defects.discard("comma_list_severed")
    # coordinated VP conjunct (and usually require / and still
    # collect / and also stops) and coordinate clauses are not
    # severed NP conjuncts
    if "coordinated_np_adj_severed" in defects:
        true_severed = False
        for c in chunks:
            if not re.match(r"(and|or)\b", c["text"], re.I):
                continue
            ws = words_of(c["text"])
            body = ws[1:]
            if body and body[0] in ("then", "also", "still", "usually"):
                body = body[1:]
            if body and (body[0] in VERBS2 | r23.MODALS | r23.AUX
                         and not body[0].endswith("ing")):
                continue
            if r23.clause_subject_verb(c["text"].split(), 1,
                                       len(c["text"].split())):
                continue
            if body and body[0] in ("whether", "where", "when", "how"):
                continue
            true_severed = True
        if not true_severed:
            defects.discard("coordinated_np_adj_severed")
    # stranded preposition of a phrasal verb (depend on, draw on,
    # move on, before moving on) is not a severed constituent
    if "chunk_ends_function_word" in defects:
        true_bad = False
        for c in chunks[:-1]:
            ws = words_of(c["text"])
            if not ws:
                continue
            if ws[-1] in ("on", "off", "up", "out") and len(ws) > 1 \
                    and (ws[-2] in r23.VERBS or ws[-2].endswith("ing")):
                continue
            if ws[-1] in ("and", "or", "but", "the", "a", "an", "of",
                          "to", "for", "with", "in", "as", "than",
                          "who", "which", "whose", "whom", "where",
                          "such"):
                true_bad = True
        if not true_bad:
            defects.discard("chunk_ends_function_word")
    # PP defect only when a true main-clause verb / clause starter
    # sits inside the PP chunk (open space, library supplies,
    # what matters are noun/relative false positives)
    if "pp_contains_finite_clause" in defects:
        true_pp = False
        for c in chunks:
            if c["role"] != "prepositional_phrase":
                continue
            ws = words_of(c["text"])
            if re.search(r"\b(provided|if|unless)\b", c["text"], re.I) \
                    and ws[0] not in ("if", "provided", "unless"):
                true_pp = True
            for j, w in enumerate(ws):
                if j >= 2 and w in r23.MODALS | r23.AUX:
                    true_pp = True
            if re.search(r",\s+and\s+\w+(\s+\w+){0,6}\s+"
                         r"(can|could|may|might|must|should|would|"
                         r"will|is|are|was|were)\b", c["text"], re.I):
                true_pp = True
        if not true_pp:
            defects.discard("pp_contains_finite_clause")
    # severed subject at noun-homograph / adjective verb_phrase
    for i, c in enumerate(chunks):
        ws = [clean(w) for w in c["text"].split()]
        if c["role"] == "verb_phrase" and len(ws) == 1 and i > 0 \
                and not has_finite2(chunks[i - 1]["text"]) \
                and chunks[i - 1]["role"] in ("subject_np", "complement",
                                              "part"):
            prev_ws = [clean(w) for w in chunks[i - 1]["text"].split()]
            nxt = chunks[i + 1]["text"] if i + 1 < len(chunks) else ""
            nxt_ws = [clean(w) for w in nxt.split()]
            if (ws[0] in NOUN_HOM2 or ws[0] in r23.ADJ_MOD) and (
                    prev_ws and (prev_ws[-1] in r23.ADJ_MOD
                                 or chunks[i - 1]["text"].rstrip()
                                 .endswith(","))
                    or (nxt_ws and (nxt_ws[0] in r23.MODALS | r23.AUX
                                    or nxt_ws[0] in ("and", "or")
                                    or nxt_ws[0] in r23.ADV
                                    or nxt_ws[0] in ("argue", "claim",
                                                     "believe",
                                                     "encourage",
                                                     "outweigh")))):
                defects.add("subject_severed_homograph")
        if c["role"] == "subject_np" and ws and len(ws) > 1 \
                and ws[-1] in r23.ADJ_MOD \
                and ws[-2] not in r23.DET:
            defects.add("subject_modifier_only")
        if c["role"] == "complement" and i > 0 \
                and chunks[i - 1]["role"] == "verb_phrase" \
                and len(words_of(chunks[i - 1]["text"])) == 1 \
                and re.match(r"(and|or)\b", c["text"], re.I):
            defects.add("subject_severed_homograph")
    return defects


WEIGHTS = {"join_mismatch": 10, "chunk_count": 10, "empty_chunk": 10,
           "subject_severed_homograph": 4, "coordinated_np_adj_severed": 4,
           "comma_list_severed": 4, "participle_list_severed": 3,
           "subject_modifier_only": 4, "subject_coordinator_start": 3,
           "subject_contains_clause": 3,
           "subject_is_subordinate_clause": 3, "part_role": 2,
           "clause_no_finite_verb": 2, "chunk_ends_function_word": 2,
           "verb_phrase_no_verb": 2, "main_clause_is_vp_fragment": 2,
           "that_clause_no_that": 1, "relative_clause_no_marker": 1,
           "pp_contains_finite_clause": 1, "cross_clause_glue": 3,
           "movable_unknown_id": 5, "movable_coordinate_or_when": 3,
           "movable_final_while": 3, "movable_not_at_end": 3}


def score(part, sentence):
    return sum(WEIGHTS.get(d, 2) for d in part_defects(part, sentence))


# ------------------------------------------------------- assembly repairs
def mk_part(chunks, movable_texts=()):
    """chunks: list of [text, role].  Build ids/precedence/movable.
    movable_texts: exact chunk texts allowed to stay movable."""
    ids = [f"c{i + 1}" for i in range(len(chunks))]
    movable, movable_ids = [], set()
    for i, (txt, role) in enumerate(chunks):
        if txt in movable_texts and i in (0, len(chunks) - 1):
            movable_ids.add(ids[i])
            body = txt.rstrip(".,")
            if i == 0:
                initial = txt if txt.rstrip().endswith(",") \
                    else body + ","
                final = ", " + (body if body[:2] == "I "
                                else body[0].lower() + body[1:])
            else:
                final = body
                initial = body[0].upper() + body[1:] + ","
            movable.append({"ids": [ids[i]],
                            "variants": {ids[i]: {"initial": initial,
                                                  "final": final}}})
    fixed = [x for x in ids if x not in movable_ids]
    precedence = [[a, b] for a, b in zip(fixed, fixed[1:])]
    if movable_ids:
        for mid in movable_ids:
            others = [x for x in ids if x != mid]
            if ids.index(mid) == 0 and others:
                pass  # may front or final: no precedence vs fixed head
            elif others:
                pass
    equivalent, by = [], {}
    for i, (txt, role) in enumerate(chunks):
        by.setdefault(txt.lower().rstrip(".,"), []).append(ids[i])
    for g in by.values():
        if len(g) > 1:
            equivalent.append(g)
    return {"chunks": [{"id": ids[i], "role": c[1], "text": c[0]}
                       for i, c in enumerate(chunks)],
            "precedence": precedence, "movable": movable,
            "equivalent": equivalent}


def movable_texts_of(part):
    by = {c["id"]: c for c in part.get("chunks", [])}
    out = []
    for g in part.get("movable", []):
        txt = " ".join(by[i]["text"] for i in g.get("ids", []) if i in by)
        if txt:
            out.append(txt)
    return out


def split_longest_safe(chunks):
    """Split longest chunk at a constituent boundary; return new list
    or None."""
    order = sorted(range(len(chunks)),
                   key=lambda i: -len(chunks[i][0].split()))
    for idx in order:
        txt, role = chunks[idx]
        raw = txt.rstrip(".").split()
        ws = [clean(w) for w in raw]
        period = "." if txt.rstrip().endswith(".") else ""
        best = None
        for j in range(2, len(raw) - 1):
            w, prev = ws[j], raw[j - 1]
            cand = None
            if prev.endswith(";"):
                cand = (0, "main_clause")
            elif w in ("because", "although", "while", "whereas", "if",
                       "unless", "provided", "since") \
                    and has_finite2(" ".join(raw[j:])):
                cand = (1, r23.SUB_ROLE.get(w, "subordinate_clause"))
            elif w in ("before", "after", "until", "when") \
                    and has_finite2(" ".join(raw[j:])):
                cand = (1, "subordinate_clause")
            elif w in ("which", "who", "where") and prev.endswith(","):
                cand = (1, "relative_clause")
            elif w == "that" and r23.clause_subject_verb(
                    raw, j + 1, len(raw)) is not None:
                cand = (2, "that_clause")
            elif w in ("and", "or") and j + 1 < len(ws) \
                    and ws[j + 1] in r23.VERBS \
                    and not ws[j + 1].endswith(("ing", "ed")) \
                    and ws[j + 1] not in r23.NOUN_HOM:
                cand = (3, "verb_phrase")
            elif prev.endswith(",") and w.endswith("ing") \
                    and w in r23.VERBS:
                cand = (3, "adverbial")
            elif w in ("in", "on", "at", "for", "with", "through",
                       "during", "from", "across", "among", "between",
                       "under", "over", "into", "against", "within",
                       "without") and ws[j - 1] not in ("and", "or") \
                    and not has_finite2(" ".join(raw[j:])):
                cand = (4, "prepositional_phrase")
            elif w == "to" and j + 1 < len(ws) and ws[j + 1] in r23.BASE:
                cand = (4, "adverbial")
            elif w in ("rather", "instead") :
                cand = (4, "adverbial")
            elif j >= 2 and (w in r23.MODALS | r23.AUX
                             or (w in VERBS2 and w.endswith(("s", "es"))
                                 and w not in NOUN_HOM2)
                             or (w in r23.BASE and ws[j - 1]
                                 not in r23.DET | r23.PREP | r23.ADJ_MOD
                                 and not raw[j - 1].endswith(","))) \
                    and role in ("subject_np", "complement",
                                 "main_clause", "subordinate_clause",
                                 "concession_clause", "part"):
                # subject | verb boundary inside an over-merged chunk
                cand = (2, "verb_phrase")
            if cand is None:
                continue
            key = (cand[0], abs(len(raw) - 2 * j), j)
            if best is None or key < best[0]:
                best = (key, j, cand[1])
        if best:
            _, j, role2 = best
            left = " ".join(raw[:j])
            right = " ".join(raw[j:]) + period
            left_role = "subject_np" if role2 == "verb_phrase" \
                and role in ("complement", "part") else role
            return chunks[:idx] + [[left, left_role], [right, role2]] \
                + chunks[idx + 1:]
    return None


def repair_chunks(chunks):
    """Iterative true repairs: merge severed conjuncts, transfer
    stranded function words, relabel bare/mislabelled constituents,
    resplit severed subjects.  chunks: list of [text, role]."""
    chunks = [list(c) for c in chunks]
    for _ in range(30):
        changed = False
        # parenthetical ", it is argued," severed inside subject
        for i, (txt, role) in enumerate(chunks):
            m = re.match(r"^(.*),\s+(it)$", txt)
            if role == "subject_np" and m and i + 2 < len(chunks) \
                    and re.match(r"is (argued|claimed|said),?$",
                                 chunks[i + 1][0], re.I):
                rest = chunks[i + 2]
                raw = rest[0].split()
                vend = r23.verb_group_end(raw, 0) \
                    if clean(raw[0]) in r23.MODALS | r23.AUX else 1
                new = [[m.group(1) + ",", "subject_np"],
                       ["it " + chunks[i + 1][0], "adverbial"],
                       [" ".join(raw[:vend]), "verb_phrase"]]
                if vend < len(raw):
                    new.append([" ".join(raw[vend:]), "complement"])
                chunks[i:i + 3] = new
                changed = True
                break
        if changed:
            continue
        # fronted adjunct severed at noun-homograph: By incentivising
        # ... through tax | breaks | and streamlined regulations,
        # governments can harness... -> adjunct / subject / vp / rest
        for i, (txt, role) in enumerate(chunks):
            if i + 1 >= len(chunks):
                continue
            ws = words_of(txt)
            nxt_ws = words_of(chunks[i + 1][0])
            if ws and ws[0] in ("by", "faced", "despite", "without") \
                    and len(nxt_ws) == 1 \
                    and nxt_ws[0] in NOUN_HOM2 \
                    and chunks[i + 1][1] == "verb_phrase":
                tail = " ".join(c[0] for c in chunks[i:])
                m = re.search(r",\s+(?=[A-Z]?[a-z]+(?:\s+\w+){0,3}\s+"
                              r"(?:can|could|may|might|must|should|"
                              r"would|will|is|are|was|were|often|"
                              r"usually|therefore)\b)", tail)
                if not m:
                    continue
                adjunct = tail[:m.start() + 1]
                rest = tail[m.start() + 2:]
                raw = rest.rstrip(".").split()
                period = "." if rest.rstrip().endswith(".") else ""
                rws = [clean(w) for w in raw]
                main = next((j for j, w in enumerate(rws)
                             if w in r23.MODALS | r23.AUX
                             or (j > 0 and w in r23.BASE
                                 and rws[j - 1] in r23.ADV)), None)
                if main is None or main < 1:
                    continue
                if rws[main] in r23.ADV:
                    main += 1
                vend = r23.verb_group_end(raw, main)
                new = [list(c) for c in chunks[:i]]
                new.append([adjunct, "adverbial"])
                new.append([" ".join(raw[:main]), "subject_np"])
                new.append([" ".join(raw[main:vend]), "verb_phrase"])
                if vend < len(raw):
                    new.append([" ".join(raw[vend:]) + period,
                                "complement"])
                chunks = new
                changed = True
                break
        if changed:
            continue
        # PP chunk containing the main verb / a provided-clause /
        # a coordinate clause: split at that boundary; a preceding
        # complement/main_clause chunk is then the subject
        for i, (txt, role) in enumerate(chunks):
            if role != "prepositional_phrase":
                continue
            raw = txt.rstrip(".").split()
            period = "." if txt.rstrip().endswith(".") else ""
            rws = [clean(w) for w in raw]
            split_at = split_role = None
            for j, w in enumerate(rws):
                if j >= 2 and w in ("provided", "unless") :
                    split_at, split_role = j, "condition_clause"
                    break
                if j >= 2 and w in r23.MODALS | r23.AUX:
                    split_at, split_role = j, "verb_phrase"
                    break
                if j >= 2 and raw[j - 1].endswith(",") \
                        and w in ("and", "but") \
                        and r23.clause_subject_verb(raw, j + 1,
                                                    len(raw)):
                    split_at, split_role = j, "main_clause"
                    break
            if split_at is None:
                continue
            left = " ".join(raw[:split_at])
            if split_role == "verb_phrase":
                vend = r23.verb_group_end(raw, split_at)
                new = [[left, "prepositional_phrase"],
                       [" ".join(raw[split_at:vend]), "verb_phrase"]]
                if vend < len(raw):
                    new.append([" ".join(raw[vend:]) + period,
                                "complement"])
                elif period:
                    new[-1][0] += period
                # preceding chunk with no verb phrase yet is subject
                if i > 0 and chunks[i - 1][1] in ("complement",
                                                  "main_clause") \
                        and not any(r == "verb_phrase"
                                    for _, r in chunks[:i]):
                    prev_txt = chunks[i - 1][0]
                    praw = prev_txt.split()
                    pws = [clean(w) for w in praw]
                    pmain = next((j for j, w in enumerate(pws)
                                  if j > 0 and w in r23.VERBS
                                  and w.endswith(("s", "es"))
                                  and w not in r23.NOUN_HOM), None)
                    if pmain and pmain >= 2:
                        chunks[i - 1:i] = [
                            [" ".join(praw[:pmain]), "subject_np"],
                            [" ".join(praw[pmain:]), "verb_phrase"]]
                        i += 1
                    else:
                        chunks[i - 1][1] = "subject_np"
            else:
                new = [[left, "prepositional_phrase"],
                       [" ".join(raw[split_at:]) + period, split_role]]
            chunks[i:i + 1] = new
            changed = True
            break
        if changed:
            continue
        # clause chunk with no finite verb + following verb phrase:
        # which a digital platform alone | does not guarantee
        for i in range(len(chunks) - 1):
            txt, role = chunks[i]
            if role in r23.CLAUSE_ROLES and not has_finite2(txt) \
                    and chunks[i + 1][1] == "verb_phrase":
                chunks[i:i + 2] = [[txt + " " + chunks[i + 1][0], role]]
                changed = True
                break
        if changed:
            continue
        # chunk ending in of/to/for + where/that clause: merge, the
        # preposition belongs with the clause (regardless of where)
        for i in range(len(chunks) - 1):
            txt, role = chunks[i]
            ws = words_of(txt)
            if ws and ws[-1] in ("of", "to", "for") \
                    and re.match(r"(where|that|what|how)\b",
                                 chunks[i + 1][0], re.I):
                chunks[i:i + 2] = [[txt + " " + chunks[i + 1][0], role]]
                changed = True
                break
        if changed:
            continue
        # severed subject at noun-homograph verb_phrase: resplit whole
        # sentence around the true main verb
        for i, (txt, role) in enumerate(chunks):
            ws = words_of(txt)
            if role != "verb_phrase" or len(ws) != 1 or i == 0 \
                    or chunks[i - 1][1] not in ("subject_np",
                                                "complement", "part") \
                    or ws[0] not in NOUN_HOM2 | r23.ADJ_MOD \
                    | {"guided"}:
                continue
            prefix = chunks[:i - 1]
            if any(r not in ("linker", "concession_clause",
                             "subordinate_clause", "condition_clause",
                             "adverbial", "prepositional_phrase",
                             "complement", "part")
                   for _, r in prefix):
                continue
            tail_text = " ".join(c[0] for c in chunks[i - 1:])
            raw = tail_text.rstrip(".").split()
            period = "." if tail_text.rstrip().endswith(".") else ""
            rws = [clean(w) for w in raw]
            subj_words = len(words_of(chunks[i - 1][0])) + 1
            main = None
            for j in range(subj_words, len(raw)):
                w = rws[j]
                if w in r23.MODALS | r23.AUX:
                    main = j
                    break
                if w in r23.VERBS and w.endswith(("s", "es")) \
                        and w not in r23.NOUN_HOM \
                        and rws[j - 1] not in r23.ADJ_MOD | r23.DET \
                        and not raw[j - 1].endswith(","):
                    main = j
                    break
                # coordinated/plural subject + base verb (standards
                # reduce, prices force, gains outweigh, texts
                # therefore serve, generation use)
                if w in r23.BASE | EXTRA_VERBS \
                        and (w not in r23.NOUN_HOM
                             or w in ("change", "reduce", "argue")) \
                        and rws[j - 1] not in r23.DET | r23.PREP \
                        | r23.ADJ_MOD \
                        and not raw[j - 1].endswith(",") \
                        and j + 1 < len(raw) \
                        and (rws[j + 1] in r23.DET | r23.PRON | r23.PREP
                             | r23.ADV | r23.ADJ_MOD
                             or rws[j + 1] == "that"
                             or rws[j + 1].endswith(
                                 ("able", "ible", "ive", "al", "ic"))):
                    main = j
                    break
                if w in r23.ADV and j + 1 < len(raw) \
                        and rws[j + 1] in r23.BASE:
                    main = j
                    break
                if w in ("and", "or"):
                    continue
            if main is None or main < 2:
                continue
            vend = r23.verb_group_end(
                raw, main + 1 if rws[main] in r23.ADV else main)
            new = [list(c) for c in prefix]
            new.append([" ".join(raw[:main]), "subject_np"])
            new.append([" ".join(raw[main:vend]), "verb_phrase"])
            if vend < len(raw):
                rest = " ".join(raw[vend:]) + period
                rrole = "prepositional_phrase" \
                    if rws[vend] in r23.PREP and not (
                        rws[vend] == "to" and vend + 1 < len(rws)
                        and rws[vend + 1] in r23.BASE) else "complement"
                new.append([rest, rrole])
            elif period:
                new[-1][0] += period
            chunks = new
            changed = True
            break
        if changed:
            continue
        # fronted clause + main subject glued in one part/subject
        # chunk: When television displaces ..., children | have | ...
        for i, (txt, role) in enumerate(chunks):
            if role not in ("part", "subject_np", "complement"):
                continue
            m = re.match(r"^((?:When|Although|If|While|Because|Since|"
                         r"Where|In units where)\b.*,)\s+"
                         r"([A-Za-z][\w' -]*)$", txt)
            if m and i + 1 < len(chunks) \
                    and chunks[i + 1][1] == "verb_phrase":
                starter = clean(m.group(1).split()[0])
                crole = "concession_clause" if starter in (
                    "although", "while") else "condition_clause" \
                    if starter in ("if",) else "subordinate_clause"
                if txt.startswith("In units"):
                    crole = "prepositional_phrase"
                chunks[i:i + 1] = [[m.group(1), crole],
                                   [m.group(2), "subject_np"]]
                changed = True
                break
        if changed:
            continue
        # Both what children watch and how long they watch it matter
        for i in range(len(chunks) - 2):
            if chunks[i][0].startswith("Both what ") \
                    and chunks[i + 2][0].startswith("and how "):
                m = re.match(r"^(and how .*?)\s+(matter[s]?,?)\s*(.*)$",
                             chunks[i + 2][0])
                if m:
                    subj = " ".join([chunks[i][0], chunks[i + 1][0],
                                     m.group(1)])
                    new = [[subj, "subject_np"],
                           [m.group(2), "verb_phrase"]]
                    if m.group(3):
                        new.append([m.group(3), "main_clause"])
                    chunks[i:i + 3] = new
                    changed = True
                    break
        if changed:
            continue
        # coordinated NP/clause severed inside a complement or
        # subordinate/concession clause (needs and projects, cultural
        # and ethical insight, scientists and engineers, because
        # firms repeat and developers reuse): merge into that clause
        for i in range(1, len(chunks)):
            txt, role = chunks[i]
            prev_txt, prev_role = chunks[i - 1]
            if not re.match(r"(and|or)\b", txt, re.I):
                continue
            if prev_role not in ("complement", "concession_clause",
                                 "subordinate_clause", "adverbial"):
                continue
            ws = words_of(txt)
            body = ws[1:]
            if body and body[0] in r23.PRON:
                continue
            if body and (body[0] in VERBS2 | r23.MODALS | r23.AUX
                         and not body[0].endswith("ing")):
                continue  # VP conjunct, not severed NP
            chunks[i - 1] = [prev_txt + " " + txt, prev_role]
            del chunks[i]
            changed = True
            break
        if changed:
            continue
        # subject chunk is a lone determiner (The | family can make)
        for i in range(len(chunks) - 1):
            txt, role = chunks[i]
            ws = words_of(txt)
            if role == "subject_np" and len(ws) == 1 \
                    and ws[0] in r23.DET \
                    and chunks[i + 1][1] == "verb_phrase":
                raw = chunks[i + 1][0].split()
                if len(raw) >= 2:
                    chunks[i] = [txt + " " + raw[0], "subject_np"]
                    chunks[i + 1] = [" ".join(raw[1:]), "verb_phrase"]
                    changed = True
                    break
        if changed:
            continue
        # Whether/How subject clause severed before remains/are:
        # resplit at the main verb
        if chunks and re.match(r"(whether|how|both what)\b",
                               chunks[0][0], re.I):
            tail = " ".join(c[0] for c in chunks)
            raw = tail.rstrip(".").split()
            period = "." if tail.rstrip().endswith(".") else ""
            rws = [clean(w) for w in raw]
            main = None
            for j, w in enumerate(rws):
                if j >= 5 and w in ("remains", "are", "is", "matter",
                                    "matters") \
                        and raw[j - 1].endswith(","):
                    main = j
            if main is not None and main + 1 < len(raw):
                vend = r23.verb_group_end(raw, main)
                new = [[" ".join(raw[:main]), "subject_np"],
                       [" ".join(raw[main:vend]), "verb_phrase"]]
                if vend < len(raw):
                    new.append([" ".join(raw[vend:]) + period,
                                "complement"])
                # split a trailing but/while clause if present
                chunks = new
                changed = True
        if changed:
            continue
        # subject chunk contains its finite verb + adjective, next
        # chunk is the object noun (movements each express distinct
        # | values; generation use domestic resources that do | not
        # require): split subject | verb | rest
        for i in range(len(chunks) - 1):
            txt, role = chunks[i]
            if role != "subject_np":
                continue
            raw = txt.split()
            rws = [clean(w) for w in raw]
            verb_at = None
            for j, w in enumerate(rws):
                if j >= 3 and ((w in VERBS2 and w.endswith(("s", "es"))
                                and w not in NOUN_HOM2
                                and (w[:-1] in r23.BASE | EXTRA_VERBS
                                     or w[:-2] in r23.BASE
                                     | EXTRA_VERBS))
                               or (w in r23.BASE | EXTRA_VERBS
                                   and w not in NOUN_HOM2
                                   and rws[j - 1] not in r23.DET
                                   | r23.PREP | r23.ADJ_MOD
                                   and not raw[j - 1].endswith(","))):
                    verb_at = j
                    break
            if verb_at is None or verb_at < len(raw) - 3:
                continue
            nxt_txt, nxt_role = chunks[i + 1]
            if nxt_role not in ("verb_phrase", "complement"):
                continue
            rest = " ".join(raw[verb_at + 1:])
            if rest:
                rest = rest + " " + nxt_txt
            else:
                rest = nxt_txt
            chunks[i:i + 2] = [[" ".join(raw[:verb_at]), "subject_np"],
                               [raw[verb_at], "verb_phrase"],
                               [rest, "complement"]]
            changed = True
            break
        if changed:
            continue
        # merge severed conjuncts / participle lists into previous
        for i in range(1, len(chunks)):
            txt, role = chunks[i]
            prev_txt, prev_role = chunks[i - 1]
            if not re.match(r"(and|or|but)\b", txt, re.I):
                continue
            ws = words_of(txt)
            body = ws[1:]
            if body and body[0] in ("then", "also", "still"):
                body = body[1:]
            is_vp_conjunct = bool(body) and (
                body[0] in r23.MODALS | r23.AUX
                or (body[0] in r23.VERBS
                    and not body[0].endswith("ing")
                    and body[0] not in r23.NOUN_HOM))
            prev_has_sub = bool(re.search(
                r"\b(although|because|while|whereas|if|when|unless)\b",
                prev_txt, re.I))
            participle = bool(body) and body[0].endswith("ed") \
                and body[0] in r23.VERBS
            if participle and prev_role in ("verb_phrase", "complement"):
                chunks[i - 1] = [prev_txt + " " + txt, prev_role]
                del chunks[i]
                changed = True
                break
            if not is_vp_conjunct and not has_finite2(txt):
                # coordinated NP/AdjP severed from its head
                if prev_role == "verb_phrase" and i >= 2:
                    chunks[i - 2] = [chunks[i - 2][0] + " " + prev_txt
                                     + " " + txt, chunks[i - 2][1]]
                    del chunks[i - 1:i + 1]
                else:
                    chunks[i - 1] = [prev_txt + " " + txt, prev_role]
                    del chunks[i]
                changed = True
                break
            if prev_has_sub and has_finite2(txt) \
                    and prev_role in ("complement", "adverbial",
                                      "prepositional_phrase"):
                # coordinated subject severed inside although/because
                chunks[i - 1] = [prev_txt + " " + txt,
                                 "concession_clause"
                                 if "although" in prev_txt.lower()
                                 else "subordinate_clause"]
                del chunks[i]
                changed = True
                break
        if changed:
            continue
        # stranded function word at chunk end: transfer to next
        for i in range(len(chunks) - 1):
            txt, role = chunks[i]
            toks = txt.split()
            if len(toks) < 2:
                continue
            last = clean(toks[-1])
            if last in ("who", "which", "whose", "whom", "where",
                        "such", "a", "an", "the", "and", "or"):
                head = " ".join(toks[:-1])
                tail = toks[-1]
                nrole = "relative_clause" if last in ("who", "which") \
                    else chunks[i + 1][1]
                chunks[i] = [head, role]
                chunks[i + 1] = [tail + " " + chunks[i + 1][0], nrole]
                changed = True
                break
        if changed:
            continue
        # relabel bare / mislabelled constituents (text truly fits)
        for i, (txt, role) in enumerate(chunks):
            ws = words_of(txt)
            if not ws:
                continue
            new_role = None
            if role == "part":
                if i + 1 < len(chunks) and (
                        chunks[i + 1][1] == "verb_phrase"
                        or (chunks[i + 1][1] == "part"
                            and words_of(chunks[i + 1][0])
                            and words_of(chunks[i + 1][0])[0] in VERBS2)):
                    new_role = "subject_np"
                elif ws[0] in ("and", "or", "but"):
                    new_role = "complement"
                elif ws[0] in r23.MODALS | r23.AUX \
                        or (ws[0] in r23.VERBS
                            and not ws[0].endswith("ing")):
                    new_role = "verb_phrase"
                elif ws[0] in r23.PREP:
                    new_role = "prepositional_phrase"
                elif ws[0].endswith("ing"):
                    new_role = "adverbial"
                else:
                    new_role = "complement"
            elif role in r23.CLAUSE_ROLES and not has_finite2(txt) \
                    and ws[0] not in ("if", "when", "where", "although",
                                      "because", "while", "whereas",
                                      "unless", "since", "which", "who",
                                      "that", "before", "after", "until",
                                      "provided", "once"):
                if ws[0] in r23.PREP:
                    new_role = "prepositional_phrase"
                elif ws[0].endswith("ing") or ws[0] == "to":
                    new_role = "adverbial"
                else:
                    new_role = "complement"
            elif role == "prepositional_phrase" and has_finite2(txt):
                if ws[0] in ("before", "after", "until", "when",
                             "while", "since"):
                    new_role = "subordinate_clause"
                elif ws[0] in ("provided", "if", "unless"):
                    new_role = "condition_clause"
                elif ws[0].endswith("ing") or (
                        len(ws) > 1 and ws[1].endswith("ing")):
                    new_role = "adverbial"
                elif re.search(r",\s+(and|but)\s+\w+\s+"
                               r"(can|could|may|might|must|should|"
                               r"would|will|is|are|was|were)\b", txt):
                    new_role = "complement"
            elif role == "verb_phrase" and not any(
                    w in r23.VERBS for w in ws):
                new_role = "complement"
            elif role == "main_clause" and re.match(
                    r"(and|or|but)\s+\w+(s|ed)\b", txt, re.I) \
                    and r23.clause_subject_verb(
                        txt.split(), 1, len(txt.split())) is None:
                new_role = "verb_phrase"
            elif role == "that_clause" and not re.match(
                    r"that[ ,]", txt, re.I):
                new_role = "complement"
            if new_role and new_role != role:
                chunks[i] = [txt, new_role]
                changed = True
                break
        if changed:
            continue
        break
    while len(chunks) < 3:
        nxt = split_longest_safe(chunks)
        if not nxt:
            break
        chunks = nxt
    while len(chunks) > 6:
        # merge shortest adjacent pair (never subject+verb if avoidable)
        best = None
        for i in range(len(chunks) - 1):
            s = len(chunks[i][0].split()) + len(chunks[i + 1][0].split())
            if chunks[i][1] == "subject_np" \
                    and chunks[i + 1][1] == "verb_phrase":
                s += 30
            if best is None or s < best[0]:
                best = (s, i)
        i = best[1]
        role = chunks[i][1] if chunks[i][1] != "linker" \
            else chunks[i + 1][1]
        chunks[i:i + 2] = [[chunks[i][0] + " " + chunks[i + 1][0], role]]
    return chunks


# Hand exact re-chunks: (year, id, stance, slot) -> per-sentence chunks
HAND_ASSEMBLY = {
    (2025, "de80", "view_a_stronger", "b1s4"): [[
        ("Well-designed and consistently enforced regulation",
         "subject_np"),
        ("can protect", "verb_phrase"),
        ("future supply,", "complement"),
        ("although investment in leak reduction and support for basic "
         "needs is still required.", "concession_clause")]],
    (2025, "de94", "completely_agree", "b1s2"): [[
        ("Fees, travel costs and a shortage of nearby facilities",
         "subject_np"),
        ("can prevent", "verb_phrase"),
        ("interested children", "complement"),
        ("from taking part.", "adverbial")]],
    (2025, "de95", "largely_agree", "b1s5"): [[
        ("An older adult who follows a balanced diet and remains "
         "physically active", "subject_np"),
        ("is more likely", "verb_phrase"),
        ("to avoid some preventable health problems", "adverbial"),
        ("than someone with consistently unhealthy habits.",
         "adverbial")]],
    (2026, "de8", "view_a_stronger", "b1s1"): [[
        ("Those who prioritise job security", "subject_np"),
        ("argue", "verb_phrase"),
        ("that having a permanent job is important", "that_clause"),
        ("because a stable income protects people from serious "
         "financial uncertainty.", "subordinate_clause")]],
    (2026, "de63", "largely_disagree", "b2s2"): [[
        ("Safer junctions, traffic-calming measures, driver training "
         "and reliable public transport", "subject_np"),
        ("can prevent", "verb_phrase"),
        ("risky situations", "complement"),
        ("before an offence occurs.", "subordinate_clause")]],
    (2026, "de29", "view_a_stronger",
     "b2partialfix_de29_view_a_stronger_body2_primary_ill1"): [[
        ("For example,", "linker"),
        ("researchers", "subject_np"),
        ("could send", "verb_phrase"),
        ("a short sequence of pulses with a distinctive rhythm",
         "complement"),
        ("and record its exact pattern, so that a reply echoing that "
         "rhythm years later could be checked against the record and "
         "confirmed as a genuine exchange.", "verb_phrase")]],
    (2026, "de82", "largely_agree", "b2s2"): [[
        ("Higher density", "subject_np"),
        ("also makes", "verb_phrase"),
        ("frequent bus and rail services viable", "complement"),
        ("and lets more trips be walked or cycled,", "verb_phrase"),
        ("whereas road building, isolated route improvements or "
         "suburban services leave the underlying distances unchanged.",
         "concession_clause")]],
    (2026, "de58", "integrated", "intro2"): [
        [("Digital texts", "subject_np"),
         ("should be", "verb_phrase"),
         ("the main format", "complement"),
         ("where portability, search and rapid access matter.",
          "relative_clause")],
        [("Printed books", "subject_np"),
         ("should remain", "verb_phrase"),
         ("available for sustained reading, preservation and readers "
          "who benefit from a physical format.", "complement")]],
    (2026, "de34", "positive", "conclusion"): [
        [("I", "subject_np"),
         ("consider", "verb_phrase"),
         ("the transition mainly positive", "complement"),
         ("because alternative energy such as solar and wind can "
          "displace fossil generation and diversify the sources a "
          "country relies on.", "subordinate_clause")],
        [("Those gains", "subject_np"),
         ("are more likely", "verb_phrase"),
         ("to be realised", "adverbial"),
         ("when transmission and balancing capacity keep pace with "
          "new generation.", "subordinate_clause")]],
}


def embedded_movable(part):
    """Movable because/even-if/although groups embedded inside an
    attributed clause (with or without that: "Some parents
    believe money management is a family responsibility because
    ..."), a claim-that complement, an unclosed whether clause, a
    while/whereas counterpoint, or a when/while/if clause holding
    an unclosed relative: fronting would rescope them onto the
    main clause.  Mirrors isEmbeddedScopeMovable in
    language-lab.js so the data itself carries no embedded
    movable group; comma-closed main-clause adjuncts stay movable."""
    chunks = part.get("chunks", [])
    by = {c["id"]: c for c in chunks}
    strip = []
    for g in part.get("movable", []):
        ids = g.get("ids", [])
        if not ids or ids[0] not in by:
            continue
        txt = " ".join(by[i]["text"] for i in ids if i in by)
        if not re.match(r"(because|even if|although)\b", txt, re.I):
            continue
        idx = [c["id"] for c in chunks].index(ids[0])
        before = chunks[:idx]
        if not before or before[-1]["text"].rstrip().endswith(
                (",", ";", ":")):
            continue
        btxt = " ".join(c["text"] for c in before)
        last = before[-1]
        attributed = bool(re.search(
            r"\b(argue|believe|claim|think|see|say)\b[^.;]*\bthat\b",
            btxt, re.I)) and not re.match(r"I\b", btxt)
        # That-less reporting complement: third-party subject +
        # reporting verb + complement of >=3 words, with no author
        # clause intervening (", I believe ... because ...").
        reporting = list(re.finditer(
            r"\b(supporters|critics|opponents|proponents|advocates|"
            r"detractors|those who\b[^.;]{0,60}?|some people|"
            r"many people|some parents|others|some|people|they|"
            r"he|she)\s+(?:\w+ly\s+)?(argue|argues|believe|"
            r"believes|think|thinks|claim|claims|maintain|contend|"
            r"assert|say|says|see|sees|regard|regards|stress|"
            r"stresses)\b", btxt, re.I))
        if reporting:
            complement = btxt[reporting[-1].end():]
            if len(complement.split()) >= 3 and not re.search(
                    r"[,;]\s*I\s+(?:firmly\s+|largely\s+|"
                    r"completely\s+|partly\s+|also\s+)?(believe|"
                    r"agree|disagree|consider|regard|favour|favor)\b",
                    complement, re.I):
                attributed = True
        claim_that = re.search(
            r"\b(claim|fact|view|idea|argument|belief)\s+that\b"
            r"[^.;]*$", btxt, re.I)
        author_claim = re.match(
            r"\s*(overall,\s*|in conclusion,\s*)?I\b[^.;]{0,60}?"
            r"\b(reject|accept|support|oppose|disagree|agree)\b"
            r"[^.;]*\b(claim|view|idea|argument)\s+that\b",
            btxt, re.I)
        if claim_that and not author_claim \
                and not re.search(r",\s*I\b", claim_that.group(0)):
            attributed = True
        whether_unclosed = bool(re.match(r"\s*whether\b", btxt, re.I)) \
            and idx < len(chunks) - 1
        counterpoint = last["role"] == "concession_clause" and bool(
            re.search(r"\b(others|believe|see|think|argue)\b",
                      last["text"], re.I))
        when_relative = txt.lower().startswith("even if") \
            and last["role"] == "subordinate_clause" \
            and re.search(r"\bwhen\b[^.;]*\bthat\b", last["text"], re.I)
        subordinate = re.search(
            r"\b(when|while|if|unless)\b([^.;]*)$", btxt, re.I)
        if subordinate and "," not in subordinate.group(2) \
                and re.search(r"\b(that|who|which|whose)\b",
                              subordinate.group(2), re.I):
            when_relative = True
        if attributed or counterpoint or when_relative \
                or whether_unclosed:
            strip.append(g)
    return strip


def strip_embedded_movable(part):
    strip = embedded_movable(part)
    if not strip:
        return 0
    part["movable"] = [g for g in part.get("movable", [])
                       if g not in strip]
    if not part.get("movable") and not part.get("equivalent"):
        ids = [c["id"] for c in part.get("chunks", [])]
        prec = [list(x) for x in part.get("precedence", [])]
        for a, b in zip(ids, ids[1:]):
            if [a, b] not in prec:
                prec.append([a, b])
        part["precedence"] = prec
    return len(strip)


# ------------------------------------------------------------- D formula
ADJ_EXCL = {"one", "two", "many", "much", "more", "most", "less",
            "fewer", "several", "various", "numerous", "other", "same",
            "first", "second", "third", "own", "such", "certain",
            "whole", "full"}

# Frame alignment failures (makeFrame transforms introduce a slot /
# literal that cannot align): data formula pre-split / whole-clause.
FORMULA_EDITS = {
    (2025, "de83", "completely_disagree", "b1s3"):
        "When several similar products are available, this [nội dung] "
        "may make [nội dung] easier to notice and consider.",
    (2026, "de3", "default", "intro2"):
        "[nội dung] diets are often linked to time [nội dung], so "
        "solutions should make [nội dung] easier to choose "
        "during ordinary working days.",
    (2026, "de37", "view_b_stronger", "intro2"):
        "Although governments can make [nội dung] easier to "
        "obtain, I believe each individual's [nội dung] is that "
        "individual's own [nội dung], because the daily [nội dung] "
        "choices that shape a [nội dung] can only be made by the "
        "individuals themselves.",
    (2026, "de37", "view_a_stronger", "intro2"):
        "Although individuals make the final decisions about what they "
        "eat, I give the state [nội dung] for ensuring a [nội dung] "
        "because it has the [nội dung] to make [nội dung] easier "
        "to obtain and identify.",
    (2026, "de68", "default", "b2s1"):
        "Recycling improves when governments make [nội dung] simple "
        "and reward [nội dung] for returning "
        "materials.",
    (2026, "de7", "largely_disagree", "conclusion"):
        "I largely disagree that [nội dung] is the strongest "
        "influence on shopping habits. It helps explain "
        "[câu hỏi gián tiếp] and where they start shopping, while "
        "[nội dung] obligations and purchasing [nội dung] often "
        "determine what they buy and how they buy it.",
    (2026, "de11", "largely_disagree", "b1_six_p_detail"):
        "If the [nội dung] gives useful [nội dung], the [nội dung] "
        "can decide [câu hỏi gián tiếp] without waiting for a whole "
        "[nội dung] to revisit it.",
    (2026, "de88", "largely_disagree", "conclusion"):
        "I largely disagree that following the news is a waste of "
        "[nội dung]. Repeated or sensational updates can add "
        "[nội dung], but reliable [nội dung] can change "
        "[câu hỏi gián tiếp] in daily [nội dung] and help them "
        "[nội dung] decisions made on their [nội dung].",
    (2026, "de114", "default", "b2_six_p_detail"):
        "Applicants can then check [câu hỏi gián tiếp rút gọn] and "
        "compare the eventual [nội dung] with the stated rules.",
    (2026, "de130", "default", "b2_six_p_result"):
        "The [nội dung] invites discussion about [câu hỏi gián tiếp] "
        "in those circumstances.",
    # clause slot: when-clause spans whole clause, not 'transmission'
    (2026, "de34", "positive", "conclusion"):
        "I consider the [nội dung] mainly positive because alternative "
        "[nội dung] such as [nội dung] and [nội dung] can displace "
        "[nội dung] and [nội dung] the sources a [nội dung] relies on. "
        "Those gains are more likely to be realised when "
        "[mệnh đề thời gian].",
}


def relabel_adj_slots(formula, en):
    """[nội dung] whose aligned span is a single attributive adjective
    before a noun anchor -> [tính từ bổ nghĩa]."""
    ok, spans = r23.formula_align(formula, en)
    if not ok:
        return formula, 0
    parts = re.split(r"(\[[^\]]+\])", formula)
    si, changed = 0, 0
    for i, part in enumerate(parts):
        if not part.startswith("["):
            continue
        label, span, prev = spans[si]
        si += 1
        if label != "[nội dung]":
            continue
        ws = words_of(span or "")
        nxt = parts[i + 1].strip() if i + 1 < len(parts) else ""
        nw = clean(nxt.split()[0]) if nxt.split() else ""
        if len(ws) == 1 and ws[0] in r23.ADJ_MOD \
                and ws[0] not in ADJ_EXCL and nw \
                and nw not in r23.VERBS | r23.PREP | r23.DET \
                | r23.PRON | r23.ADV \
                and nw not in ("and", "or", "but", "than", "to") \
                and not nw.endswith("ly"):
            parts[i] = "[tính từ bổ nghĩa]"
            changed += 1
    return "".join(parts), changed


def collect_stats(d):
    asm_c, form_c = Counter(), Counter()
    records = parts_n = defective = join_bad = array_records = 0
    adj_slots = 0
    for p in d["prompts"]:
        for st in p["stances"].values():
            for t in st["tab3_sentence_structure"]:
                en = t["example_en"]
                sents = r23.split_sentences(en)
                a = t["assembly"]
                parts = a if isinstance(a, list) else [a] if a else []
                if isinstance(a, list):
                    array_records += 1
                if parts:
                    records += 1
                    parts_n += len(parts)
                    joined = " ".join(c["text"] for part in parts
                                       for c in part["chunks"])
                    if joined != en:
                        join_bad += 1
                    bad = False
                    for part, sent in zip(parts, sents):
                        defs = part_defects(part, sent)
                        for x in defs:
                            asm_c[x] += 1
                        if defs:
                            bad = True
                    if bad:
                        defective += 1
                ok, spans = r23.formula_align(t["formula"], en)
                if not ok:
                    form_c["anchor_misalign"] += 1
                adj_slots += t["formula"].count("[tính từ bổ nghĩa]")
    return {"assembly_defects": dict(asm_c),
            "assembly_defective_records": defective,
            "assembly_records": records, "assembly_parts": parts_n,
            "array_records": array_records,
            "join_mismatch": join_bad,
            "formula_defects": dict(form_c),
            "adj_modifier_slots": adj_slots}


def regen_part(sent, movable_texts=()):
    """Integrator: build a fresh assembly part for a sentence whose
    EN changed under the old part (join mismatch / sentence-count
    change after sync).  Lowest extended-defect candidate wins;
    join must equal the sentence exactly, 3-6 chunks."""
    cand_part, raw_chunks = r23.make_assembly_sentence(sent)
    seeds = []
    if cand_part:
        seeds.append([[c["text"], c["role"]]
                      for c in cand_part["chunks"]])
    if raw_chunks:
        seeds.append([[c[0], c[1]] for c in raw_chunks])
    best, best_score = None, None
    for seed in seeds:
        chunks = repair_chunks(seed)
        for _ in range(6):
            if len(chunks) < 3:
                split = split_longest_safe(chunks)
                if not split:
                    break
                chunks = repair_chunks(split)
            elif len(chunks) > 6:
                i = min(range(len(chunks) - 1),
                        key=lambda j: len(chunks[j][0].split())
                        + len(chunks[j + 1][0].split()))
                merged = chunks[:i] + [[chunks[i][0] + " "
                                         + chunks[i + 1][0],
                                         chunks[i][1]]] \
                    + chunks[i + 2:]
                chunks = repair_chunks(merged)
            else:
                break
        if not (3 <= len(chunks) <= 6):
            continue
        if " ".join(c[0] for c in chunks) != sent:
            continue
        trial = mk_part(chunks, movable_texts)
        s = score(trial, sent)
        if best is None or s < best_score:
            best, best_score = trial, s
    if best is not None:
        return best
    # Exhaustive fallback: the chunker returned <3 or >6 chunks
    # and the safe splitter found no boundary (e.g. a main_clause
    # whose verb is outside the lexicon).  Try every split/merge,
    # keep the lowest-defect part with an exact join.
    for seed in seeds:
        chunks = repair_chunks(seed)
        variants = []
        if len(chunks) < 3:
            for i, (txt, role) in enumerate(chunks):
                words = txt.split()
                for j in range(1, len(words)):
                    left, right = " ".join(words[:j]), \
                        " ".join(words[j:])
                    for roles in ((role, "complement"),
                                  ("subject_np", "verb_phrase"),
                                  (role, "adverbial"),
                                  ("linker", "main_clause")):
                        variants.append(
                            chunks[:i]
                            + [[left, roles[0]], [right, roles[1]]]
                            + chunks[i + 1:])
        elif len(chunks) > 6:
            for i in range(len(chunks) - 1):
                variants.append(
                    chunks[:i]
                    + [[chunks[i][0] + " " + chunks[i + 1][0],
                        chunks[i][1]]]
                    + chunks[i + 2:])
        for variant in variants:
            variant = repair_chunks(variant)
            if not (3 <= len(variant) <= 6):
                continue
            if " ".join(c[0] for c in variant) != sent:
                continue
            trial = mk_part(variant, movable_texts)
            s = score(trial, sent)
            if best is None or s < best_score:
                best, best_score = trial, s
    return best


def main():
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    before = collect_stats(d)
    prompts = {(p["year"], p["id"]): p for p in d["prompts"]}
    report = {"before": before}

    # A Tab1
    for (y, pid, idx), (en, vi, note) in TAB1_EDITS.items():
        rec = prompts[(y, pid)]["tab1_paraphrase"]["paraphrases"][idx]
        rec["en"], rec["vi"], rec["note"] = en, vi, note
    report["tab1_edits"] = len(TAB1_EDITS)

    # B titles / relation fields (slot.title, tab3.function, idea prefix)
    title_changed = 0
    for y, pid, stance, slot, en, title in TITLE_EDITS:
        p = prompts[(y, pid)]
        for sn, st in p["stances"].items():
            if stance and sn != stance:
                continue
            for s in st["slots"]:
                if slot and s["slot"] != slot:
                    continue
                if en and s["en"].strip() != en:
                    continue
                if s["title"] != title:
                    old = s["title"]
                    s["title"] = title
                    if s.get("idea", "").startswith(old + ":"):
                        s["idea"] = title + s["idea"][len(old):]
                    title_changed += 1
            for t in st["tab3_sentence_structure"]:
                if slot and t["slot"] != slot:
                    continue
                if en and t["example_en"].strip() != en:
                    continue
                t["function"] = title
    report["title_records_changed"] = title_changed

    # E Tab2
    tab2_changed = 0
    for p in d["prompts"]:
        for v in p["tab2_vocabulary"]:
            key = (p["year"], p["id"], v["term"])
            if key in TAB2_EDITS:
                for f, val in TAB2_EDITS[key].items():
                    if v.get(f) != val:
                        v[f] = val
                        tab2_changed += 1
                assert r23.word_boundary_contains(
                    v["term"], v["example_en"]), key
    report["tab2_fields_changed"] = tab2_changed

    # C assembly: hand exacts, then candidate repair per sentence part
    hand_applied = rechunked = kept_residual = 0
    array_rechunked = en_changed_regenerated = 0
    for p in d["prompts"]:
        for sn, st in p["stances"].items():
            for t in st["tab3_sentence_structure"]:
                en = t["example_en"]
                sents = r23.split_sentences(en)
                a = t["assembly"]
                parts = a if isinstance(a, list) else [a] if a else []
                key = (p["year"], p["id"], sn, t["slot"])
                if key in HAND_ASSEMBLY:
                    hand = HAND_ASSEMBLY[key]
                    assert len(hand) == len(sents), key
                    new_parts = []
                    for sent, chunks in zip(sents, hand):
                        assert " ".join(c[0] for c in chunks) == sent, \
                            (key, chunks, sent)
                        mov = [x for x in movable_texts_of(
                            parts[len(new_parts)])
                            if not embedded_movable(
                                parts[len(new_parts)])] \
                            if len(new_parts) < len(parts) else []
                        new_parts.append(mk_part(
                            [list(c) for c in chunks], mov))
                    if new_parts != parts:
                        hand_applied += 1
                    t["assembly"] = new_parts if len(new_parts) > 1 \
                        else new_parts[0]
                    parts = new_parts
                    continue
                if not parts or len(parts) != len(sents):
                    # EN changed under the assembly (sync): sentence
                    # count changed or assembly missing.  Regenerate
                    # one part per sentence; movable texts survive
                    # only where the exact chunk text still sits at
                    # an end (mk_part enforces that).
                    mov = [x for part in parts
                           if not embedded_movable(part)
                           for x in movable_texts_of(part)]
                    new_parts = [regen_part(sent, mov)
                                 for sent in sents]
                    assert all(new_parts), key
                    if new_parts != parts:
                        en_changed_regenerated += 1
                        rechunked += 1
                        if len(new_parts) > 1:
                            array_rechunked += 1
                    t["assembly"] = new_parts if len(new_parts) > 1 \
                        else new_parts[0]
                    continue
                new_parts, any_change = [], False
                for part, sent in zip(parts, sents):
                    # iterate to fixpoint so a second run is a no-op
                    for _ in range(4):
                        cur_score = score(part, sent)
                        if cur_score == 0:
                            break
                        candidates = []
                        cur_chunks = [[c["text"], c["role"]]
                                      for c in part["chunks"]]
                        candidates.append(repair_chunks(cur_chunks))
                        cand_part, _ = r23.make_assembly_sentence(sent)
                        if cand_part:
                            candidates.append(repair_chunks(
                                [[c["text"], c["role"]]
                                 for c in cand_part["chunks"]]))
                        # A part whose join no longer matches the
                        # synced EN must be replaced even if the
                        # candidate's defect score is not lower.
                        join_bad = " ".join(
                            c["text"] for c in part["chunks"]) != sent
                        best = None
                        best_score = float("inf") if join_bad \
                            else cur_score
                        for chunks in candidates:
                            if not (3 <= len(chunks) <= 6):
                                continue
                            if " ".join(c[0] for c in chunks) != sent:
                                continue
                            trial = mk_part(
                                chunks, movable_texts_of(part)
                                if not embedded_movable(part) else ())
                            s = score(trial, sent)
                            if s < best_score:
                                best, best_score = trial, s
                        if best is None and join_bad:
                            best = regen_part(
                                sent, movable_texts_of(part)
                                if not embedded_movable(part) else ())
                            if best is not None:
                                en_changed_regenerated += 1
                        if best is None:
                            break
                        part = best
                        any_change = True
                    if score(part, sent) > 0:
                        kept_residual += 1
                    new_parts.append(part)
                if any_change:
                    rechunked += 1
                    if isinstance(a, list):
                        array_rechunked += 1
                    t["assembly"] = new_parts if len(new_parts) > 1 \
                        else new_parts[0]
    report.update({"hand_assembly_applied": hand_applied,
                   "assembly_records_rechunked": rechunked,
                   "array_records_rechunked": array_rechunked,
                   "assembly_en_changed_regenerated":
                       en_changed_regenerated,
                   "assembly_parts_kept_residual": kept_residual})

    # C movable embedded because/even-if -> movable=false (strip group)
    stripped = 0
    for p in d["prompts"]:
        for st in p["stances"].values():
            for t in st["tab3_sentence_structure"]:
                a = t["assembly"]
                parts = a if isinstance(a, list) else [a] if a else []
                for part in parts:
                    stripped += strip_embedded_movable(part)
    report["movable_embedded_stripped"] = stripped

    # D formula: exact alignment fixes + adj-modifier labels; sync
    # slot.structure with formula.
    formula_edits = adj_relabelled = 0
    for p in d["prompts"]:
        for sn, st in p["stances"].items():
            slots = {s["slot"]: s for s in st["slots"]}
            for t in st["tab3_sentence_structure"]:
                key = (p["year"], p["id"], sn, t["slot"])
                if key in FORMULA_EDITS:
                    if t["formula"] != FORMULA_EDITS[key]:
                        t["formula"] = FORMULA_EDITS[key]
                        formula_edits += 1
                    ok, spans = r23.formula_align(t["formula"],
                                                  t["example_en"])
                    assert ok and all(s[1] for s in spans), key
                new_formula, n = relabel_adj_slots(t["formula"],
                                                   t["example_en"])
                if n:
                    t["formula"] = new_formula
                    adj_relabelled += n
                slot = slots.get(t["slot"])
                if slot is not None:
                    slot["structure"] = t["formula"]
    report.update({"formula_exact_edits": formula_edits,
                   "adj_modifier_relabelled": adj_relabelled})

    after = collect_stats(d)
    d["counts"]["assembly_records"] = after["assembly_records"]
    d["counts"]["assembly_parts"] = after["assembly_parts"]
    report["after"] = after

    # verification: join per sentence exact, chunk counts, movable ends
    recon_ok = recon_total = 0
    for p in d["prompts"]:
        for st in p["stances"].values():
            for t in st["tab3_sentence_structure"]:
                a = t["assembly"]
                parts = a if isinstance(a, list) else [a] if a else []
                sents = r23.split_sentences(t["example_en"])
                assert len(parts) == len(sents)
                for part, sent in zip(parts, sents):
                    recon_total += 1
                    assert 3 <= len(part["chunks"]) <= 6
                    if " ".join(c["text"]
                                for c in part["chunks"]) == sent:
                        recon_ok += 1
    report["join_per_sentence"] = f"{recon_ok}/{recon_total}"
    assert recon_ok == recon_total

    DATA_PATH.write_text(json.dumps(d, ensure_ascii=False, indent=1)
                         + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
