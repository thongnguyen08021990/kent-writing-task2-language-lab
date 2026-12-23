#!/usr/bin/env python3
"""Round-26 data-overlay fixer.

Owns ONLY academic-v2.json.  Idempotent set-to-value edits; safe to
rerun after the integrator syncs from source (sync overwrites slot
title/idea and Tab1/Tab2 fields, this script re-applies them).
No source/JS/check/docs edits, no commit.  IDs preserved.

Scope:
- Tab1: 2025 de112 P2 restore "promote national development";
  de90 P2 profit-making companies (not the weaker privately run);
  de77 P2 severe consequences + big cities (severe modifies
  consequences, not shortages); de33 P1 EN/VI same proposition
  (right way + some-people attribution in both); 2026 de83 P1
  drop invented "Some argue", P2 keep works showing history and
  culture (not domestic works), irrelevant national-heritage
  pitfall replaced; de136 P2 crucial role + more than before;
  de29 P2 other planets (not elsewhere) + gibberish pitfall
  replaced; de134 both paraphrases carry why + positive/negative
  change; de79 both carry positive/negative trend (P2 also
  restores employer/employee scope); de1 P2 positive/negative
  development, not overall value.
- Tab2: 2026 de18[6] harmful risks category error rewritten
  (risks are possible harms, drinking is the behaviour; exact
  term kept in the example); de1 practise condition opens
  "Dạng sai ... không dùng practice" and de8 meaningful work
  opens "Tương phản" so JS heading derivation sees the right
  relation (condition text only, no JS edit here); minors from
  the sampled set: de53 livelihood [C/U] (corpus POS notation),
  de114 transition
  example completed (school -> university), de58 editorial
  selection gloss/example, de66 mandatory example narrowed
  (not degree-for-medicine/law/engineering wholesale), de80
  aquifer example (pumping lowers the water table / depletes
  an aquifer, it does not lower the rock layer), de12
  artificial desires gloss, de87 isolated incident = vụ việc,
  de15 tourist travel gloss/POS, de137 large chains example
  de-tautologised + gloss, plus clear same-prompt minors
  (public revenue example VI, credentials article, hold
  accountable object order, public scrutiny example VI).
- Titles: overlay-only function mismatches in the 2026
  de129/de30/de93/de94/de65/de29 pattern (template
  branch/detail/result titles vs the sentence's actual
  function: mechanism labelled specification/example, contrast
  labelled specification/example/consequence, weighing
  labelled consequence, concession labelled main point,
  concrete exhibit labelled mechanism, attributed claim
  labelled consequence).  Keyed by exact EN within the prompt
  so a post-sync rerun re-applies them and never hits a
  reworded sentence; slot title, tab3 function and idea
  prefix move together.  Title fixes mirrored in source will
  simply sync in and count as unchanged here.
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"

# ---------------------------------------------------------------- Tab1
# (year, id, paraphrase_index) -> (en, vi, note)
TAB1_EDITS = {
    (2025, "de112", 1): (
        "It is argued that governments should give science a larger "
        "share of education funding than other subjects in order to "
        "promote national development.",
        "Có ý kiến cho rằng chính phủ nên dành cho khoa học phần "
        "ngân sách giáo dục lớn hơn các môn khác để thúc đẩy phát "
        "triển quốc gia.",
        "Larger share giữ tính so sánh tỉ trọng; giữ mục đích "
        "promote national development của đề, không bỏ thành phần "
        "lý do."),
    (2025, "de90", 1): (
        "Whether the benefits of medical services run by "
        "profit-making companies exceed their drawbacks is debated, "
        "given how important good health is to every person.",
        "Việc lợi ích của dịch vụ y tế do các công ty vì lợi nhuận "
        "vận hành có vượt bất lợi hay không còn gây tranh luận, xét "
        "sức khỏe tốt quan trọng thế nào với mỗi người.",
        "Exceed = outweigh; giữ profit-making companies, không làm "
        "nhẹ thành privately run (tư nhân vận hành chưa nói động cơ "
        "lợi nhuận)."),
    (2025, "de77", 1): (
        "Some claim that housing shortages in big cities can cause "
        "severe consequences and that only government action can "
        "solve the problem.",
        "Một số người cho rằng thiếu nhà ở các thành phố lớn có thể "
        "gây hậu quả nghiêm trọng và chỉ hành động của chính phủ "
        "mới giải quyết được vấn đề.",
        "Severe bổ nghĩa consequences, không phải shortages; giữ "
        "big cities và tính tuyệt đối only government action."),
    (2025, "de33", 0): (
        "Older generations often hold traditional ideas about the "
        "right way to live, think and behave, and some people "
        "believe these ideas are not useful in preparing younger "
        "generations for modern life.",
        "Thế hệ lớn tuổi thường giữ những quan niệm truyền thống về "
        "cách sống, cách nghĩ và cách ứng xử đúng đắn, và một số "
        "người tin rằng những quan niệm này không hữu ích trong "
        "việc chuẩn bị cho thế hệ trẻ bước vào đời sống hiện đại.",
        "EN và VI cùng một mệnh đề: giữ often, right way, ba phạm "
        "vi live/think/behave và quy chiếu some people believe."),
    (2026, "de83", 0): (
        "Museums and art galleries should concentrate on works "
        "showing their own country's history and culture rather "
        "than works from other parts of the world.",
        "Bảo tàng và phòng trưng bày nghệ thuật nên tập trung vào "
        "các tác phẩm thể hiện lịch sử và văn hóa của nước mình "
        "thay vì các tác phẩm từ những nơi khác trên thế giới.",
        "Đề nêu mệnh đề trực tiếp, không thêm Some argue; "
        "concentrate on ... rather than là ưu tiên tương đối, "
        "không phải cấm tác phẩm nước ngoài."),
    (2026, "de83", 1): (
        "The question is whether museums and galleries should give "
        "priority to works showing their own country's history and "
        "culture over works from other parts of the world.",
        "Vấn đề là liệu bảo tàng và phòng trưng bày có nên ưu tiên "
        "các tác phẩm thể hiện lịch sử và văn hóa nước mình hơn các "
        "tác phẩm từ những nơi khác trên thế giới hay không.",
        "Giữ works showing history and culture, không rút thành "
        "domestic works; give priority over diễn đạt rather than."),
    (2026, "de136", 1): (
        "The question is why news, which plays a crucial role, "
        "influences people more than before, and whether this is a "
        "positive or negative development.",
        "Vấn đề là vì sao tin tức, vốn đóng vai trò then chốt, ảnh "
        "hưởng đến mọi người nhiều hơn trước, và liệu đây là diễn "
        "biến tích cực hay tiêu cực.",
        "Giữ crucial role và influences more than before cùng cả "
        "hai câu hỏi why + positive or negative."),
    (2026, "de29", 1): (
        "Sending messages to intelligent life on other planets is "
        "favoured by some scientists but regarded by others as too "
        "dangerous.",
        "Gửi thông điệp tới sự sống thông minh trên các hành tinh "
        "khác được một số nhà khoa học ủng hộ nhưng bị người khác "
        "xem là quá nguy hiểm.",
        "Giữ on other planets đúng phạm vi của đề, không mở rộng "
        "thành elsewhere; too dangerous giữ mức quá nguy hiểm."),
    (2026, "de134", 0): (
        "Advertising has less influence on consumers today than it "
        "did in the past, which raises questions about why this "
        "has happened and whether it is a positive or negative "
        "change.",
        "Quảng cáo ngày nay ít ảnh hưởng đến người tiêu dùng hơn "
        "trước, đặt ra câu hỏi vì sao điều này xảy ra và liệu đây "
        "là thay đổi tích cực hay tiêu cực.",
        "Giữ less influence ... than in the past cùng cả hai câu "
        "hỏi why và positive or negative change."),
    (2026, "de134", 1): (
        "Consumers are now less influenced by advertising than in "
        "the past; the reasons for this shift and whether it is a "
        "positive or negative change need to be considered.",
        "Người tiêu dùng nay ít bị quảng cáo ảnh hưởng hơn trước; "
        "cần xét lý do của sự thay đổi này và liệu đây là thay đổi "
        "tích cực hay tiêu cực.",
        "Giữ advertising nói chung và less ... than in the past; "
        "thêm đủ why và positive or negative change của đề."),
    (2026, "de79", 0): (
        "Some countries have passed laws capping the hours an "
        "employer may require an employee to work; the question is "
        "whether this is a positive or negative trend.",
        "Một số quốc gia đã ban hành luật giới hạn số giờ chủ lao "
        "động có thể yêu cầu nhân viên làm việc; vấn đề là liệu đây "
        "là xu hướng tích cực hay tiêu cực.",
        "Limit = cap; ask from = require; giữ some countries và "
        "câu hỏi positive or negative trend."),
    (2026, "de79", 1): (
        "Legal limits on the working hours an employer can ask "
        "from an employee have been introduced in a number of "
        "countries, raising the question of whether this is a "
        "positive or negative trend.",
        "Giới hạn pháp lý về số giờ làm việc mà chủ lao động có "
        "thể yêu cầu nhân viên làm đã được đưa ra ở một số quốc "
        "gia, đặt ra câu hỏi liệu đây là xu hướng tích cực hay "
        "tiêu cực.",
        "Giữ phạm vi employer ask from an employee và a number of "
        "= some; thêm câu hỏi positive or negative trend."),
    (2026, "de1", 1): (
        "Handwriting with a pen, pencil or brush is becoming less "
        "common; the reasons for this trend and whether it is a "
        "positive or negative development need to be considered.",
        "Viết tay bằng bút, bút chì hay bút lông đang trở nên ít "
        "phổ biến hơn; cần xét lý do của xu hướng này và liệu đây "
        "là diễn biến tích cực hay tiêu cực.",
        "Positive or negative development đúng câu hỏi của đề, "
        "không đổi thành overall value; pen = bút, brush = bút "
        "lông."),
}

# (year, id, pitfall_index) -> replacement text
PITFALL_EDITS = {
    (2026, "de83", 2):
        "Rút works showing their own country's history and culture "
        "thành domestic works, hoặc đổi concentrate on thành only "
        "display: mất phạm vi lịch sử/văn hóa và biến ưu tiên "
        "tương đối thành loại trừ tuyệt đối.",
    (2026, "de29", 0):
        "Dùng this view mà không rõ chỉ quan điểm muốn gửi thông "
        "điệp hay quan điểm cho rằng việc này quá nguy hiểm: hai "
        "phía sẽ lẫn nhau.",
}

# ---------------------------------------------------------------- Tab2
# (year, id, term) -> field edits.  Example must contain the exact
# term (case-insensitive), asserted in main().
TAB2_EDITS = {
    # Category error: risks are possible harms, not the behaviour
    # itself ("harmful risks include drinking" was wrong).
    (2026, "de18", "harmful risks"): {
        "vi": "nguy cơ gây hại",
        "near_synonym_conditions":
            "Tương phản — không thay thế: dangerous behaviour là "
            "hành vi nguy hiểm; harmful risks là những nguy cơ gây "
            "hại có thể phát sinh từ hành vi đó.",
        "example_en":
            "Peer pressure can create harmful risks, such as "
            "alcohol poisoning, when young people drink to impress "
            "others.",
        "example_vi":
            "Áp lực bạn bè có thể tạo ra những nguy cơ gây hại, "
            "chẳng hạn ngộ độc rượu, khi người trẻ uống rượu để gây "
            "ấn tượng với người khác."},
    # Heading derivation: opener + "không dùng practice" makes the
    # paired form read as the wrong form in verb position (BrE).
    (2026, "de1", "practise"): {
        "near_synonym_conditions":
            "Dạng sai — cần tránh: không dùng practice làm động từ "
            "trong tiếng Anh Anh; practise là động từ, practice là "
            "danh từ."},
    # Heading derivation: "Tương phản" opener; sustainable work is
    # a different property, not a near-synonym of meaningful work.
    (2026, "de8", "meaningful work"): {
        "near_synonym_conditions":
            "Tương phản — không thay thế: sustainable work là công "
            "việc có thể duy trì lâu dài, còn meaningful work là "
            "công việc có ý nghĩa đối với người làm; một công việc "
            "có thể có ý nghĩa nhưng không duy trì được, hoặc "
            "ngược lại.",
        "example_vi":
            "Công việc tốt nhất thường là công việc có vị trí lâu "
            "dài mà không phải hy sinh công việc có ý nghĩa và duy "
            "trì được lâu dài."},
    # --- sampled minors
    (2025, "de53", "livelihood"): {
        "pos": "noun [C/U]"},
    (2025, "de53", "public revenue"): {
        "example_vi":
            "Nguồn thu công tài trợ trường học, bệnh viện và "
            "đường sá."},
    (2025, "de114", "transition"): {
        "vi": "quá trình/giai đoạn chuyển tiếp",
        "example_en":
            "The transition from school to university needs "
            "support.",
        "example_vi":
            "Giai đoạn chuyển tiếp từ trường phổ thông lên đại "
            "học cần được hỗ trợ."},
    (2025, "de58", "editorial selection"): {
        "pos": "noun phrase [U]",
        "vi": "việc lựa chọn tin/nội dung để đăng",
        "example_en":
            "Editorial selection should be guided by public "
            "importance rather than by novelty alone.",
        "example_vi":
            "Việc lựa chọn tin để đăng nên dựa trên tầm quan "
            "trọng đối với công chúng thay vì chỉ dựa trên tính "
            "mới lạ."},
    (2025, "de58", "hold accountable"): {
        "example_en":
            "Reporting can hold accountable officials who mislead "
            "the public.",
        "example_vi":
            "Đưa tin có thể buộc các quan chức gây hiểu lầm cho "
            "công chúng phải chịu trách nhiệm giải trình."},
    (2025, "de66", "mandatory"): {
        "near_synonym_conditions":
            "Cùng nghĩa trong nhiều ngữ cảnh: cả hai đều là bắt "
            "buộc do quy định; compulsory thường gắn nghĩa vụ do "
            "luật hoặc nhà trường đặt ra, mandatory nhấn yêu cầu "
            "chính thức phải tuân thủ.",
        "example_en":
            "A degree is mandatory for entry to some professions, "
            "such as medicine.",
        "example_vi":
            "Bằng cấp là bắt buộc để bước vào một số nghề, chẳng "
            "hạn y khoa."},
    (2025, "de66", "credentials"): {
        "example_en":
            "A university provides recognised credentials.",
        "example_vi":
            "Một trường đại học cung cấp các chứng chỉ được công "
            "nhận."},
    (2025, "de80", "aquifer"): {
        "vi": "tầng đá/đất chứa nước ngầm",
        "near_synonym_conditions":
            "Groundwater là nước ngầm nói chung; aquifer là tầng "
            "đá/đất chứa và dẫn nước, còn water table là mặt nước "
            "ngầm trong tầng đó.",
        "example_en":
            "Excessive pumping can lower the water table and "
            "deplete an aquifer over time.",
        "example_vi":
            "Bơm hút quá mức có thể làm hạ mặt nước ngầm và làm "
            "cạn dần tầng chứa nước ngầm theo thời gian."},
    (2025, "de12", "artificial desires"): {
        "vi": "mong muốn được tạo ra (không có sẵn)",
        "near_synonym_conditions":
            "Wants là mong muốn nói chung; desires mạnh hơn, và "
            "artificial nhấn mạnh mong muốn được tạo ra chứ không "
            "phải nhu cầu có sẵn.",
        "example_vi":
            "Quảng cáo có thể tạo ra những mong muốn không có sẵn "
            "nơi người tiêu dùng."},
    (2026, "de87", "isolated incident"): {
        # Corpus POS vocabulary: plain "noun phrase" is the
        # countable-phrase label ([U]/[pl.] are the marked forms);
        # countability is shown by "an isolated incident".
        "pos": "noun phrase",
        "vi": "vụ việc đơn lẻ, tách rời",
        "example_vi":
            "Mỗi khiếu nại bị xem như một vụ việc đơn lẻ, tách "
            "rời."},
    (2026, "de87", "public scrutiny"): {
        "example_vi":
            "Sự giám sát của công chúng buộc lực lượng cảnh sát "
            "phải chịu trách nhiệm giải trình."},
    (2026, "de15", "tourist travel"): {
        "pos": "noun phrase [U]",
        "vi": "việc đi du lịch của du khách",
        "near_synonym_conditions":
            "Holidays abroad hẹp vào kỳ nghỉ ở nước ngoài; "
            "tourist travel gồm cả việc đi du lịch trong nước.",
        "example_vi":
            "Việc đi du lịch của du khách chiếm phần lớn các "
            "chuyến bay giải trí đường dài."},
    (2026, "de137", "large chains"): {
        "vi": "các chuỗi cửa hàng lớn",
        "near_synonym_conditions":
            "Big retail groups nhấn tập đoàn bán lẻ; large chains "
            "nhấn chuỗi cửa hàng lớn có nhiều chi nhánh.",
        "example_en":
            "Distinctive small businesses can be displaced by "
            "large chains, weakening local economies and culture.",
        "example_vi":
            "Các doanh nghiệp nhỏ đặc trưng có thể bị các chuỗi "
            "cửa hàng lớn thay thế, làm suy yếu kinh tế và văn hóa "
            "địa phương."},
}

# --------------------------------------------------------------- Titles
# (year, id, exact EN, new title, expected hits).  Hits == 0 is the
# already-synced/reworded state and is reported, not an error;
# anything above expected is an error.
TITLE_RETITLES = [
    # 2026 de129: mechanism/contrast/weighing/concession/specimen
    (2026, "de129",
     "Staff training and purchasing become simpler because the "
     "company can repeat procedures it already knows.",
     "Cơ chế", 2),
    (2026, "de129",
     "However, replacing a distinctive market with the same chain "
     "outlets found elsewhere removes a place tied to local "
     "routines and memories.",
     "So sánh", 1),
    (2026, "de129",
     "A convenient purchase takes a few minutes, while rebuilding "
     "the relationships and traditions centred on the market can "
     "take years.",
     "So sánh", 1),
    (2026, "de129",
     "The disadvantage is concentrated rather than evenly spread: "
     "independent shops and local producers lose customers when "
     "chains use standardised supply and pricing, and residents "
     "lose distinctive streets, recipes and services that made "
     "their town recognisable.",
     "Cụ thể hóa", 1),
    (2026, "de129",
     "A family bakery that cannot match a chain's bulk-buying "
     "costs may close, taking local jobs and recipes with it, "
     "even while shoppers gain lower prices in the chain that "
     "replaces it.",
     "Minh họa", 1),
    (2026, "de129",
     "Those losses are real for the owners who close and for a "
     "town's identity, but they fall on a narrower group than the "
     "lower prices, wider choice and reliable quality that "
     "standardised services bring to most households every week, "
     "so the advantages still outweigh the disadvantages.",
     "Cân trọng lượng", 1),
    # 2026 de30: Admittedly concessions; mechanism/example swap
    (2026, "de30",
     "Admittedly, outside influences become increasingly "
     "important as children grow because school, peers and media "
     "expose them to ideas and expectations beyond the household.",
     "Luận điểm chính (nhượng bộ)", 1),
    (2026, "de30",
     "Admittedly, families establish important early values, "
     "habits and emotional attachments that continue to influence "
     "children.",
     "Luận điểm chính (nhượng bộ)", 1),
    (2026, "de30",
     "Friends can shape behaviour through immediate feedback that "
     "children encounter repeatedly during the school day.",
     "Cơ chế", 2),
    (2026, "de30",
     "A teenager may notice that a dismissive comment ends a "
     "conversation, while asking a question helps them remain "
     "involved in the group.",
     "Minh họa", 2),
    (2026, "de30",
     "If relatives regularly ask the child to describe what "
     "happened and listen to the other person's account, that "
     "response becomes familiar.",
     "Cơ chế", 2),
    # 2026 de93: limit of the remedy, not an example
    (2026, "de93",
     "After a breach, a company can block the means of access "
     "that was used, but doing so does not retrieve any records "
     "that were copied.",
     "Giới hạn/điều kiện", 2),
    # 2026 de94: concrete exhibits, not mechanisms
    (2026, "de94",
     "A museum could display two letters written by people who "
     "experienced the same historical event from different "
     "positions.",
     "Minh họa", 3),
    (2026, "de94",
     "A transport museum could invite families to move pieces on "
     "a model of a crowded railway station.",
     "Minh họa", 3),
    # 2026 de65: contrast pair; attributed claim, not consequence
    (2026, "de65",
     "Closing coal plants by the same date has different "
     "consequences in a country with spare low-carbon capacity "
     "and one with an overstretched grid.",
     "So sánh", 2),
    (2026, "de65",
     "The first can replace much of the lost power quickly, "
     "whereas the second may have no reliable substitute until "
     "new lines and generators are connected.",
     "So sánh", 2),
    (2026, "de65",
     "Supporters therefore argue that only a shared commitment "
     "can limit this leakage and make reductions count.",
     "Luận điểm chính (phía được nêu tên)", 1),
    # 2026 de29: mechanism / contrast / significance, not result
    (2026, "de29",
     "Actually transmitting a distinctive, carefully documented "
     "signal could create a testable chance of a reply that "
     "listening alone cannot provide.",
     "Cơ chế", 3),
    (2026, "de29",
     "The decision to keep listening can be reviewed when new "
     "evidence emerges, whereas a signal already transmitted "
     "cannot simply be withdrawn.",
     "So sánh", 3),
    (2026, "de29",
     "That difference matters because a decision made under deep "
     "uncertainty may have consequences that outlast the people "
     "who made it.",
     "Ý nghĩa rộng hơn", 3),
]


def retitle_slot(slot_rec, tab3_rec, new_title):
    """Move slot title + tab3 function + idea prefix together."""
    changed = 0
    old = slot_rec["title"]
    if old != new_title:
        slot_rec["title"] = new_title
        if slot_rec.get("idea", "").startswith(old + ":"):
            slot_rec["idea"] = new_title + slot_rec["idea"][len(old):]
        changed = 1
    if tab3_rec is not None and tab3_rec["function"] != new_title:
        tab3_rec["function"] = new_title
    return changed


def main():
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    prompts = {(p["year"], p["id"]): p for p in d["prompts"]}
    report = {}

    # --- Tab1 paraphrases + pitfalls
    tab1_changed = 0
    for (y, pid, idx), (en, vi, note) in TAB1_EDITS.items():
        rec = prompts[(y, pid)]["tab1_paraphrase"]["paraphrases"][idx]
        if (rec["en"], rec["vi"], rec["note"]) != (en, vi, note):
            rec["en"], rec["vi"], rec["note"] = en, vi, note
            tab1_changed += 1
    report["tab1_targets"] = len(TAB1_EDITS)
    report["tab1_records_changed"] = tab1_changed

    pitfall_changed = 0
    for (y, pid, idx), text in PITFALL_EDITS.items():
        pitfalls = prompts[(y, pid)]["tab1_paraphrase"]["pitfalls"]
        if pitfalls[idx] != text:
            pitfalls[idx] = text
            pitfall_changed += 1
    report["pitfall_targets"] = len(PITFALL_EDITS)
    report["pitfalls_changed"] = pitfall_changed

    # --- Tab2 named edits (keyed by term; de18[6] is harmful risks)
    tab2_changed = tab2_found = 0
    for p in d["prompts"]:
        for v in p["tab2_vocabulary"]:
            key = (p["year"], p["id"], v["term"])
            if key in TAB2_EDITS:
                tab2_found += 1
                for f, val in TAB2_EDITS[key].items():
                    if v.get(f) != val:
                        v[f] = val
                        tab2_changed += 1
                assert v["term"].lower() in v["example_en"].lower(), key
    assert tab2_found == len(TAB2_EDITS), tab2_found
    report["tab2_targets"] = tab2_found
    report["tab2_fields_changed"] = tab2_changed

    # --- Titles keyed by exact EN
    title_hits = title_changed = title_missing = 0
    per_prompt = Counter()
    for y, pid, en, title, expected in TITLE_RETITLES:
        p = prompts[(y, pid)]
        hits = changed_here = 0
        for st in p["stances"].values():
            tab3 = {t["slot"]: t
                    for t in st["tab3_sentence_structure"]}
            for s in st["slots"]:
                if s["en"] == en:
                    hits += 1
                    changed_here += retitle_slot(
                        s, tab3.get(s["slot"]), title)
        assert hits <= expected, (y, pid, en[:60], hits, expected)
        if hits == 0:
            title_missing += 1
        title_hits += hits
        title_changed += changed_here
        per_prompt[f"{y}{pid}"] += changed_here
    report["title_entries"] = len(TITLE_RETITLES)
    report["title_hits"] = title_hits
    report["title_slots_changed"] = title_changed
    report["title_entries_missing_en"] = title_missing
    report["title_changed_by_prompt"] = dict(sorted(per_prompt.items()))

    DATA_PATH.write_text(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
