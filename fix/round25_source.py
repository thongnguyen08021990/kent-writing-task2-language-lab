#!/usr/bin/env python3
"""Round-25 DATA-SOURCE fixes.

Owns ONLY 2025.json, 2026.json, handwriting.json.  Does not touch
academic-v2.json / language-lab.js / index.html / check.js / docs
and does not commit/push/merge/deploy: the integrator syncs
overlay slots from these source edits.  Prints EN/VI/label slots
changed (for that sync) plus structure/words change counts and
detector counts before/after.

A. Exacts: 2025 de82 view_a_stronger b2s1 dangling-agent EN
   rewritten as a where-clause (VI matched); 2026 de134 default
   conclusion VI, de137 view_a/view_b conclusion VI, 2025 de91
   b2s4 VI 'result is' restored, de105 VI spurious 'ton kem'
   removed, de102 VI softening (x3) removed, small EN/VI slips
   de91/de85/de80/de65 (both years where locatable), 2026 de78
   agree route labels rewritten to match their routes (body2
   alternative was opposite-thesis), 2025 de112 idea fragment
   'The dao tao' -> 'Vi the dao tao'.  English left in VI
   positions (de63 displacement / de52 outweigh) is not present
   in source VI/idea (guard counts it; overlay-only residual).
B. Words cues, corpus-wide, all routes: severed cues repaired
   constrained -- a cue must be a grammatical complete fragment
   of its sentence.  Detectors: cue ending in a subordinator
   (whether/how/before/where/...), subordinator clause with no
   finite verb (or copula/transitive verb with no complement),
   cue ending in a transitive verb whose object/complement
   follows in the EN, help/make/let/allow/... + object with the
   complement cut off, complement-noun + preposition cut off
   (need for, check that, edition of), attributive modifier cut
   from its head noun, feel/seem/become + complement cut off,
   and help-cues severed from their modal (agreement/modal
   restored by prepending can/could/might/...).  Repair extends
   the cue rightwards in its own EN to the minimal complete
   fragment (never across sentence punctuation), then drops
   nested duplicates created by extension.
C. Structure, corpus-wide, token-aligned surgical unmasking:
   masked runs are aligned to EN tokens; tokens that carry
   grammatical function are unmasked verbatim -- main verbs
   missing from the old lexicon (dominate/intervene/exchange/
   expose/emphasise/integrate/submit/evolve/simplify/... in
   verb position), function words/phrases (above/below, in
   order to, as soon as, set aside, all else, how far, then,
   alone, throughout, alongside, ...), comparatives,
   predicate adjectives after adverbs, subject head of a
   multi-token masked run collapsed before a finite verb
   (de42 'reason instruction does'), and commas inside masked
   runs (list items merged 3->2 are split back into separate
   placeholders).  EN-changed slots get a regenerated
   token-aligned frame with the same retain rules.
   Guided-positive (handwriting.json positive) is included.

Idempotent: exacts are set-by-slot / exact-string replacement,
repaired cues no longer trip the detectors, unmasked structure
tokens stay unmasked.  Run twice: hashes stable.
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
_spec.loader.exec_module(_r23)  # lexicon/detectors only; no writes

FILES = ["2025.json", "2026.json", "handwriting.json"]
DATA = {fn: json.loads((ROOT / fn).read_text(encoding="utf-8"))
        for fn in FILES}
counts = collections.Counter()
envi_changes = []      # (path, field) en/vi/label for overlay sync
warnings = []
DRY = "--dry-run" in sys.argv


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
            core = old.strip().rstrip(".")
            if core and core in rec["idea"]:
                rec["idea"] = rec["idea"].replace(
                    core, new.strip().rstrip("."))
                counts["idea_embedded_vi_synced"] += 1
    return True


def set_slot(year, de, stance, section, slot, en=None, vi=None,
             words=None, idea=None):
    sv = DATA[f"{year}.json"][de]["stances"][stance]
    targets = []
    if section in ("intro", "conclusion"):
        targets.append((f"{year}.json/{de}/stances/{stance}/"
                        f"{section}/{slot}", sv[section][slot]))
    else:
        for rt, slots in sv[section].items():
            if slot in slots:
                targets.append((f"{year}.json/{de}/stances/{stance}/"
                                f"{section}/{rt}/{slot}", slots[slot]))
    if not targets:
        warnings.append(f"missing {year} {de} {stance} {section} {slot}")
        return
    for path, rec in targets:
        if en is not None:
            _set_field(path, rec, "en", en)
        if vi is not None:
            _set_field(path, rec, "vi", vi)
        if idea is not None and rec["idea"] != idea:
            rec["idea"] = idea
            counts["exact_idea"] += 1
        if words is not None and rec["words"] != list(words):
            rec["words"] = list(words)
            counts["exact_words"] += 1


def replace_vi(year, de, old, new):
    """Replace exact VI string everywhere in one topic (+idea)."""
    n = 0
    for path, rec in records():
        if not path.startswith(f"{year}.json/{de}/"):
            continue
        if rec["vi"] == old:
            _set_field(path, rec, "vi", new)
            n += 1
    if n == 0:
        # already applied (idempotent) or not locatable: check new
        if not any(rec["vi"] == new for path, rec in records()
                   if path.startswith(f"{year}.json/{de}/")):
            warnings.append(f"vi exact not found {year} {de}: {old[:60]}")
    return n


def set_label(year, de, stance, section, route, new):
    labels = DATA[f"{year}.json"][de]["stances"][stance][
        "route_labels"][section]
    if labels.get(route) != new:
        labels[route] = new
        envi_changes.append(
            (f"{year}.json/{de}/stances/{stance}/route_labels/"
             f"{section}/{route}", "label"))
        counts["exact_label"] += 1


def exacts():
    # 2025 de82 view_a_stronger b2s1: dangling agent -> where-clause
    set_slot(
        2025, "de82", "view_a_stronger", "body2", "b2s1",
        en="I believe children should be taught recycling and "
           "waste avoidance at school, where organised lessons "
           "can reach pupils from many backgrounds, reinforced "
           "by practice at home.",
        vi="Tôi tin trẻ nên được dạy tái chế và tránh lãng phí "
           "ở trường, nơi các bài học có hệ thống có thể đến "
           "với học sinh từ nhiều hoàn cảnh khác nhau, được "
           "củng cố qua thực hành ở nhà.",
        words=["organised lessons"])
    # 2026 de134 default conclusion VI (claims independently /
    # because it rewards were garbled/false)
    set_slot(
        2026, "de134", "default", "conclusion", "conclusion",
        vi="Người tiêu dùng khó bị quảng cáo thuyết phục hơn vì "
           "các chương trình khuyến mãi thường xuyên tranh giành "
           "sự chú ý và người mua có thể kiểm chứng các tuyên "
           "bố một cách độc lập. Tôi coi đó chủ yếu là tích cực "
           "vì nó thưởng cho hiệu quả thực chất, dù những lời "
           "giới thiệu được trả tiền mà không công khai có thể "
           "làm suy yếu chính lợi ích ấy.")
    # 2026 de137 both (view_a / view_b) conclusion VI
    set_slot(
        2026, "de137", "view_a_stronger", "conclusion", "conclusion",
        vi="Tôi coi sự lan rộng của cùng các cửa hàng và sản "
           "phẩm chủ yếu là tích cực vì nó cải thiện khả năng "
           "tiếp cận, độ tin cậy và giá cả. Lợi ích của nó mạnh "
           "nhất khi khách hàng có thêm lựa chọn quen thuộc mà "
           "không mất đi những doanh nghiệp đáp ứng nhu cầu địa "
           "phương riêng biệt.")
    set_slot(
        2026, "de137", "view_b_stronger", "conclusion", "conclusion",
        vi="Tôi đặt trọng lượng lớn hơn vào nguy cơ các doanh "
           "nghiệp địa phương bị đẩy ra. Sản phẩm quen thuộc có "
           "thể khiến việc mua sắm dễ dàng hơn, nhưng mất đi "
           "các doanh nghiệp địa phương và những kỹ năng mà "
           "chúng duy trì là một cái giá lâu dài hơn khi một "
           "danh mục hàng hóa tiêu chuẩn không thể thay thế "
           "những gì chúng cung cấp.")
    # 2025 de91 b2s4 VI dropped 'The result is'
    replace_vi(
        2025, "de91",
        "Một môi trường đô thị sạch hơn, an toàn hơn và hấp dẫn "
        "hơn, khuyến khích đi bộ và đạp xe.",
        "Kết quả là một môi trường đô thị sạch hơn, an toàn hơn "
        "và hấp dẫn hơn, khuyến khích việc đi bộ và đạp xe.")
    # 2025 de105 VI added 'ton kem' (costly) not in EN
    replace_vi(
        2025, "de105",
        "Khi các lựa chọn số cải thiện, lý do duy trì bảo tàng "
        "và phòng trưng bày nghệ thuật công cộng tốn kém vì vậy "
        "yếu đi.",
        "Vì vậy, khi các lựa chọn số cải thiện, lý do duy trì "
        "bảo tàng và phòng trưng bày nghệ thuật công cộng yếu đi.")
    # 2025 de102 VI softening x3: EN trigger/make (categorical)
    # -> VI 'co the' + 'mot so nguoi'
    replace_vi(
        2025, "de102",
        "Hình ảnh cơ thể và lối sống lý tưởng hóa có thể thúc "
        "đẩy so sánh xã hội và khiến một số người cảm thấy mình "
        "chưa đủ tốt.",
        "Bằng cách phô bày lối sống lý tưởng hóa và thân hình "
        "hoàn hảo, quảng cáo khơi dậy sự so sánh xã hội và "
        "khiến mọi người cảm thấy mình chưa đủ tốt.")
    # small slips, locatable in source
    # 2025 de91 b1s2 VI dropped 'may'
    replace_vi(
        2025, "de91",
        "Người cao tuổi, người khuyết tật, thợ dịch vụ và gia "
        "đình có trẻ nhỏ đôi khi phụ thuộc vào phương tiện cá "
        "nhân cho các chuyến đi thiết yếu.",
        "Người cao tuổi, người khuyết tật, thợ dịch vụ và gia "
        "đình có trẻ nhỏ đôi khi có thể phải phụ thuộc vào "
        "phương tiện cá nhân cho các chuyến đi thiết yếu.")
    # 2025 de85 VI missing 'voi' after gan / phu hop
    replace_vi(
        2025, "de85",
        "Người lớn không đọc hoặc viết được có thể bị hạn chế "
        "cơ hội việc làm và khó dùng thông tin y tế hay dịch vụ "
        "công; chính phủ nên mở lớp đọc viết miễn phí, dễ tiếp "
        "cận, gắn nhu cầu hằng ngày này.",
        "Người lớn không biết đọc hoặc viết có thể bị hạn chế "
        "cơ hội việc làm và gặp khó khăn khi dùng thông tin y "
        "tế hay dịch vụ công; chính phủ nên mở các lớp đọc "
        "viết miễn phí, dễ tiếp cận, gắn với những nhu cầu hằng "
        "ngày này.")
    replace_vi(
        2025, "de85",
        "Mù chữ ở người lớn hạn chế tính độc lập, cơ hội việc "
        "làm và khả năng tiếp cận dịch vụ thiết yếu, vì vậy "
        "chính phủ nên cung cấp các chương trình xóa mù chữ "
        "miễn phí, dễ tiếp cận và phù hợp nhu cầu thực tế của "
        "người trưởng thành.",
        "Mù chữ ở người lớn hạn chế tính độc lập, cơ hội việc "
        "làm và khả năng tiếp cận dịch vụ thiết yếu, vì vậy "
        "chính phủ nên cung cấp các chương trình xóa mù chữ "
        "miễn phí, dễ tiếp cận và phù hợp với nhu cầu thực tế "
        "của người học trưởng thành.")
    # 2025 de80 integrated intro2: fresh water != nuoc sach
    replace_vi(
        2025, "de80",
        "Mọi người nên được bảo đảm tiếp cận nước sạch cho các "
        "nhu cầu cơ bản, còn chính phủ nên kiểm soát mức tiêu "
        "thụ quá mức và không thiết yếu để bảo vệ một nguồn tài "
        "nguyên chung có giới hạn.",
        "Mọi người nên được bảo đảm tiếp cận nước ngọt cho các "
        "nhu cầu cơ bản, còn chính phủ nên kiểm soát mức tiêu "
        "thụ quá mức và không thiết yếu để bảo vệ một nguồn tài "
        "nguyên chung có giới hạn.")
    # 2025 de65 completely_disagree intro2 VI dropped 'can'
    replace_vi(
        2025, "de65",
        "Tôi hoàn toàn không đồng ý vì sức khỏe, các mối quan "
        "hệ và giá trị cá nhân tạo ý nghĩa mà công việc không "
        "thay thế được; con người còn có thể tìm mục tiêu sâu "
        "sắc trong gia đình, tình nguyện, đức tin và sáng tạo "
        "ngoài việc làm có trả lương.",
        "Tôi hoàn toàn không đồng ý vì sức khỏe, các mối quan "
        "hệ và giá trị cá nhân có thể tạo ý nghĩa mà công việc "
        "không thay thế được; con người còn có thể tìm mục tiêu "
        "sâu sắc trong gia đình, tình nguyện, đức tin và sáng "
        "tạo ngoài việc làm có trả lương.")
    # 2026 de65 largely_agree conclusion idea was English meta
    set_slot(
        2026, "de65", "largely_agree", "conclusion", "conclusion",
        idea="Khép lập luận: Hành động quốc tế ngay để mọi quốc "
             "gia giảm nhiên liệu hóa thạch, với yêu cầu chung "
             "chống trì hoãn và tài trợ, lộ trình theo năng lực "
             "từng nước")
    # 2026 de85 conclusion VI garbled tail
    replace_vi(
        2026, "de85",
        "Tôi phần lớn không đồng ý thích ứng nên thay phòng "
        "ngừa. Cộng đồng cần quản lý rủi ro đang ảnh hưởng họ, "
        "còn giảm phát thải hạn chế quy mô điều chỉnh tương "
        "lai và nguy cơ mất mát biện pháp địa phương không đảo "
        "được.",
        "Tôi phần lớn không đồng ý rằng thích ứng nên thay thế "
        "phòng ngừa. Cộng đồng cần quản lý những rủi ro đang "
        "ảnh hưởng đến họ, còn giảm phát thải hạn chế quy mô "
        "điều chỉnh trong tương lai và nguy cơ những mất mát "
        "mà biện pháp địa phương không thể đảo ngược.")
    # 2026 de80 conclusion VI awkward 'binh dien chung'
    for path, rec in records():
        if path.startswith("2026.json/de80/") and \
                "xét trên bình diện chung" in rec["vi"]:
            _set_field(path, rec, "vi", rec["vi"].replace(
                "xét trên bình diện chung", "xét chung"))
    # 2026 de91 conclusion VI garbled 'xu ly huong dich chuyen'
    for path, rec in records():
        if path.startswith("2026.json/de91/") and \
                "xử lý hướng dịch chuyển của nhu cầu tương lai" \
                in rec["vi"]:
            _set_field(path, rec, "vi", rec["vi"].replace(
                "xử lý hướng dịch chuyển của nhu cầu tương lai",
                "đón hướng dịch chuyển của nhu cầu trong tương lai"))
    # 2026 de78 agree route labels: body2 alternative was
    # opposite-thesis (support shortage); body1/body2 primary
    # labels also did not match their routes.  Rewrite all three
    # from their route branch sentences (label convention).
    set_label(2026, "de78", "agree", "body1", "primary",
              "Chính — học sinh không có năng khiếu ngôn ngữ có "
              "thể lặp lại cùng những từ mỗi tuần mà vẫn không "
              "dùng được chúng trong câu")
    set_label(2026, "de78", "agree", "body2", "primary",
              "Chính — ngay cả khi giáo viên nghe riêng học sinh "
              "đó, âm và mẫu câu không ở lại trong trí nhớ như "
              "với học sinh có năng khiếu")
    set_label(2026, "de78", "agree", "body2", "alternative",
              "Thay thế — ngay cả dạy kèm cá nhân cũng không thể "
              "cho học sinh khả năng nghe âm và trí nhớ từ vựng "
              "mà năng khiếu tự nhiên mang lại")
    # 2025 de112 idea fragment missing 'Vi' (all occurrences)
    for path, rec in records():
        if path.startswith("2025.json/de112/") and \
                "Hệ quả: Thế đào tạo" in rec["idea"]:
            rec["idea"] = rec["idea"].replace(
                "Hệ quả: Thế đào tạo", "Hệ quả: Vì thế đào tạo")
            counts["exact_idea"] += 1
    for path, rec in records():
        if "habitat" in rec["idea"]:
            rec["idea"] = rec["idea"].replace(
                "Phục hồi habitat gồm thực vật bản địa + hành lang",
                "Phục hồi môi trường sống gồm thực vật bản địa "
                "và hành lang sinh thái")
            counts["exact_idea"] += 1
    # exact cue replacements that right-extension cannot repair
    # (object is an antecedent before the cue)
    CUE_EXACT = {
        "help to address over time":
            "problems that education can help to address",
    }
    for path, rec in records():
        rec["words"] = [CUE_EXACT.get(c, c) for c in rec["words"]]
        if any(c in CUE_EXACT.values() for c in rec["words"]):
            counts["exact_cue_replaced"] += 0  # counted in words pass


# ---------------------------------------------------------------- words
TOKEN_RE = re.compile(
    r"\d+[A-Za-z]+|\d+(?:[.,]\d+)?(?:-[A-Za-z]+(?:-[A-Za-z]+)*|-)?"
    r"|[A-Za-z]+(?:['’\-][A-Za-z]+)*(?:['’](?=[\s.,;:!?)]|$))?"
    r"|[^\sA-Za-z\d]")
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'’-]*")

EXTRA_VERB_BASES = (
    "dominate intervene exchange expose emphasise emphasize "
    "integrate submit evolve simplify disrupt refine coexist "
    "hesitate await stall shorten lengthen reschedule amplify "
    "imitate transmit stress contradict prompt accommodate "
    "reopen deter inform block wrap push laugh accompany "
    "undermine outweigh reinforce foster nurture cultivate "
    "facilitate hinder hamper impede obstruct accelerate "
    "trigger spark provoke generate yield judge internalise "
    "internalize master copy persist admire progress type "
    "destroy book widen narrow register express enjoy dislike "
    "seek address identify distinguish decide determine reveal "
    "understand check tell teach show give make keep allow let "
    "enable ensure force require encourage prompt cause lead "
    "pull drive bring take get find consider regard view treat "
    "describe define recognise recognize leave set put place "
    "turn convert transform reduce increase raise lower feel "
    "seem look sound grow become remain prove represent involve "
    "include contain provide offer support create produce affect "
    "influence shape form constitute comprise entail imply "
    "suggest indicate demonstrate handle manage control prevent "
    "protect discourage motivate inspire attract accept reject "
    "refuse select maintain replace remove introduce launch "
    "establish enhance strengthen weaken damage harm avoid limit "
    "restrict expand extend achieve reach visit join win lose "
    "study learn train practise practice read write speak listen "
    "watch hear remember forget know discover explain discuss "
    "compare examine evaluate assess measure test review report "
    "promote design plan organise organize regulate ban permit "
    "demand justify reflect match connect link combine merge "
    "unite divide separate resemble align compete cooperate "
    "interact communicate adapt adjust modify alter translate "
    "interpret perceive observe notice realise realize imagine "
    "suppose assume expect anticipate predict estimate calculate "
    "count obtain gain secure guarantee promise claim state note "
    "apply access respect record scale approach fear purchase "
    "restore base"
).split()
VERB_FORMS25 = set(_r23.ALL_VERB_FORMS)
for _b in EXTRA_VERB_BASES:
    VERB_FORMS25 |= _r23._verb_forms(_b)
AUX25 = set(_r23.AUX) | {"cannot"}
MODALS = set("can could may might should would will must shall".split())
SUB_CLAUSE = set(
    "whether how where when why what which who whom if because "
    "although while unless that".split())
END_SUB = SUB_CLAUSE | set("before after until since once".split())
END_FUNCTION = set(
    "of for to from with by at on in into through without within "
    "between among against towards toward upon per via as than "
    "over under about during despite unlike near beyond behind "
    "beside besides onto around "
    "and or but nor so yet the a an its their his her "
    "our your my this these those is are was were be been being "
    "am can could may might should would will must shall has have "
    "had do does did more less better worse greater higher lower "
    "fewer most least able unable likely extra not never no "
    "outside".split())
# transitive verbs that cannot end a cue when an object follows
TRANS_END = set(
    "ask asks decide decides determine determines reveal reveals "
    "identify identifies distinguish distinguishes address "
    "addresses seek seeks tell tells teach teaches show shows "
    "give gives make makes allow allows let lets enable enables "
    "ensure ensures force forces require requires encourage "
    "encourages involve involves include includes contain "
    "contains represent represents constitute constitutes "
    "comprise comprises entail entails imply implies suggest "
    "suggests indicate indicates demonstrate demonstrates "
    "emphasise emphasises emphasize emphasizes expose exposes "
    "integrate integrates submit submits dominate dominates "
    "handle handles manage manages control controls prevent "
    "prevents protect protects discourage discourages motivate "
    "motivates inspire inspires attract attracts accept accepts "
    "reject rejects refuse refuses select selects maintain "
    "maintains replace replaces remove removes introduce "
    "introduces establish establishes enhance enhances "
    "strengthen strengthens weaken weakens damage damages avoid "
    "avoids limit limits restrict restricts expand expands "
    "extend extends achieve achieves reach reaches visit visits "
    "join joins win wins lose loses study studies learn learns "
    "practise practises practice practices read reads write "
    "writes speak speaks listen listens watch watches hear hears "
    "remember remembers forget forgets know knows discover "
    "discovers explain explains describe describes discuss "
    "discusses compare compares examine examines evaluate "
    "evaluates assess assesses measure measures test tests "
    "review reviews report reports promote promotes design "
    "designs plan plans organise organises organize organizes "
    "regulate regulates ban bans permit permits demand demands "
    "justify justifies reflect reflects match matches connect "
    "connects link links combine combines merge merges unite "
    "unites divide divides separate separates resemble resembles "
    "align aligns compete competes cooperate cooperates interact "
    "interacts communicate communicates adapt adapts adjust "
    "adjusts modify modifies alter alters transform transforms "
    "convert converts translate translates interpret interprets "
    "perceive perceives observe observes notice notices realise "
    "realises realize realizes imagine imagines suppose supposes "
    "assume assumes expect expects anticipate anticipates predict "
    "predicts estimate estimates calculate calculates count "
    "counts obtain obtains gain gains secure secures guarantee "
    "guarantees promise promises claim claims state states note "
    "notes apply applies understand understands judge judges "
    "consider considers check checks help helps keep keeps "
    "provide provides offer offers support supports create "
    "creates produce produces cause causes affect affects "
    "influence influences shape shapes form forms prove proves "
    "prompt prompts contradict contradicts stress stresses "
    "access accesses respect respects record records scale scales "
    "approach approaches fear fears purchase purchases restore "
    "restores exchange exchanges transmit transmits".split())
TRANS_BASES = (
    "ask decide determine reveal identify distinguish address seek "
    "tell teach show give make allow let enable ensure force "
    "require encourage involve include contain represent "
    "constitute comprise entail imply suggest indicate demonstrate "
    "emphasise emphasize expose integrate submit dominate handle "
    "manage control prevent protect discourage motivate inspire "
    "attract accept reject refuse select maintain replace remove "
    "introduce establish enhance strengthen weaken damage avoid "
    "limit restrict expand extend achieve reach visit join win "
    "lose train practise practice read write speak listen watch "
    "hear remember forget know discover explain describe discuss "
    "compare examine evaluate assess measure test review report "
    "promote design plan organise organize regulate ban permit "
    "demand justify reflect match connect link combine merge "
    "unite divide separate resemble align compete cooperate "
    "interact communicate adapt adjust modify alter transform "
    "convert translate interpret perceive observe notice realise "
    "realize imagine suppose assume expect anticipate predict "
    "estimate calculate count obtain gain secure guarantee "
    "promise claim state note apply understand judge consider "
    "check help keep provide offer support create produce cause "
    "affect influence shape form prove prompt contradict stress "
    "access respect record scale approach fear purchase restore "
    "exchange transmit choose pick prefer want need like enjoy "
    "disclose meet receive get take share publish announce "
    "declare admit confess deny confirm verify investigate "
    "explore research verify solve resolve settle decide choose "
    "elect appoint nominate vote campaign protest march strike "
    "boycott lobby petition displace impose dislike gain see hear "
    "feel watch find build increase decrease raise lower reduce "
    "improve develop arrange organise organize prepare outlive "
    "offend fund schedule restore prevent avoid collect gather "
    "store hold carry bring send deliver transport ship import "
    "export manufacture construct absorb lack determine govern "
    "rule serve face suffer experience undergo earn attain "
    "ensure point refer relate belong consist comprise contain "
    "involve entail imply require deserve merit warrant account "
    "constitute represent symbolise symbolize mirror suit fit "
    "pertain associate split vary differ correspond conflict "
    "clash collaborate respond react forecast total average "
    "fluctuate stabilise stabilize plunge soar surge slide drop "
    "shrink vanish emerge remain stay last end open close enter "
    "exit cross depart move drive ride fly sail walk run swim "
    "climb jump sleep eat drink cook waste reuse recycle throw "
    "discard sort"
).split()
for _b in TRANS_BASES:
    TRANS_END |= _r23._verb_forms(_b)
TRANS_END |= {"made", "gave", "took", "found", "brought",
              "thought", "bought", "caught", "taught", "sold",
              "told", "paid", "sent", "built", "spent", "chose",
              "wrote", "spoke", "broke", "forgot", "understood",
              "became", "began", "grew", "threw", "heard", "felt",
              "meant", "led", "won", "lost", "met", "saw", "knew",
              "had", "did", "said", "got", "left", "kept", "held"}
TRANS_END |= {"learn", "learns", "study", "studies", "test",
              "tests", "approach", "approaches", "practice",
              "practices", "report", "reports", "plan", "plans",
              "state", "states", "demand", "demands", "claim",
              "claims", "note", "notes", "record", "records",
              "scale", "scales", "access", "respect", "fear",
              "fears", "purchase", "purchases", "exchange",
              "exchanges", "form", "forms", "shape", "shapes",
              "cause", "causes", "effect", "effects", "build",
              "builds", "increase", "increases", "decrease",
              "decreases", "raise", "raises", "lower", "lowers",
              "reduce", "reduces", "improve", "improves",
              "develop", "develops", "arrange", "arranges",
              "see", "sees", "hear", "hears", "feel", "feels",
              "watch", "watches", "find", "finds", "outlive",
              "outlives", "offend", "offends", "fund", "funds",
              "schedule", "schedules", "restore", "restores",
              "collect", "collects", "gather", "gathers",
              "store", "stores", "hold", "holds", "carry",
              "carries", "bring", "brings", "send", "sends",
              "deliver", "delivers", "transport", "transports",
              "ship", "ships", "import", "imports", "export",
              "exports", "manufacture", "manufactures",
              "construct", "constructs", "absorb", "absorbs",
              "lack", "lacks", "determine", "determines",
              "govern", "governs", "rule", "rules", "serve",
              "serves", "face", "faces", "suffer", "suffers",
              "experience", "experiences", "undergo",
              "undergoes", "earn", "earns", "attain", "attains",
              "ensure", "ensures", "point", "points", "refer",
              "refers", "relate", "relates", "belong", "belongs",
              "consist", "consists", "comprise", "comprises",
              "contain", "contains", "involve", "involves",
              "entail", "entails", "imply", "implies",
              "require", "requires", "deserve", "deserves",
              "merit", "merits", "warrant", "warrants",
              "account", "accounts", "constitute", "constitutes",
              "represent", "represents", "symbolise",
              "symbolises", "symbolize", "symbolizes",
              "mirror", "mirrors", "suit", "suits", "fit",
              "fits", "pertain", "pertains", "associate",
              "associates", "split", "splits", "vary", "varies",
              "differ", "differs", "correspond", "corresponds",
              "conflict", "conflicts", "clash", "clashes",
              "collaborate", "collaborates", "respond",
              "responds", "react", "reacts", "forecast",
              "forecasts", "total", "totals", "average",
              "averages", "fluctuate", "fluctuates", "stabilise",
              "stabilises", "stabilize", "stabilizes",
              "decline", "declines", "plunge", "plunges",
              "soar", "soars", "surge", "surges", "slide",
              "slides", "drop", "drops", "shrink", "shrinks",
              "vanish", "vanishes", "emerge", "emerges",
              "remain", "remains", "stay", "stays", "last",
              "lasts", "end", "ends", "open", "opens", "close",
              "closes", "enter", "enters", "exit", "exits",
              "cross", "crosses", "depart", "departs", "move",
              "moves", "drive", "drives", "ride", "rides",
              "fly", "flies", "sail", "sails", "walk", "walks",
              "run", "runs", "swim", "swims", "climb", "climbs",
              "jump", "jumps", "sleep", "sleeps", "eat", "eats",
              "drink", "drinks", "cook", "cooks", "waste",
              "wastes", "reuse", "reuses", "recycle",
              "recycles", "throw", "throws", "discard",
              "discards", "sort", "sorts"}
COMPLEMENT_VERBS = set(
    "help helps make makes keep keeps let lets allow allows "
    "enable enables force forces require requires encourage "
    "encourages teach teaches tell tells show shows give gives "
    "prompt prompts cause causes lead leads push pushes pull "
    "pulls drive drives bring brings take takes get gets find "
    "finds consider considers regard regards view views treat "
    "treats describe describes define defines recognise "
    "recognises recognize recognizes leave leaves set sets put "
    "puts place places turn turns convert converts transform "
    "transforms reduce reduces increase increases raise raises "
    "lower lowers prevent prevents stop stops discourage "
    "discourages motivate motivates inspire inspires".split())
FEEL_VERBS = set(
    "feel feels felt seem seems seemed look looks looked sound "
    "sounds sounded grow grows grew turn turns turned become "
    "becomes became remain remains remained stay stays stayed "
    "prove proves proved".split())
COMPLEMENT_NOUN_PREPS = {
    "need": {"for", "to"}, "needs": {"for", "to"},
    "access": {"to"}, "ability": {"to"}, "abilities": {"to"},
    "opportunity": {"to", "for"}, "opportunities": {"to", "for"},
    "chance": {"to", "of"}, "chances": {"to", "of"},
    "way": {"to", "of"}, "ways": {"to", "of"},
    "reason": {"for", "to"}, "reasons": {"for", "to"},
    "decision": {"to"}, "decisions": {"to"},
    "attempt": {"to"}, "attempts": {"to"},
    "effort": {"to"}, "efforts": {"to"},
    "failure": {"to"}, "failures": {"to"},
    "tendency": {"to"}, "tendencies": {"to"},
    "right": {"to"}, "rights": {"to"},
    "freedom": {"to"}, "pressure": {"on", "to"},
    "demand": {"for"}, "demands": {"for"},
    "responsibility": {"for", "to"},
    "responsibilities": {"for", "to"},
    "duty": {"to"}, "duties": {"to", "on"},
    "role": {"in"}, "roles": {"in"},
    "effect": {"on"}, "effects": {"on"},
    "impact": {"on"}, "impacts": {"on"},
    "influence": {"on", "over"}, "influences": {"on", "over"},
    "risk": {"of"}, "risks": {"of"},
    "cost": {"of"}, "costs": {"of"},
    "benefit": {"of"}, "benefits": {"of"},
    "advantage": {"of"}, "advantages": {"of"},
    "disadvantage": {"of"}, "disadvantages": {"of"},
    "problem": {"of", "with"}, "problems": {"of", "with"},
    "difficulty": {"in", "with"}, "difficulties": {"in", "with"},
    "possibility": {"of"}, "possibilities": {"of"},
    "likelihood": {"of"}, "evidence": {"of", "for", "that"},
    "proof": {"of", "that"}, "sign": {"of", "that"},
    "signs": {"of", "that"}, "result": {"of"},
    "results": {"of"}, "consequence": {"of"},
    "consequences": {"of"}, "cause": {"of"}, "causes": {"of"},
    "source": {"of"}, "sources": {"of"}, "lack": {"of"},
    "absence": {"of"}, "presence": {"of"},
    "level": {"of"}, "levels": {"of"}, "rate": {"of"},
    "rates": {"of"}, "number": {"of"}, "numbers": {"of"},
    "amount": {"of"}, "amounts": {"of"}, "range": {"of"},
    "ranges": {"of"}, "variety": {"of"}, "type": {"of"},
    "types": {"of"}, "kind": {"of"}, "kinds": {"of"},
    "form": {"of"}, "forms": {"of"}, "part": {"of"},
    "parts": {"of"}, "piece": {"of"}, "pieces": {"of"},
    "group": {"of"}, "groups": {"of"}, "set": {"of"},
    "sets": {"of"}, "series": {"of"}, "list": {"of"},
    "lists": {"of"}, "edition": {"of"}, "editions": {"of"},
    "check": {"that", "on"}, "checks": {"that", "on"},
    "claim": {"that"}, "claims": {"that"},
    "idea": {"that", "of"}, "ideas": {"that", "of"},
    "fact": {"that"}, "facts": {"that"},
    "belief": {"that"}, "beliefs": {"that"},
    "hope": {"that", "of"}, "hopes": {"that", "of"},
    "fear": {"that", "of"}, "fears": {"that", "of"},
    "desire": {"to", "for"}, "wish": {"to"},
    "intention": {"to"}, "intentions": {"to"},
    "plan": {"to", "for"}, "plans": {"to", "for"},
    "aim": {"to", "of"}, "aims": {"to", "of"},
    "goal": {"of"}, "goals": {"of"}, "purpose": {"of"},
    "purposes": {"of"}, "capacity": {"to", "for"},
    "capacities": {"to", "for"}, "potential": {"to", "for"},
    "habit": {"of"}, "habits": {"of"},
    "support": {"for"}, "help": {"with", "for"},
    "protection": {"from", "against"},
    "guidance": {"on"}, "advice": {"on"},
    "feedback": {"on", "about"},
    "information": {"about", "on"},
    "knowledge": {"of", "about"},
    "experience": {"of", "in", "with"},
    "training": {"in", "for"}, "skills": {"in"},
    "skill": {"in"}, "denial": {"of"},
    "account": {"of", "for"}, "accounts": {"of", "for"},
}
MODIFIER_END = set(
    "school core public social digital online local national "
    "global general special particular specific total whole "
    "entire complete main major minor full free clear essential "
    "important necessary possible difficult easy hard common "
    "ordinary regular normal typical young old new early late "
    "recent current future past present modern traditional "
    "ancient contemporary unsafe safe healthy unhealthy "
    "affordable available accessible reliable realistic "
    "attractive expensive accurate effective efficient practical "
    "useful valuable significant substantial considerable serious "
    "severe strong weak large small big high low long short wide "
    "narrow broad deep shallow heavy light dark bright clean "
    "dirty rich poor happy sad busy quiet loud fast slow quick "
    "rapid gradual sudden immediate direct indirect formal "
    "informal legal illegal moral ethical rural urban foreign "
    "domestic private personal individual collective mutual "
    "shared joint sole single double multiple various numerous "
    "true false right wrong lending reference".split())
PREDICATE_ADJ_EARLY = set(
    "ill sick busy alike inconvenient counterproductive adequate "
    "good warm severe modest wide complex hot accurate cold ready "
    "able unable likely willing available certain sure aware "
    "capable responsible suitable appropriate relevant similar "
    "different equal fair unfair legal illegal moral ethical true "
    "false right wrong safe unsafe healthy unhealthy affordable "
    "accessible reliable realistic attractive expensive effective "
    "efficient practical useful valuable significant substantial "
    "considerable serious strong weak large small big high low "
    "long short narrow broad deep shallow heavy light dark bright "
    "clean dirty rich poor happy sad quiet loud fast slow quick "
    "rapid gradual sudden immediate direct indirect formal "
    "informal rural urban foreign domestic private personal "
    "individual collective mutual shared joint sole single double "
    "multiple various numerous young old new early late recent "
    "current future past present modern traditional ancient "
    "contemporary common ordinary regular normal typical special "
    "particular specific total whole entire complete empty open "
    "closed free clear essential important necessary possible "
    "difficult easy hard motivated curious comfortable secure "
    "stable independent informed prepared".split())
BOUNDARY_NEXT = set(
    "and or but because while when where which who although if "
    "so yet without rather instead than whereas unless until "
    "since once before after".split())


def cue_tokens(cue):
    return [t.lower() for t in WORD_RE.findall(cue)]


def _en_tokens(en):
    return [(m.group(0), m.start(), m.end())
            for m in TOKEN_RE.finditer(en)]


def _cue_span(en, cue):
    idx = en.lower().find(cue.lower())
    if idx < 0:
        return None
    toks = _en_tokens(en)
    start = next(i for i, (t, s, e) in enumerate(toks)
                 if e > idx)
    end = max(i for i, (t, s, e) in enumerate(toks)
              if s < idx + len(cue))
    return toks, start, end


def cue_defect25(en, cue):
    """Return defect kind or None.  Grammatical completeness."""
    toks = cue_tokens(cue)
    if not toks:
        return "empty"
    span = _cue_span(en, cue)
    if span is None:
        return "not_in_en"
    etoks, start, end = span
    nxt = etoks[end + 1][0].lower() if end + 1 < len(etoks) else ""
    nxt2 = etoks[end + 2][0].lower() if end + 2 < len(etoks) else ""
    prev = etoks[start - 1][0].lower() if start > 0 else ""
    has_next = bool(nxt) and nxt not in ".,;:!?%)"
    last = toks[-1]
    # help-cue severed from its modal (agreement/modal cut)
    if toks[0] == "help" and prev in MODALS:
        return "help_modal_severed"
    if last in END_SUB and has_next:
        return "end_subordinator"
    if last in END_FUNCTION and has_next:
        if last in ("of", "for", "to", "from", "with", "by", "at",
                    "on", "in", "into", "through", "without",
                    "within", "between", "among", "against",
                    "towards", "toward", "upon", "per", "via",
                    "as", "than", "over", "under", "about", "after",
                    "before", "during", "despite", "unlike", "near",
                    "beyond", "behind", "beside", "besides",
                    "across", "along", "around", "inside", "onto",
                    "outside") and nxt in BOUNDARY_NEXT and any(
                    x in ("whether", "how", "where", "when", "why",
                          "what", "which", "who", "whom")
                    for x in toks):
            pass  # stranded preposition: 'where ... came from'
        else:
            return "end_function"
    if last == "outside" and has_next and nxt in (
            "the", "a", "an", "this", "that", "these", "those",
            "my", "your", "his", "her", "its", "our", "their"):
        return "end_function"
    if last == "behind" and has_next and nxt in (
            "in", "on", "at", "the", "a", "an", "this", "that",
            "these", "those", "my", "your", "his", "her", "its",
            "our", "their"):
        return "end_function"
    # subordinator clause: verb / complement present?
    for i, t in enumerate(toks):
        if t == "that" and i + 1 < len(toks) and toks[i + 1] not in (
                "it", "they", "he", "she", "we", "you", "i", "there",
                "this", "these", "those") and (
                i == 0 or toks[i - 1] in (
                    "to", "on", "in", "at", "for", "with", "from",
                    "by", "through", "during", "without", "over",
                    "under", "about", "after", "before", "into",
                    "against", "between", "among", "towards",
                    "toward", "upon", "per", "via", "as", "than",
                    "and", "or", "but", "so", "yet",
                    "make", "makes", "made", "keep", "keeps",
                    "leave", "leaves", "find", "finds", "consider",
                    "considers", "render", "renders", "get", "gets",
                    "turn", "turns", "grow", "grows", "become",
                    "becomes", "remain", "remains", "seem", "seems",
                    "feel", "feels", "look", "looks", "sound",
                    "sounds", "prove", "proves", "help", "helps",
                    "let", "lets", "allow", "allows", "enable",
                    "enables", "force", "forces", "require",
                    "requires", "encourage", "encourages", "teach",
                    "teaches", "tell", "tells", "show", "shows",
                    "give", "gives", "prompt", "prompts", "cause",
                    "causes", "lead", "leads", "push", "pushes",
                    "pull", "pulls", "drive", "drives", "bring",
                    "brings", "take", "takes", "remove", "removes",
                    "replace", "replaces", "avoid", "avoids",
                    "prevent", "prevents", "protect", "protects",
                    "support", "supports", "provide", "provides",
                    "offer", "offers", "create", "creates",
                    "produce", "produces", "affect", "affects",
                    "influence", "influences", "shape", "shapes",
                    "form", "forms", "displace", "displaces",
                    "impose", "imposes", "accept", "accepts",
                    "reject", "rejects", "refuse", "refuses",
                    "select", "selects", "maintain", "maintains",
                    "introduce", "introduces", "establish",
                    "establishes", "enhance", "enhances",
                    "strengthen", "strengthens", "weaken",
                    "weakens", "damage", "damages", "limit",
                    "limits", "restrict", "restricts", "expand",
                    "expands", "extend", "extends", "achieve",
                    "achieves", "reach", "reaches", "visit",
                    "visits", "join", "joins", "win", "wins",
                    "lose", "loses", "train", "trains", "read",
                    "reads", "write", "writes", "speak", "speaks",
                    "listen", "listens", "watch", "watches",
                    "hear", "hears", "remember", "remembers",
                    "forget", "forgets", "discover", "discovers",
                    "explain", "explains", "describe", "describes",
                    "discuss", "discusses", "compare", "compares",
                    "examine", "examines", "evaluate", "evaluates",
                    "assess", "assesses", "measure", "measures",
                    "test", "tests", "review", "reviews", "report",
                    "reports", "promote", "promotes", "design",
                    "designs", "plan", "plans", "organise",
                    "organises", "organize", "organizes",
                    "regulate", "regulates", "ban", "bans",
                    "permit", "permits", "demand", "demands",
                    "justify", "justifies", "reflect", "reflects",
                    "match", "matches", "connect", "connects",
                    "link", "links", "combine", "combines",
                    "merge", "merges", "unite", "unites", "divide",
                    "divides", "separate", "separates", "resemble",
                    "resembles", "align", "aligns", "compete",
                    "competes", "cooperate", "cooperates",
                    "interact", "interacts", "communicate",
                    "communicates", "adapt", "adapts", "adjust",
                    "adjusts", "modify", "modifies", "alter",
                    "alters", "transform", "transforms", "convert",
                    "converts", "translate", "translates",
                    "interpret", "interprets", "perceive",
                    "perceives", "observe", "observes", "notice",
                    "notices", "realise", "realises", "realize",
                    "realizes", "imagine", "imagines", "suppose",
                    "supposes", "assume", "assumes", "expect",
                    "expects", "anticipate", "anticipates",
                    "predict", "predicts", "estimate", "estimates",
                    "calculate", "calculates", "count", "counts",
                    "obtain", "obtains", "gain", "gains", "secure",
                    "secures", "guarantee", "guarantees",
                    "promise", "promises", "claim", "claims",
                    "state", "states", "note", "notes", "apply",
                    "applies", "understand", "understands",
                    "judge", "judges", "identify", "identifies",
                    "distinguish", "distinguishes", "address",
                    "addresses", "seek", "seeks", "disclose",
                    "discloses", "share", "shares", "publish",
                    "publishes", "announce", "announces",
                    "declare", "declares", "admit", "admits",
                    "confess", "confesses", "deny", "denies",
                    "confirm", "confirms", "verify", "verifies",
                    "investigate", "investigates", "explore",
                    "explores", "research", "researches", "solve",
                    "solves", "resolve", "resolves", "settle",
                    "settles", "elect", "elects", "appoint",
                    "appoints", "nominate", "nominates", "vote",
                    "votes", "campaign", "campaigns", "protest",
                    "protests", "march", "marches", "strike",
                    "strikes", "boycott", "boycotts", "lobby",
                    "lobbies", "petition", "petitions", "dislike",
                    "dislikes", "see", "sees", "feel", "feels",
                    "watch", "watches", "find", "finds", "build",
                    "builds", "increase", "increases", "decrease",
                    "decreases", "raise", "raises", "lower",
                    "lowers", "reduce", "reduces", "improve",
                    "improves", "develop", "develops", "arrange",
                    "arranges", "prepare", "prepares", "outlive",
                    "outlives", "offend", "offends", "fund",
                    "funds", "schedule", "schedules", "restore",
                    "restores", "collect", "collects", "gather",
                    "gathers", "store", "stores", "hold", "holds",
                    "carry", "carries", "send", "sends", "deliver",
                    "delivers", "transport", "transports", "ship",
                    "ships", "import", "imports", "export",
                    "exports", "manufacture", "manufactures",
                    "construct", "constructs", "absorb", "absorbs",
                    "lack", "lacks", "determine", "determines",
                    "govern", "governs", "rule", "rules", "serve",
                    "serves", "face", "faces", "suffer", "suffers",
                    "experience", "experiences", "undergo",
                    "undergoes", "earn", "earns", "attain",
                    "attains", "ensure", "ensures", "point",
                    "points", "refer", "refers", "relate",
                    "relates", "belong", "belongs", "consist",
                    "consists", "comprise", "comprises", "contain",
                    "contains", "involve", "involves", "entail",
                    "entails", "imply", "implies", "deserve",
                    "deserves", "merit", "merits", "warrant",
                    "warrants", "account", "accounts", "constitute",
                    "constitutes", "represent", "represents",
                    "symbolise", "symbolises", "symbolize",
                    "symbolizes", "mirror", "mirrors", "suit",
                    "suits", "fit", "fits", "pertain", "pertains",
                    "associate", "associates", "split", "splits",
                    "vary", "varies", "differ", "differs",
                    "correspond", "corresponds", "conflict",
                    "conflicts", "clash", "clashes", "collaborate",
                    "collaborates", "respond", "responds", "react",
                    "reacts", "forecast", "forecasts", "total",
                    "totals", "average", "averages", "fluctuate",
                    "fluctuates", "stabilise", "stabilises",
                    "stabilize", "stabilizes", "decline", "declines",
                    "plunge", "plunges", "soar", "soars", "surge",
                    "surges", "slide", "slides", "drop", "drops",
                    "shrink", "shrinks", "vanish", "vanishes",
                    "emerge", "emerges", "stay", "stays", "last",
                    "lasts", "end", "ends", "open", "opens",
                    "close", "closes", "enter", "enters", "exit",
                    "exits", "cross", "crosses", "depart",
                    "departs", "move", "moves", "drive", "drives",
                    "ride", "rides", "fly", "flies", "sail",
                    "sails", "walk", "walks", "run", "runs",
                    "swim", "swims", "climb", "climbs", "jump",
                    "jumps", "sleep", "sleeps", "eat", "eats",
                    "drink", "drinks", "cook", "cooks", "waste",
                    "wastes", "reuse", "reuses", "recycle",
                    "recycles", "throw", "throws", "discard",
                    "discards", "sort", "sorts")):
            continue  # determiner 'that driver/decision/situation'
        if t in SUB_CLAUSE or (t in ("before", "after", "until")
                               and i + 1 < len(toks)):
            rest = toks[i + 1:]
            if not rest:
                continue
            # 'before making an appointment' / 'before exposure
            # is...' are complete PPs, not clauses: before/after/
            # until + -ing or + NP followed by main-clause verb
            if t in ("before", "after", "until"):
                if rest[0].endswith("ing"):
                    continue
                if not has_next:
                    continue
                # clause only if continuation carries the finite
                # verb of a subject inside the cue (before
                # journalists or agencies have verified) -- i.e.
                # next is and/or + NP + aux, or aux directly
                # after a plural/human subject noun
                cont = [x[0].lower() for x in etoks[end + 1:end + 6]]
                if not (nxt in ("and", "or") and
                        any(x in AUX25 for x in cont)) and \
                        nxt not in AUX25:
                    continue
                if nxt in AUX25 and rest[-1] not in (
                        "journalists", "residents", "people",
                        "children", "students", "pupils", "workers",
                        "teachers", "parents", "families", "users",
                        "customers", "patients", "visitors",
                        "officials", "agencies", "services",
                        "infrastructure", "investment", "tools",
                        "standards", "practice", "candidates",
                        "decisions", "interventions", "residents"):
                    continue
            def _is_verb(j, x):
                prevx = rest[j - 1] if j > 0 else toks[i]
                if prevx in ("the", "a", "an", "this", "that",
                             "these", "those", "my", "your", "his",
                             "her", "its", "our", "their", "same",
                             "other", "another", "each", "every",
                             "any", "some", "no", "more", "most",
                             "less", "least", "few", "several",
                             "many", "much", "all", "both", "either",
                             "neither", "first", "second", "third",
                             "last", "next", "previous", "following",
                             "main", "major", "minor", "full",
                             "free", "clear", "essential",
                             "important", "necessary", "possible",
                             "difficult", "easy", "hard", "common",
                             "ordinary", "regular", "normal",
                             "typical", "special", "particular",
                             "specific", "total", "whole", "entire",
                             "complete", "young", "old", "new",
                             "early", "late", "recent", "current",
                             "future", "past", "present", "modern",
                             "traditional", "ancient",
                             "contemporary", "neighbouring",
                             "neighboring", "wider", "greater",
                             "higher", "lower", "fewer", "better",
                             "worse", "easier", "harder", "larger",
                             "smaller", "bigger", "stronger",
                             "weaker") or prevx.endswith(
                                 _r23.ADJ_SUFFIX):
                    return False
                if x in VERB_FORMS25 or x in AUX25:
                    return True
                # unknown finite verb: -s/-ed after subject, or
                # base verb after plural subject at cue end
                if x.endswith(("s", "ed")) and prevx[0].isalpha() \
                        and prevx not in END_FUNCTION and prevx not in (
                        "whether", "how", "where", "when", "why",
                        "what", "which", "who", "whom", "that",
                        "before", "after", "until", "because",
                        "although", "though", "while", "if",
                        "unless", "since", "as", "than", "and",
                        "or", "but", "so", "yet", "on", "in", "at",
                        "for", "with", "from", "by", "through",
                        "during", "without", "over", "under",
                        "about", "into", "against", "between",
                        "among", "towards", "toward", "upon",
                        "per", "via", "of", "to"):
                    return True
                if j == len(rest) - 1 and prevx.endswith("s") \
                        and x[0].isalpha() and x not in END_FUNCTION \
                        and x not in BOUNDARY_NEXT:
                    return True
                return False
            verbs = [j for j, x in enumerate(rest)
                     if _is_verb(j, x)]
            if not verbs:
                if has_next:
                    return "sub_clause_no_verb"
                if nxt in (",", ";"):
                    cont = [x[0].lower()
                            for x in etoks[end + 1:end + 14]]
                    if any(x in AUX25 or x in MODALS
                           for x in cont):
                        return "sub_clause_no_verb"
                continue
            # last finite verb in the clause
            finite = [j for j in verbs
                      if rest[j] in AUX25 or rest[j].endswith(
                          ("s", "ed")) or (
                          j > 0 and rest[j - 1].endswith("s")
                          and rest[j] in VERB_FORMS25) or rest[j] in (
                          "felt", "grew", "became", "thought",
                          "brought", "took", "gave", "made", "found",
                          "left", "kept", "held", "stood", "sat",
                          "went", "came", "saw", "knew", "had", "did",
                          "said", "got", "chose", "wrote", "spoke",
                          "broke", "forgot", "understood", "began",
                          "threw", "sold", "told", "heard", "meant",
                          "led", "paid", "sent", "built", "spent",
                          "won", "lost", "met", "ran", "fell", "rose",
                          "drew", "wore", "ate", "drank", "drove",
                          "rode", "flew", "swam", "taught", "caught",
                          "bought", "sought", "fought")]
            if finite:
                j = finite[-1]
                after = rest[j + 1:]
                verb = rest[j]
                if verb in AUX25 and not after and has_next:
                    return "sub_clause_no_complement"
                if verb in ("made", "given", "taken", "written",
                            "spoken", "broken", "forgotten",
                            "understood", "begun", "thrown", "sold",
                            "told", "heard", "meant", "led", "paid",
                            "sent", "built", "spent", "won", "lost",
                            "met", "seen", "known", "had", "done",
                            "said", "got", "chosen", "felt", "grown",
                            "become", "thought", "brought", "found",
                            "left", "kept", "held", "stood", "sat",
                            "gone", "come", "taught", "caught",
                            "bought", "sought", "fought") and after \
                        and all(x.endswith("ly") or x in (
                            "abroad", "home", "here", "there",
                            "away", "back", "out", "up", "down",
                            "off", "together", "apart", "alone",
                            "aside", "forward", "behind", "ahead",
                            "online", "overseas", "locally",
                            "nationally", "internationally",
                            "publicly", "privately", "formally",
                            "informally", "legally", "morally",
                            "ethically", "socially", "politically",
                            "economically", "culturally",
                            "historically", "geographically",
                            "environmentally", "technologically",
                            "scientifically", "medically",
                            "educationally", "professionally",
                            "personally", "individually",
                            "collectively", "mutually", "jointly",
                            "separately", "independently",
                            "directly", "indirectly", "formally",
                            "informally", "officially",
                            "unofficially", "publicly", "privately")
                            for x in after) and has_next and (
                        nxt in VERB_FORMS25 or nxt in AUX25):
                    return "sub_clause_no_verb"
                if t in ("what", "whether", "how", "where", "when",
                         "why", "which", "who", "whom") and i == 0 \
                        and not after and has_next and (
                        nxt in MODALS or nxt in AUX25):
                    return "sub_clause_no_verb"
                if verb in TRANS_END and not after and has_next \
                        and nxt not in BOUNDARY_NEXT and not (
                        t == "that" and i > 0):
                    return "sub_clause_no_object"
                if verb in FEEL_VERBS and not after and has_next \
                        and nxt in ("about", "for", "with", "like",
                                    "as", "in", "on", "at", "to"):
                    return "sub_clause_no_complement"
                if verb in ("belong", "belongs", "depend",
                            "depends", "rely", "relies", "consist",
                            "consists", "live", "lives", "stay",
                            "stays", "work", "works", "arrive",
                            "arrives", "return", "returns", "come",
                            "comes", "go", "goes", "move", "moves",
                            "lead", "leads", "result", "results",
                            "amount", "amounts", "apply", "applies",
                            "refer", "refers", "relate", "relates",
                            "connect", "connects", "link", "links",
                            "came", "went", "got", "took", "gave",
                            "made", "found", "left", "kept", "held",
                            "stood", "sat", "saw", "knew", "had",
                            "did", "said", "chose", "wrote", "spoke",
                            "broke", "forgot", "understood", "began",
                            "threw", "sold", "told", "heard", "meant",
                            "led", "paid", "sent", "built", "spent",
                            "won", "lost", "met", "ran", "fell",
                            "rose", "drew", "wore", "ate", "drank",
                            "drove", "rode", "flew", "swam", "taught",
                            "caught", "bought", "sought", "fought",
                            "brought", "thought", "felt", "grew",
                            "became") \
                        and not after and has_next and nxt in (
                            "to", "on", "in", "at", "for", "with",
                            "from", "into", "about", "against",
                            "between", "among", "over", "under",
                            "through", "during", "without"):
                    return "sub_clause_no_complement"
    if last in TRANS_END and has_next:
        prev_tok = toks[-2] if len(toks) >= 2 else ""
        noun_homograph = prev_tok in (
            "the", "a", "an", "this", "that", "these", "those",
            "my", "your", "his", "her", "its", "our", "their",
            "same", "other", "another", "each", "every", "any",
            "some", "no", "more", "most", "less", "least", "few",
            "several", "many", "much", "all", "both", "either",
            "neither", "first", "second", "third", "last", "next",
            "previous", "following", "main", "major", "minor",
            "full", "free", "clear", "essential", "important",
            "necessary", "possible", "difficult", "easy", "hard",
            "common", "ordinary", "regular", "normal", "typical",
            "special", "particular", "specific", "total", "whole",
            "entire", "complete", "young", "old", "new", "early",
            "late", "recent", "current", "future", "past",
            "present", "modern", "traditional", "ancient",
            "contemporary", "sustainable", "compulsory", "focused",
            "initial", "promotional", "member", "keystone",
            "likely", "total", "wider", "greater", "higher",
            "lower", "fewer", "better", "worse", "easier",
            "harder", "larger", "smaller", "bigger", "stronger",
            "weaker", "longer", "shorter", "older", "younger",
            "newer", "earlier", "later", "further", "farther",
            "closer", "nearer", "richer", "poorer", "safer",
            "cleaner", "dirtier", "heavier", "lighter", "darker",
            "brighter", "quieter", "louder", "faster", "slower",
            "quicker", "hotter", "colder", "warmer", "cooler") \
            or prev_tok.endswith(_r23.ADJ_SUFFIX) \
            or prev_tok.endswith(("er", "est"))
        subject_noun = last.endswith("s") and nxt in VERB_FORMS25 \
            and prev_tok not in MODALS and prev_tok not in AUX25 \
            and prev_tok not in ("to", "and", "or", "often",
                                 "always", "usually", "sometimes",
                                 "rarely", "already", "still", "just",
                                 "even", "increasingly", "generally",
                                 "then", "now", "also", "therefore",
                                 "however", "moreover", "nevertheless",
                                 "meanwhile", "consequently", "instead",
                                 "rather", "together", "alone",
                                 "frequently", "regularly", "gradually",
                                 "steadily", "likely")
        if not noun_homograph and not subject_noun and (
                nxt in ("the", "a", "an", "this", "that", "these",
                        "those", "it", "them", "him", "her", "us",
                        "me", "you", "whom", "what", "whether",
                        "how", "where", "when", "why", "which",
                        "who", "to", "more", "less", "better",
                        "worse", "easier", "harder", "available",
                        "possible", "necessary", "difficult",
                        "convenient", "enjoyable", "effective",
                        "clear", "visible", "accessible",
                        "affordable", "reliable", "realistic",
                        "attractive", "expensive", "accurate",
                        "intimidating", "relevant", "practical",
                        "viable", "sustainable", "resilient",
                        "motivated", "curious", "comfortable",
                        "safe", "secure", "stable", "independent",
                        "responsible", "aware", "informed",
                        "prepared", "ready", "able", "unable",
                        "likely", "willing", "free", "open",
                        "closed", "full", "empty")
                or (nxt[0].isalpha() and nxt not in END_FUNCTION
                    and nxt not in BOUNDARY_NEXT
                    and not nxt.endswith("ly")
                    and nxt not in ("in", "on", "at", "for", "with",
                                    "from", "by", "through",
                                    "during", "without", "over",
                                    "under", "about", "after",
                                    "before", "into", "even", "still",
                                    "just", "also", "then", "now",
                                    "already", "often", "always",
                                    "usually", "sometimes", "rarely",
                                    "generally", "frequently",
                                    "regularly", "gradually",
                                    "steadily", "increasingly",
                                    "therefore", "however", "moreover",
                                    "nevertheless", "meanwhile",
                                    "consequently", "instead",
                                    "rather", "together", "alone"))):
            return "end_transitive_verb"
    if last in FEEL_VERBS and has_next and (
            nxt in ("about", "for", "with", "like", "as", "in",
                    "on", "at", "to", "more", "less")
            or nxt in PREDICATE_ADJ_EARLY
            or nxt.endswith(("ed", "ing")) and nxt not in (
                "during", "including", "following", "regarding",
                "concerning", "considering")):
        return "feel_no_complement"
    # complement verb + object, complement cut off (last such verb)
    PREP_COMPLEMENT = {
        "into": {"push", "pushes", "pull", "pulls", "drive",
                 "drives", "turn", "turns", "convert", "converts",
                 "transform", "transforms", "translate",
                 "translates", "change", "changes", "develop",
                 "develops", "grow", "grows", "evolve", "evolves",
                 "divide", "divides", "split", "splits",
                 "separate", "separates", "break", "breaks",
                 "cut", "cuts", "force", "forces"},
        "from": {"prevent", "prevents", "stop", "stops",
                 "discourage", "discourages", "protect", "protects",
                 "save", "saves", "rescue", "rescues", "remove",
                 "removes", "separate", "separates", "distinguish",
                 "distinguishes", "differentiate", "differentiates",
                 "keep", "keeps", "leave", "leaves"},
        "for": {"make", "makes", "keep", "keeps", "leave",
                "leaves", "set", "sets", "give", "gives", "take",
                "takes", "prepare", "prepares", "train", "trains",
                "educate", "educates", "qualify", "qualifies",
                "equip", "equips", "provide", "provides", "offer",
                "offers"},
        "with": {"help", "helps", "provide", "provides", "supply",
                 "supplies", "equip", "equips", "fill", "fills",
                 "cover", "covers", "replace", "replaces",
                 "combine", "combines", "connect", "connects",
                 "link", "links", "associate", "associates",
                 "compare", "compares", "contrast", "contrasts"},
        "about": {"tell", "tells", "teach", "teaches", "show",
                  "shows", "inform", "informs", "remind",
                  "reminds", "warn", "warns", "ask", "asks"},
        "on": {"depend", "depends", "rely", "relies", "focus",
               "focuses", "concentrate", "concentrates", "insist",
               "insists", "decide", "decides", "agree", "agrees",
               "spend", "spends", "waste", "wastes", "save",
               "saves", "invest", "invests", "count", "counts",
               "plan", "plans", "build", "builds", "base",
               "bases"},
        "in": {"help", "helps", "participate", "participates",
               "engage", "engages", "invest", "invests",
               "believe", "believes", "specialise", "specialises",
               "specialize", "specializes", "result", "results",
               "lead", "leads", "end", "ends", "succeed",
               "succeeds", "fail", "fails", "show", "shows"},
        "at": {"look", "looks", "stare", "stares", "glance",
               "glances", "aim", "aims", "point", "points",
               "shoot", "shoots", "arrive", "arrives", "stay",
               "stays", "live", "lives", "work", "works",
               "study", "studies", "play", "plays"},
        "as": {"consider", "considers", "regard", "regards",
               "view", "views", "treat", "treats", "describe",
               "describes", "define", "defines", "recognise",
               "recognises", "recognize", "recognizes", "see",
               "sees", "know", "knows", "accept", "accepts",
               "reject", "rejects", "classify", "classifies",
               "categorise", "categorises", "characterise",
               "characterises", "portray", "portrays", "depict",
               "depicts", "present", "presents", "represent",
               "represents", "show", "shows", "tell", "tells"},
        "without": {"leave", "leaves", "keep", "keeps", "make",
                    "makes", "take", "takes", "get", "gets",
                    "find", "finds"},
        "against": {"protect", "protects", "warn", "warns",
                    "insure", "insures", "guard", "guards",
                    "discriminate", "discriminates", "argue",
                    "argues", "vote", "votes", "campaign",
                    "campaigns", "fight", "fights", "compete",
                    "competes", "struggle", "struggles"},
        "between": {"distinguish", "distinguishes", "differentiate",
                    "differentiates", "divide", "divides",
                    "share", "shares", "split", "splits",
                    "choose", "chooses", "decide", "decides",
                    "compare", "compares", "contrast", "contrasts"},
        "among": {"share", "shares", "divide", "divides",
                  "distribute", "distributes", "spread", "spreads"},
        "over": {"control", "controls", "influence", "influences",
                 "power", "powers", "authority", "authorities",
                 "advantage", "advantages", "disadvantage",
                 "disadvantages", "concern", "concerns", "worry",
                 "worries", "debate", "debates", "argument",
                 "arguments", "dispute", "disputes", "conflict",
                 "conflicts", "fight", "fights", "battle",
                 "battles", "war", "wars", "competition",
                 "competitions", "race", "races", "contest",
                 "contests", "election", "elections", "vote",
                 "votes", "referendum", "referendums", "survey",
                 "surveys", "poll", "polls", "study", "studies",
                 "research", "investigation", "investigations",
                 "inquiry", "inquiries", "trial", "trials",
                 "hearing", "hearings", "meeting", "meetings",
                 "conference", "conferences", "summit", "summits",
                 "negotiation", "negotiations", "discussion",
                 "discussions", "conversation", "conversations",
                 "talk", "talks", "speech", "speeches", "lecture",
                 "lectures", "presentation", "presentations",
                 "report", "reports", "article", "articles",
                 "story", "stories", "news", "information",
                 "data", "evidence", "proof", "sign", "signs",
                 "result", "results", "consequence",
                 "consequences", "cause", "causes", "source",
                 "sources", "lack", "absence", "presence",
                 "level", "levels", "rate", "rates", "number",
                 "numbers", "amount", "amounts", "range",
                 "ranges", "variety", "type", "types", "kind",
                 "kinds", "form", "forms", "part", "parts",
                 "piece", "pieces", "group", "groups", "set",
                 "sets", "series", "list", "lists", "edition",
                 "editions", "check", "checks", "claim", "claims",
                 "idea", "ideas", "fact", "facts", "belief",
                 "beliefs", "hope", "hopes", "fear", "fears",
                 "desire", "wish", "intention", "intentions",
                 "plan", "plans", "aim", "aims", "goal", "goals",
                 "purpose", "purposes", "capacity", "capacities",
                 "potential", "habit", "habits", "support",
                 "help", "protection", "guidance", "advice",
                 "feedback", "knowledge", "experience",
                 "training", "skills", "skill"},
        "under": {"control", "controls", "influence", "influences",
                  "power", "powers", "authority", "authorities",
                  "pressure", "pressures", "stress", "strain",
                  "strain", "tension", "tensions", "threat",
                  "threats", "attack", "attacks", "fire", "siege",
                  "review", "reviews", "investigation",
                  "investigations", "inquiry", "inquiries",
                  "scrutiny", "surveillance", "observation",
                  "observations", "supervision", "guidance",
                  "direction", "directions", "leadership",
                  "management", "administration", "government",
                  "governments", "rule", "rules", "law", "laws",
                  "policy", "policies", "system", "systems",
                  "process", "processes", "method", "methods",
                  "approach", "approaches", "strategy",
                  "strategies", "solution", "solutions", "answer",
                  "answers", "response", "responses", "reaction",
                  "reactions", "attitude", "attitudes", "opinion",
                  "opinions", "argument", "arguments", "case",
                  "cases", "example", "examples", "instance",
                  "instances", "situation", "situations",
                  "condition", "conditions", "circumstance",
                  "circumstances", "factor", "factors", "aspect",
                  "aspects", "feature", "features",
                  "characteristic", "characteristics", "quality",
                  "qualities", "property", "properties",
                  "function", "functions", "meaning", "meanings",
                  "definition", "definitions", "concept",
                  "concepts", "notion", "notions", "principle",
                  "principles", "standard", "standards",
                  "criterion", "criteria", "measure", "measures",
                  "indicator", "indicators", "symbol", "symbols",
                  "image", "images", "picture", "pictures",
                  "story", "stories", "account", "accounts",
                  "report", "reports", "study", "studies",
                  "research", "survey", "surveys", "experiment",
                  "experiments", "test", "tests", "trial",
                  "trials", "programme", "programmes", "project",
                  "projects", "scheme", "schemes", "initiative",
                  "initiatives", "campaign", "campaigns",
                  "movement", "movements", "trend", "trends",
                  "pattern", "patterns", "shift", "shifts",
                  "change", "changes", "development",
                  "developments", "growth", "decline", "declines",
                  "increase", "increases", "decrease", "decreases",
                  "rise", "rises", "fall", "falls", "loss",
                  "losses", "gain", "gains", "profit", "profits",
                  "income", "incomes", "revenue", "revenues",
                  "spending", "expenditure", "expenditures",
                  "investment", "investments", "funding", "budget",
                  "budgets", "resource", "resources", "material",
                  "materials", "equipment", "technology",
                  "technologies", "information", "knowledge",
                  "skill", "skills", "experience", "experiences",
                  "training", "education", "schooling", "learning",
                  "teaching", "instruction", "guidance", "advice",
                  "feedback", "supervision", "support",
                  "assistance", "aid", "help", "care", "treatment",
                  "treatments", "therapy", "therapies", "medicine",
                  "medicines", "drug", "drugs", "vaccine",
                  "vaccines", "surgery", "surgeries", "operation",
                  "operations", "procedure", "procedures",
                  "technique", "techniques", "tool", "tools",
                  "device", "devices", "machine", "machines",
                  "vehicle", "vehicles", "building", "buildings",
                  "facility", "facilities", "service", "services",
                  "product", "products", "goods", "item", "items",
                  "object", "objects", "thing", "things", "stuff",
                  "substance", "substances", "chemical",
                  "chemicals", "energy", "energies", "power",
                  "powers", "force", "forces", "strength",
                  "strengths", "weakness", "weaknesses",
                  "advantage", "advantages", "disadvantage",
                  "disadvantages", "benefit", "benefits", "harm",
                  "harms", "damage", "damages", "injury",
                  "injuries", "illness", "illnesses", "disease",
                  "diseases", "disorder", "disorders", "symptom",
                  "symptoms", "effect", "effects", "impact",
                  "impacts", "influence", "influences",
                  "consequence", "consequences", "outcome",
                  "outcomes", "result", "results"},
        "towards": {"move", "moves", "work", "works", "head",
                    "heads", "go", "goes", "come", "comes",
                    "walk", "walks", "run", "runs", "drive",
                    "drives", "travel", "travels", "journey",
                    "journeys", "progress", "progresses",
                    "advance", "advances", "develop", "develops",
                    "grow", "grows", "evolve", "evolves",
                    "change", "changes", "shift", "shifts",
                    "turn", "turns", "lean", "leans", "tend",
                    "tends", "incline", "inclines", "gravitate",
                    "gravitates", "drift", "drifts", "slide",
                    "slides", "slip", "slips", "fall", "falls",
                    "rise", "rises", "climb", "climbs", "descend",
                    "descends", "ascend", "ascends", "sink",
                    "sinks", "soar", "soars", "plunge", "plunges",
                    "surge", "surges", "fluctuate", "fluctuates",
                    "stabilise", "stabilises", "stabilize",
                    "stabilizes", "decline", "declines", "increase",
                    "increases", "decrease", "decreases", "expand",
                    "expands", "extend", "extends", "spread",
                    "spreads", "shrink", "shrinks", "vanish",
                    "vanishes", "emerge", "emerges", "remain",
                    "remains", "stay", "stays", "last", "lasts",
                    "end", "ends", "open", "opens", "close",
                    "closes", "enter", "enters", "exit", "exits",
                    "cross", "crosses", "depart", "departs",
                    "move", "moves", "drive", "drives", "ride",
                    "rides", "fly", "flies", "sail", "sails",
                    "walk", "walks", "run", "runs", "swim", "swims",
                    "climb", "climbs", "jump", "jumps", "sleep",
                    "sleeps", "eat", "eats", "drink", "drinks",
                    "cook", "cooks", "waste", "wastes", "reuse",
                    "reuses", "recycle", "recycles", "throw",
                    "throws", "discard", "discards", "sort",
                    "sorts", "collect", "collects", "gather",
                    "gathers", "store", "stores", "hold", "holds",
                    "carry", "carries", "bring", "brings", "send",
                    "sends", "receive", "receives", "deliver",
                    "delivers", "transport", "transports", "ship",
                    "ships", "import", "imports", "export",
                    "exports", "manufacture", "manufactures",
                    "construct", "constructs", "prepare",
                    "prepares", "absorb", "absorbs", "lack",
                    "lacks", "shape", "shapes", "determine",
                    "determines", "govern", "governs", "rule",
                    "rules", "serve", "serves", "act", "acts",
                    "behave", "behaves", "perform", "performs",
                    "function", "functions", "operate", "operates",
                    "run", "runs", "manage", "manages", "handle",
                    "handles", "deal", "deals", "cope", "copes",
                    "face", "faces", "suffer", "suffers", "enjoy",
                    "enjoys", "experience", "experiences",
                    "undergo", "undergoes", "receive", "receives",
                    "obtain", "obtains", "gain", "gains", "earn",
                    "earns", "achieve", "achieves", "attain",
                    "attains", "secure", "secures", "ensure",
                    "ensures", "guarantee", "guarantees", "promise",
                    "promises", "claim", "claims", "state",
                    "states", "note", "notes", "point", "points",
                    "refer", "refers", "relate", "relates", "apply",
                    "applies", "belong", "belongs", "consist",
                    "consists", "comprise", "comprises", "contain",
                    "contains", "involve", "involves", "entail",
                    "entails", "imply", "implies", "involve",
                    "involves", "require", "requires", "demand",
                    "demands", "deserve", "deserves", "merit",
                    "merits", "warrant", "warrants", "justify",
                    "justifies", "explain", "explains", "account",
                    "accounts", "comprise", "comprises",
                    "constitute", "constitutes", "form", "forms",
                    "make", "makes", "represent", "represents",
                    "symbolise", "symbolises", "symbolize",
                    "symbolizes", "reflect", "reflects", "mirror",
                    "mirrors", "match", "matches", "suit", "suits",
                    "fit", "fits", "belong", "belongs", "pertain",
                    "pertains", "relate", "relates", "connect",
                    "connects", "link", "links", "associate",
                    "associates", "combine", "combines", "merge",
                    "merges", "unite", "unites", "divide",
                    "divides", "separate", "separates", "split",
                    "splits", "distinguish", "distinguishes",
                    "differentiate", "differentiates", "vary",
                    "varies", "differ", "differs", "resemble",
                    "resembles", "correspond", "corresponds",
                    "align", "aligns", "conflict", "conflicts",
                    "clash", "clashes", "compete", "competes",
                    "cooperate", "cooperates", "collaborate",
                    "collaborates", "interact", "interacts",
                    "communicate", "communicates", "respond",
                    "responds", "react", "reacts", "adapt",
                    "adapts", "adjust", "adjusts", "modify",
                    "modifies", "alter", "alters", "transform",
                    "transforms", "convert", "converts",
                    "translate", "translates", "interpret",
                    "interprets", "perceive", "perceives",
                    "observe", "observes", "notice", "notices",
                    "recognise", "recognises", "realize",
                    "realizes", "realise", "realises", "imagine",
                    "imagines", "suppose", "supposes", "assume",
                    "assumes", "expect", "expects", "anticipate",
                    "anticipates", "predict", "predicts",
                    "forecast", "forecasts", "estimate",
                    "estimates", "calculate", "calculates",
                    "count", "counts", "amount", "amounts",
                    "total", "totals", "average", "averages",
                    "range", "ranges", "vary", "varies",
                    "fluctuate", "fluctuates", "stabilise",
                    "stabilises", "stabilize", "stabilizes",
                    "decline", "declines", "plunge", "plunges",
                    "soar", "soars", "surge", "surges", "climb",
                    "climbs", "slide", "slides", "drop", "drops",
                    "fall", "falls", "rise", "rises", "increase",
                    "increases", "decrease", "decreases", "grow",
                    "grows", "shrink", "shrinks", "expand",
                    "expands", "extend", "extends", "spread",
                    "spreads", "shrink", "shrinks", "vanish",
                    "vanishes", "emerge", "emerges", "remain",
                    "remains", "stay", "stays", "last", "lasts",
                    "end", "ends", "open", "opens", "close",
                    "closes", "enter", "enters", "exit", "exits",
                    "cross", "crosses", "depart", "departs"},
        "toward": {"move", "moves", "work", "works", "head",
                   "heads", "go", "goes", "come", "comes", "walk",
                   "walks", "run", "runs", "drive", "drives",
                   "travel", "travels", "journey", "journeys",
                   "progress", "progresses", "advance", "advances",
                   "develop", "develops", "grow", "grows",
                   "evolve", "evolves", "change", "changes",
                   "shift", "shifts", "turn", "turns", "lean",
                   "leans", "tend", "tends", "incline", "inclines",
                   "gravitate", "gravitates", "drift", "drifts",
                   "slide", "slides", "slip", "slips", "fall",
                   "falls", "rise", "rises", "climb", "climbs",
                   "descend", "descends", "ascend", "ascends",
                   "sink", "sinks", "soar", "soars", "plunge",
                   "plunges", "surge", "surges", "fluctuate",
                   "fluctuates", "stabilise", "stabilises",
                   "stabilize", "stabilizes", "decline", "declines",
                   "increase", "increases", "decrease",
                   "decreases", "expand", "expands", "extend",
                   "extends", "spread", "spreads", "shrink",
                   "shrinks", "vanish", "vanishes", "emerge",
                   "emerges", "remain", "remains", "stay", "stays",
                   "last", "lasts", "end", "ends", "open", "opens",
                   "close", "closes", "enter", "enters", "exit",
                   "exits", "cross", "crosses", "depart",
                   "departs"},
    }
    for i in range(len(toks) - 1, -1, -1):
        t = toks[i]
        if t not in COMPLEMENT_VERBS or i + 1 >= len(toks):
            continue
        obj = toks[i + 1:]
        def _obj_verb(k, x):
            prevx = obj[k - 1] if k > 0 else t
            if prevx in ("the", "a", "an", "this", "that",
                         "these", "those", "my", "your", "his",
                         "her", "its", "our", "their", "same",
                         "other", "another", "each", "every",
                         "any", "some", "no", "more", "most",
                         "less", "least", "few", "several", "many",
                         "much", "all", "both", "either", "neither",
                         "first", "second", "third", "last", "next",
                         "previous", "following", "main", "major",
                         "minor", "full", "free", "clear",
                         "essential", "important", "necessary",
                         "possible", "difficult", "easy", "hard",
                         "common", "ordinary", "regular", "normal",
                         "typical", "special", "particular",
                         "specific", "total", "whole", "entire",
                         "complete", "young", "old", "new", "early",
                         "late", "recent", "current", "future",
                         "past", "present", "modern", "traditional",
                         "ancient", "contemporary", "neighbouring",
                         "neighboring", "wider", "greater", "higher",
                         "lower", "fewer", "better", "worse",
                         "easier", "harder", "larger", "smaller",
                         "bigger", "stronger", "weaker") or \
                    prevx.endswith(_r23.ADJ_SUFFIX):
                return False
            return x in VERB_FORMS25 or x in AUX25
        if any(_obj_verb(k, x) for k, x in enumerate(obj)):
            continue
        if any(x in ("together", "apart", "alone", "aside",
                     "back", "up", "out", "off", "down", "away",
                     "forward", "behind", "ahead", "to", "into",
                     "as", "for", "without", "from", "against",
                     "about", "on", "in", "at", "with", "by",
                     "through") for x in obj):
            continue
        if not has_next:
            continue
        if nxt == "to" and nxt2 in VERB_FORMS25:
            return "complement_cut"
        if nxt in VERB_FORMS25 and t in (
                "help", "helps", "make", "makes", "let", "lets"):
            return "complement_cut"
        if nxt in PREDICATE_ADJ_EARLY or nxt in (
                "more", "less", "better", "worse", "easier",
                "harder"):
            return "complement_cut"
        if nxt in PREP_COMPLEMENT and t in PREP_COMPLEMENT[nxt]:
            return "complement_cut"
        if nxt in ("and", "or") and t in (
                "make", "makes", "keep", "keeps", "leave",
                "leaves", "find", "finds", "consider",
                "considers", "render", "renders"):
            cont = [x[0].lower() for x in etoks[end + 1:end + 7]]
            if any(x in ("practical", "possible", "necessary",
                         "available", "accessible", "viable",
                         "sustainable", "resilient", "effective",
                         "easier", "harder", "better", "worse",
                         "more", "less") for x in cont):
                return "complement_cut"
        break
    # complement noun + preposition / that cut off
    if last in COMPLEMENT_NOUN_PREPS and has_next and \
            nxt in COMPLEMENT_NOUN_PREPS[last]:
        return "complement_noun_cut"
    # attributive modifier cut from head noun
    if has_next and nxt[0].isalpha() and nxt not in END_FUNCTION \
            and nxt not in BOUNDARY_NEXT and nxt not in AUX25 \
            and nxt not in MODALS and not nxt.endswith("ly") \
            and nxt not in ("even", "still", "just", "also",
                            "then", "now", "already", "often",
                            "always", "usually", "sometimes",
                            "rarely", "generally", "frequently",
                            "regularly", "gradually", "steadily",
                            "increasingly", "therefore", "however",
                            "moreover", "nevertheless", "meanwhile",
                            "consequently", "instead", "rather",
                            "together", "alone", "depends",
                            "depend", "relies", "rely", "belongs",
                            "belong", "consists", "consist",
                            "lives", "live", "stays", "stay",
                            "works", "work", "arrives", "arrive",
                            "returns", "return", "comes", "come",
                            "goes", "go", "moves", "move", "leads",
                            "lead", "results", "result", "amounts",
                            "amount", "applies", "apply", "refers",
                            "refer", "relates", "relate", "connects",
                            "connect", "links", "link", "grows",
                            "grow", "becomes", "become", "remains",
                            "remain", "seems", "seem", "feels",
                            "feel", "looks", "look", "sounds",
                            "sound", "proves", "prove", "turns",
                            "turn", "gets", "get", "keeps", "keep",
                            "leaves", "leave", "finds", "find",
                            "considers", "consider", "renders",
                            "render", "makes", "make", "helps",
                            "help", "lets", "let", "allows", "allow",
                            "enables", "enable", "forces", "force",
                            "requires", "require", "encourages",
                            "encourage", "teaches", "teach", "tells",
                            "tell", "shows", "show", "gives", "give",
                            "prompts", "prompt", "causes", "cause",
                            "pushes", "push", "pulls", "pull",
                            "drives", "drive", "brings", "bring",
                            "takes", "take"):
        prev_tok = toks[-2] if len(toks) >= 2 else ""
        if last in MODIFIER_END and prev_tok in TRANS_END:
            return "attributive_cut"
        if last in ("school", "core", "public", "private",
                    "local", "national", "international",
                    "global", "social", "political", "economic",
                    "cultural", "historical", "geographical",
                    "environmental", "technological",
                    "scientific", "medical", "educational",
                    "professional", "personal", "individual",
                    "collective", "mutual", "shared", "joint",
                    "sole", "single", "double", "multiple",
                    "various", "numerous", "young", "old", "new",
                    "early", "late", "recent", "current", "future",
                    "past", "present", "modern", "traditional",
                    "ancient", "contemporary", "common",
                    "ordinary", "regular", "normal", "typical",
                    "special", "particular", "specific", "total",
                    "whole", "entire", "complete", "empty", "open",
                    "closed", "free", "clear", "essential",
                    "important", "necessary", "possible",
                    "difficult", "easy", "hard", "main", "major",
                    "minor", "full", "large", "small", "big",
                    "high", "low", "long", "short", "wide",
                    "narrow", "broad", "deep", "shallow", "heavy",
                    "light", "dark", "bright", "clean", "dirty",
                    "rich", "poor", "happy", "sad", "busy",
                    "quiet", "loud", "fast", "slow", "quick",
                    "rapid", "gradual", "sudden", "immediate",
                    "direct", "indirect", "formal", "informal",
                    "legal", "illegal", "moral", "ethical",
                    "rural", "urban", "foreign", "domestic",
                    "online", "offline", "digital", "physical",
                    "mental", "emotional", "financial",
                    "commercial", "industrial", "agricultural",
                    "military", "civil", "criminal", "religious",
                    "spiritual", "intellectual", "academic",
                    "vocational", "technical", "practical",
                    "theoretical", "abstract", "concrete",
                    "general", "specific", "particular",
                    "certain", "sure", "aware", "capable",
                    "responsible", "suitable", "appropriate",
                    "relevant", "similar", "different", "equal",
                    "fair", "unfair", "true", "false", "right",
                    "wrong", "safe", "unsafe", "healthy",
                    "unhealthy", "affordable", "available",
                    "accessible", "reliable", "realistic",
                    "attractive", "expensive", "accurate",
                    "effective", "efficient", "useful",
                    "valuable", "significant", "substantial",
                    "considerable", "serious", "severe", "strong",
                    "weak") and prev_tok.endswith("ing"):
            return "attributive_cut"
    # round-23 dangling detector (prep/comparative/participle...)
    kind23 = _r23.cue_defect(en, cue)
    if kind23 and kind23 != "not_in_en":
        if kind23 == "end_verb" and not has_next:
            return None
        return f"r23_{kind23}"
    return None


def repair_cue25(en, cue):
    kind = cue_defect25(en, cue)
    if kind is None:
        return cue, None
    span = _cue_span(en, cue)
    if span is None:
        return cue, None
    etoks, start, end = span
    if kind == "help_modal_severed":
        # prepend modal, then re-check for further severing
        new = etoks[start - 1][0] + " " + cue
        newer, kind2 = repair_cue25(en, new)
        return newer, kind + ("+" + kind2 if kind2 else "")
    # extend rightwards to minimal complete fragment
    cur_end = end
    added = 0
    best = None
    while added < 16 and cur_end + 1 < len(etoks):
        nxt_tok = etoks[cur_end + 1][0]
        if nxt_tok in ".;:!?%)":
            break
        cur_end += 1
        added += 1
        cand = en[etoks[start][1]:etoks[cur_end][2]].strip()
        if cue_defect25(en, cand) is None:
            # do not stop on a headless NP / modifier / quantifier
            ct = cue_tokens(cand)
            following = etoks[cur_end + 1][0].lower() \
                if cur_end + 1 < len(etoks) else ""
            if ct and following and following[0].isalpha() \
                    and following not in BOUNDARY_NEXT \
                    and following not in END_FUNCTION \
                    and following not in (
                        "even", "still", "just", "also", "already",
                        "often", "always", "usually", "sometimes",
                        "rarely", "generally", "frequently",
                        "regularly", "gradually", "steadily",
                        "increasingly", "therefore", "however",
                        "moreover", "nevertheless", "meanwhile",
                        "consequently", "instead", "rather",
                        "together", "alone", "then", "now") and (
                    ct[-1] in MODIFIER_END
                    or ct[-1] in PREDICATE_ADJ_EARLY
                    or ct[-1].endswith(_r23.ADJ_SUFFIX)
                    or ct[-1].endswith(("ing", "ed", "ly", "'s",
                                        "’s"))
                    or ct[-1] in ("exactly", "precisely", "clearly",
                                  "still", "even", "just", "also",
                                  "already", "often", "always",
                                  "usually", "sometimes", "rarely",
                                  "generally", "frequently",
                                  "regularly", "gradually",
                                  "steadily", "increasingly",
                                  "therefore", "however", "moreover",
                                  "nevertheless", "meanwhile",
                                  "consequently", "instead", "rather",
                                  "together", "alone", "shorter",
                                  "longer", "older", "younger",
                                  "newer", "earlier", "later",
                                  "further", "farther", "closer",
                                  "nearer", "richer", "poorer",
                                  "safer", "cleaner", "dirtier",
                                  "heavier", "lighter", "darker",
                                  "brighter", "quieter", "louder",
                                  "faster", "slower", "quicker",
                                  "hotter", "colder", "warmer",
                                  "cooler", "wider", "greater",
                                  "higher", "lower", "fewer",
                                  "better", "worse", "easier",
                                  "harder", "larger", "smaller",
                                  "bigger", "stronger", "weaker",
                                  "sports", "household", "cash",
                                  "clinical", "medical", "dental",
                                  "mental", "physical", "emotional",
                                  "financial", "commercial",
                                  "industrial", "agricultural",
                                  "military", "civil", "criminal",
                                  "religious", "spiritual",
                                  "intellectual", "academic",
                                  "vocational", "technical",
                                  "practical", "theoretical",
                                  "abstract", "concrete", "general",
                                  "specific", "particular",
                                  "certain", "sure", "aware",
                                  "capable", "responsible",
                                  "suitable", "appropriate",
                                  "relevant", "similar", "different",
                                  "equal", "fair", "unfair", "true",
                                  "false", "right", "wrong", "safe",
                                  "unsafe", "healthy", "unhealthy",
                                  "affordable", "available",
                                  "accessible", "reliable",
                                  "realistic", "attractive",
                                  "expensive", "accurate",
                                  "effective", "efficient",
                                  "useful", "valuable",
                                  "significant", "substantial",
                                  "considerable", "serious",
                                  "severe", "strong", "weak",
                                  "much", "many", "few", "several",
                                  "some", "any", "no", "each",
                                  "every", "other", "another",
                                  "same", "own", "more", "most",
                                  "less", "least", "all", "both",
                                  "either", "neither", "first",
                                  "second", "third", "last", "next",
                                  "previous", "following", "main",
                                  "major", "minor", "full", "free",
                                  "clear", "essential", "important",
                                  "necessary", "possible",
                                  "difficult", "easy", "hard",
                                  "common", "ordinary", "regular",
                                  "normal", "typical", "special",
                                  "particular", "specific", "total",
                                  "whole", "entire", "complete",
                                  "young", "old", "new", "early",
                                  "late", "recent", "current",
                                  "future", "past", "present",
                                  "modern", "traditional", "ancient",
                                  "contemporary", "food", "water",
                                  "energy", "health", "education",
                                  "information", "communication",
                                  "technology", "science", "language",
                                  "culture", "history", "geography",
                                  "mathematics", "physics",
                                  "chemistry", "biology", "economics",
                                  "politics", "society", "community",
                                  "family", "child", "children",
                                  "student", "teacher", "worker",
                                  "customer", "consumer", "business",
                                  "market", "industry", "government",
                                  "policy", "research", "development",
                                  "training", "learning", "teaching",
                                  "reading", "writing", "speaking",
                                  "listening", "thinking", "problem",
                                  "decision", "car", "bus", "train",
                                  "road", "street", "city", "town",
                                  "village", "country", "world",
                                  "home", "house", "school",
                                  "university", "college", "hospital",
                                  "office", "shop", "store", "market",
                                  "bank", "hotel", "restaurant",
                                  "park", "garden", "river", "sea",
                                  "ocean", "mountain", "forest",
                                  "field", "farm", "factory", "plant",
                                  "machine", "device", "tool",
                                  "vehicle", "building", "facility",
                                  "service", "product", "goods",
                                  "item", "object", "thing", "stuff",
                                  "material", "substance", "chemical",
                                  "power", "force", "strength",
                                  "weakness", "advantage",
                                  "disadvantage", "benefit", "harm",
                                  "damage", "injury", "illness",
                                  "disease", "condition", "disorder",
                                  "symptom", "sign", "effect",
                                  "impact", "influence",
                                  "consequence", "outcome", "result",
                                  "happy", "sad", "busy", "quiet",
                                  "loud", "fast", "slow", "quick",
                                  "rapid", "gradual", "sudden",
                                  "immediate", "direct", "indirect",
                                  "formal", "informal", "legal",
                                  "illegal", "moral", "ethical",
                                  "rural", "urban", "foreign",
                                  "domestic", "private", "personal",
                                  "individual", "collective",
                                  "mutual", "shared", "joint", "sole",
                                  "single", "double", "multiple",
                                  "various", "numerous", "true",
                                  "false", "right", "wrong", "safe",
                                  "unsafe", "healthy", "unhealthy",
                                  "affordable", "available",
                                  "accessible", "reliable",
                                  "realistic", "attractive",
                                  "expensive", "accurate",
                                  "effective", "efficient",
                                  "practical", "useful", "valuable",
                                  "significant", "substantial",
                                  "considerable", "serious", "severe",
                                  "strong", "weak", "large", "small",
                                  "big", "high", "low", "long",
                                  "short", "wide", "narrow", "broad",
                                  "deep", "shallow", "heavy", "light",
                                  "dark", "bright", "clean", "dirty",
                                  "rich", "poor")):
                best = cand
                continue
            return cand, kind
    if best is not None:
        return best, kind
    cand = en[etoks[start][1]:etoks[cur_end][2]].strip()
    if cand != cue and cue_defect25(en, cand) is None:
        return cand, kind
    return cue, None


def fix_words():
    for path, rec in records():
        en = rec["en"]
        out = []
        changed = False
        for cue in rec["words"]:
            new, kind = repair_cue25(en, cue)
            if kind and new != cue:
                counts[f"words_repaired_{kind.split('+')[0]}"] += 1
                counts["words_cues_changed"] += 1
                changed = True
                cue = new
            if cue not in out:
                out.append(cue)
            else:
                counts["words_duplicate_dropped"] += 1
                changed = True
        # drop nested duplicates created by extension
        kept = [c for c in out
                if not any(c != o and c.lower() in o.lower()
                           for o in out)]
        if kept and len(kept) < len(out):
            counts["words_nested_dropped"] += len(out) - len(kept)
            changed = True
            out = kept
        if out and out != rec["words"]:
            rec["words"] = out
            counts["words_records_changed"] += 1


# -------------------------------------------------------------- structure
PLACEHOLDER_RE = re.compile(r"\[[^\]]+\]")
FUNCTION25 = set(
    "above below beneath underneath throughout alongside soon "
    "aside else alone then again previously immediately together "
    "apart ahead behind forward backward altogether independently "
    "year-round far forth onwards onward inward outward upward "
    "downward".split())
VERB_POSITION_PREV = MODALS | AUX25 | set(
    "to and or often always usually sometimes rarely already "
    "still just even increasingly generally then now also "
    "therefore however moreover nevertheless meanwhile "
    "consequently instead rather together alone frequently "
    "regularly gradually steadily likely".split())
STRUCT_VERBS = set(
    "dominate intervenes intervene exchange exposes expose "
    "emphasise emphasises emphasize emphasizes integrate "
    "integrates submit submits evolve evolves simplify "
    "simplifies disrupt disrupts refine refines coexist coexists "
    "hesitate hesitates await awaits stall stalls shorten "
    "shortens lengthen lengthens reschedule reschedules amplify "
    "amplifies imitate imitates transmit transmits stress "
    "stresses contradict contradicts prompt prompts accommodate "
    "accommodates reopen reopens deter deters inform informs "
    "block blocks wrap wraps push pushes laugh laughs accompany "
    "accompanies undermine undermines outweigh outweighs "
    "reinforce reinforces foster fosters nurture nurtures "
    "cultivate cultivates facilitate facilitates hinder hinders "
    "hamper hampers impede impedes obstruct obstructs accelerate "
    "accelerates trigger triggers spark sparks provoke provokes "
    "generate generates yield yields judge judges master masters "
    "copy copies persist persists admire admires progress "
    "progresses destroy destroys widen widens narrow narrows "
    "register registers express expresses enjoy enjoys dislike "
    "dislikes argue argues access accesses respect respects "
    "record records scale scales approach approaches fear fears "
    "purchase purchases restore restores base bases seek seeks "
    "address addresses identify identifies distinguish "
    "distinguishes decide decides determine determines reveal "
    "reveals understand understands check checks".split())
COMPARATIVES25 = set(
    "easier harder wider narrower older younger smaller larger "
    "bigger stronger weaker faster slower broader cheaper safer "
    "clearer shorter longer stricter poorer richer healthier "
    "happier busier wealthier lonelier riskier steadier cleaner "
    "closer quieter deeper newer fairer fuller simpler greater "
    "higher lower fewer better worse further farther earlier "
    "later sooner tighter heavier lighter darker brighter "
    "cleaner dirtier busier emptier fuller thinner thicker "
    "rougher smoother sharper duller keener prouder humbler "
    "largest smallest nearest youngest oldest greatest strongest "
    "weakest fastest slowest broadest cheapest safest clearest "
    "shortest longest strictest poorest richest healthiest "
    "happiest busiest cleanest closest quietest deepest newest "
    "fairest simplest biggest easiest hardest widest narrowest "
    "best worst most least".split())
PREDICATE_ADJ = set(
    "ill sick busy alike inconvenient counterproductive adequate "
    "good warm severe modest wide complex hot accurate cold "
    "ready able unable likely willing available certain sure "
    "aware capable responsible suitable appropriate relevant "
    "similar different equal fair unfair legal illegal moral "
    "ethical true false right wrong safe unsafe healthy "
    "unhealthy affordable accessible reliable realistic "
    "attractive expensive effective efficient practical useful "
    "valuable significant substantial considerable serious "
    "strong weak large small big high low long short narrow "
    "broad deep shallow heavy light dark bright clean dirty "
    "rich poor happy sad quiet loud fast slow quick rapid "
    "gradual sudden immediate direct indirect formal informal "
    "rural urban foreign domestic private personal individual "
    "collective mutual shared joint sole single double multiple "
    "various numerous young old new early late recent current "
    "future past present modern traditional ancient contemporary "
    "common ordinary regular normal typical special particular "
    "specific total whole entire complete empty open closed "
    "free clear essential important necessary possible difficult "
    "easy hard".split())
SUBJECT_PRONOUNS25 = set(
    "someone everyone anyone somebody everybody anybody nobody "
    "one".split())
FINITE_NEXT = AUX25 | MODALS


def _align_structure(en, st):
    """Return (etoks, segments) where segments is a list of
    ('tok', en_index) retained or ('ph', label, [en_indices])."""
    etoks = _en_tokens(en)
    parts = []
    pos = 0
    for m in PLACEHOLDER_RE.finditer(st):
        if m.start() > pos:
            parts.append(("text", st[pos:m.start()]))
        parts.append(("ph", m.group(0)))
        pos = m.end()
    if pos < len(st):
        parts.append(("text", st[pos:]))
    segments = []
    i = 0
    for kind, val in parts:
        if kind == "ph":
            segments.append(["ph", val, []])
        else:
            for t in TOKEN_RE.findall(val):
                # advance EN pointer to this retained token
                while i < len(etoks) and \
                        etoks[i][0].lower() != t.lower():
                    if segments and segments[-1][0] == "ph":
                        segments[-1][2].append(i)
                    i += 1
                if i < len(etoks):
                    segments.append(["tok", i])
                    i += 1
    while i < len(etoks):
        if segments and segments[-1][0] == "ph":
            segments[-1][2].append(i)
        i += 1
    return etoks, segments


def _unmask_reason(etoks, idx, run):
    """Why masked EN token idx must be unmasked, or None."""
    tok = etoks[idx][0]
    low = tok.lower()
    prev = etoks[idx - 1][0].lower() if idx > 0 else ""
    nxt = etoks[idx + 1][0].lower() if idx + 1 < len(etoks) else ""
    if tok in ",;:":
        return "list_or_clause_comma"
    if low in ("above", "below", "beneath", "underneath",
               "throughout", "alongside"):
        return "function_prep"
    if low == "order" and prev == "in" and nxt == "to":
        return "function_phrase_in_order_to"
    if low == "soon" and prev == "as" and nxt == "as":
        return "function_phrase_as_soon_as"
    if low == "aside" and prev in ("set", "it", "them", "that",
                                   "this"):
        return "function_phrase_set_aside"
    if low == "else" and prev in ("all", "someone", "everyone",
                                  "anyone", "anything", "something",
                                  "everything", "nothing", "who",
                                  "what", "where", "when", "how"):
        return "function_else"
    if low == "far" and prev in ("how", "so", "as", "too"):
        return "function_far"
    if low == "long" and prev in ("as", "how", "so") and \
            nxt == "as":
        return "function_phrase_as_long_as"
    if low == "well" and prev in ("as", "however") and \
            nxt in ("as", "that") or \
            (low == "well" and prev == "however"):
        return "function_well"
    if low in FUNCTION25 and prev in (
            "and", "or", "it", "they", "we", "you", "he", "she",
            "them", "him", "her", "us", "me", "together", "set",
            "stand", "stands", "live", "lives", "work", "works",
            "bringing", "bring", "brings", "however", "even",
            "still", "just", "also", "then", "now", "already",
            "increasingly", "generally", "usually", "often",
            "always", "sometimes", "rarely", "therefore",
            "moreover", "nevertheless", "meanwhile",
            "consequently", "instead", "rather", "can", "could",
            "may", "might", "should", "would", "will", "must",
            "shall", "to", "is", "are", "was", "were", "be",
            "been", "being", "has", "have", "had", "do", "does",
            "did", "cannot", "not", "never", "more", "most",
            "less", "least", "very", "too", "quite", "almost",
            "nearly", "mainly", "largely", "completely", "entirely",
            "strongly", "firmly", "how", "why", "when", "where",
            "whatever", "whenever", "wherever", "otherwise",
            "thus", "hence", "finally", "firstly", "secondly",
            "thirdly", "lastly", "ever", "hardly", "scarcely",
            "barely", "merely", "simply"):
        return "function_adverb"
    if low in COMPARATIVES25:
        return "comparative"
    if low in STRUCT_VERBS:
        if low in ("access", "exchange", "respect", "record",
                   "scale", "approach", "fear", "purchase",
                   "restore", "base", "form", "shape", "cause",
                   "effect", "state", "demand", "claim", "note",
                   "plan", "report", "test", "study", "practice",
                   "support", "control", "change", "increase",
                   "decrease", "rise", "fall", "growth",
                   "decline", "loss", "gain", "profit", "income",
                   "revenue", "spending", "expenditure",
                   "investment", "funding", "budget", "resource",
                   "material", "equipment", "technology",
                   "information", "knowledge", "skill",
                   "experience", "training", "education",
                   "schooling", "learning", "teaching",
                   "instruction", "guidance", "advice",
                   "feedback", "supervision", "assistance",
                   "aid", "help", "care", "treatment", "therapy",
                   "medicine", "drug", "vaccine", "surgery",
                   "operation", "procedure", "technique", "tool",
                   "device", "machine", "vehicle", "building",
                   "facility", "service", "product", "goods",
                   "item", "object", "thing", "stuff",
                   "substance", "chemical", "energy", "power",
                   "force", "strength", "weakness", "advantage",
                   "disadvantage", "benefit", "harm", "damage",
                   "injury", "illness", "disease", "disorder",
                   "symptom", "sign", "impact", "influence",
                   "consequence", "outcome", "result") and prev in (
                   "and", "or", ",", ";", ":", "of", "for", "to",
                   "in", "on", "at", "with", "from", "by",
                   "through", "during", "without", "over",
                   "under", "about", "after", "before", "into",
                   "against", "between", "among", "towards",
                   "toward", "upon", "per", "via", "as", "than",
                   "the", "a", "an", "this", "that", "these",
                   "those", "my", "your", "his", "her", "its",
                   "our", "their", "same", "other", "another",
                   "each", "every", "any", "some", "no", "more",
                   "most", "less", "least", "few", "several",
                   "many", "much", "all", "both", "either",
                   "neither", "first", "second", "third", "last",
                   "next", "previous", "following", "main",
                   "major", "minor", "full", "free", "clear",
                   "essential", "important", "necessary",
                   "possible", "difficult", "easy", "hard",
                   "common", "ordinary", "regular", "normal",
                   "typical", "special", "particular", "specific",
                   "total", "whole", "entire", "complete",
                   "young", "old", "new", "early", "late",
                   "recent", "current", "future", "past",
                   "present", "modern", "traditional", "ancient",
                   "contemporary") and not (
                   prev in ("and", "or") and nxt not in (
                       "of", "for", "to", "in", "on", "at", "with",
                       "from", "by", "through", "during", "without",
                       "over", "under", "about", "after", "before",
                       "into", "against", "between", "among",
                       "towards", "toward", "upon", "per", "via",
                       "as", "than", ",", ";", ":", ".", "and",
                       "or", "but", "so", "yet", "when", "where",
                       "while", "because", "although", "if",
                       "unless", "since", "whether", "how", "why",
                       "what", "which", "who", "whom", "that")):
            return None
        if prev in VERB_POSITION_PREV:
            return "main_verb"
        # subject (noun/pronoun) + verb + object/complement
        if prev and prev not in ("the", "a", "an", "of", "for",
                                 "to", "in", "on", "with", "their",
                                 "its", "his", "her", "our", "your",
                                 "my", "this", "these", "those",
                                 "each", "every", "any", "some", "no",
                                 "cultural", "direct", "early",
                                 "written", "international",
                                 "that", "which", "who") and \
                nxt in ("it", "them", "him", "her", "us", "me",
                        "you", "the", "a", "an", "this", "that",
                        "these", "those", "their", "its", "his",
                        "her", "our", "your", "my", "more", "less",
                        "information", "knowledge", "skills",
                        "people", "children", "students", "pupils",
                        "workers", "users", "customers", "patients",
                        "visitors", "residents", "families",
                        "parents", "teachers", "officials",
                        "agencies", "services", "tools", "standards",
                        "practice", "candidates", "decisions",
                        "interventions", "local", "public", "social",
                        "digital", "online", "national", "global",
                        "general", "special", "particular",
                        "specific", "total", "whole", "entire",
                        "complete", "main", "major", "minor", "full",
                        "free", "clear", "essential", "important",
                        "necessary", "possible", "difficult", "easy",
                        "hard", "common", "ordinary", "regular",
                        "normal", "typical", "young", "old", "new",
                        "early", "late", "recent", "current",
                        "future", "past", "present", "modern",
                        "traditional", "ancient", "contemporary",
                        "unsafe", "safe", "healthy", "unhealthy",
                        "affordable", "available", "accessible",
                        "reliable", "realistic", "attractive",
                        "expensive", "accurate", "effective",
                        "efficient", "practical", "useful",
                        "valuable", "significant", "substantial",
                        "considerable", "serious", "severe", "strong",
                        "weak", "large", "small", "big", "high",
                        "low", "long", "short", "wide", "narrow",
                        "broad", "deep", "shallow", "heavy", "light",
                        "dark", "bright", "clean", "dirty", "rich",
                        "poor", "happy", "sad", "busy", "quiet",
                        "loud", "fast", "slow", "quick", "rapid",
                        "gradual", "sudden", "immediate", "direct",
                        "indirect", "formal", "informal", "legal",
                        "illegal", "moral", "ethical", "rural",
                        "urban", "foreign", "domestic", "private",
                        "personal", "individual", "collective",
                        "mutual", "shared", "joint", "sole", "single",
                        "double", "multiple", "various", "numerous",
                        "true", "false", "right", "wrong"):
            return "main_verb"
        if prev in ("they", "we", "you", "i", "he", "she", "it",
                    "who", "people", "children", "students",
                    "pupils", "workers", "users", "customers",
                    "patients", "visitors", "residents", "families",
                    "parents", "teachers", "officials", "agencies",
                    "services", "media", "clinics", "outlets",
                    "brands", "companies", "governments", "schools",
                    "universities", "employers", "leaders",
                    "critics", "supporters", "researchers",
                    "scientists", "experts", "authorities",
                    "organisations", "organizations", "institutions",
                    "communities", "households", "individuals",
                    "consumers", "producers", "manufacturers",
                    "retailers", "suppliers", "providers",
                    "developers", "designers", "engineers",
                    "doctors", "nurses", "lawyers", "judges",
                    "politicians", "journalists", "writers",
                    "artists", "musicians", "actors", "athletes",
                    "players", "drivers", "passengers", "travellers",
                    "tourists", "farmers", "landlords", "tenants",
                    "owners", "managers", "directors", "officers",
                    "members", "citizens", "voters", "taxpayers",
                    "homeowners", "renters", "borrowers", "lenders",
                    "investors", "shareholders", "stakeholders"):
            return "main_verb"
    if low in PREDICATE_ADJ and prev in (
            "already", "increasingly", "even", "still", "just",
            "very", "more", "most", "less", "least", "however",
            "so", "too", "quite", "rather", "almost", "nearly",
            "mainly", "largely", "completely", "entirely",
            "strongly", "firmly", "often", "always", "usually",
            "sometimes", "rarely", "generally", "frequently",
            "regularly", "gradually", "steadily") and nxt in (
            "", ".", ",", ";", ":", "and", "or", "but", "in",
            "on", "at", "for", "with", "from", "by", "through",
            "during", "without", "over", "under", "about",
            "after", "before", "into", "to", "than", "as",
            "because", "while", "when", "where", "which", "who",
            "although", "if", "so", "yet", "rather", "instead"):
        return "predicate_adjective"
    if low in SUBJECT_PRONOUNS25 and nxt in FINITE_NEXT:
        return "subject_pronoun"
    return None



CLAUSAL_NOUNS = set(
    "reason way fact idea claim sign result chance opportunity "
    "need decision belief hope fear argument case point view "
    "sense feeling impression conclusion assumption expectation "
    "possibility likelihood".split())


def _subject_collapsed(etoks, run):
    """Complement noun + subject noun merged in one placeholder
    before a finite verb (de42 'a [reason instruction] does',
    'the [way taxation] can'): subject lost.  Ordinary masked
    subject NPs ('[age group] can', 'a [small town] can') are
    normal frame slots and are not defects."""
    alpha = [i for i in run if etoks[i][0][0].isalpha()]
    if len(alpha) != 2 or not run:
        return False
    if etoks[alpha[0]][0].lower() not in CLAUSAL_NOUNS:
        return False
    if run[-1] + 1 >= len(etoks) or \
            etoks[run[-1] + 1][0].lower() not in FINITE_NEXT:
        return False
    prev = etoks[run[0] - 1][0].lower() if run[0] > 0 else ""
    return prev in ("a", "an", "the", "this", "that")


def structure_defects25(en, st):
    etoks, segments = _align_structure(en, st)
    kinds = collections.Counter()
    for seg in segments:
        if seg[0] != "ph":
            continue
        run = seg[2]
        for idx in run:
            reason = _unmask_reason(etoks, idx, run)
            if reason:
                kinds[reason] += 1
        # subject head collapsed in multi-token run before verb
        alpha = [i for i in run if etoks[i][0][0].isalpha()]
        if _subject_collapsed(etoks, run):
            kinds["subject_head_collapsed"] += 1
    return kinds


def _render_structure(en, etoks, segments, unmask):
    parts = []  # (text, is_placeholder)
    for seg in segments:
        if seg[0] == "tok":
            parts.append((etoks[seg[1]][0], False))
        else:
            label, run = seg[1], seg[2]
            buf = []
            for idx in run:
                if idx in unmask:
                    if buf:
                        parts.append((label, True))
                        buf = []
                    parts.append((etoks[idx][0], False))
                else:
                    buf.append(idx)
            if buf:
                parts.append((label, True))
    # ensure at least one placeholder
    if not any(ph for _, ph in parts):
        # mask longest retained content noun
        cand = [(len(t), i) for i, (t, ph) in enumerate(parts)
                if not ph and t[0].isalpha()
                and t.lower() not in _r23.FUNCTION
                and t.lower() not in AUX25
                and t.lower() not in VERB_FORMS25
                and t.lower() not in STRUCT_VERBS
                and t.lower() not in FUNCTION25
                and t.lower() not in PREDICATE_ADJ
                and t.lower() not in COMPARATIVES25
                and not t.lower().endswith(("ing", "ed", "ly"))]
        if cand:
            i = max(cand)[1]
            parts[i] = ("[nội dung]", True)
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


def repair_structure(en, st):
    etoks, segments = _align_structure(en, st)
    unmask = {}
    for seg in segments:
        if seg[0] != "ph":
            continue
        run = seg[2]
        for idx in run:
            reason = _unmask_reason(etoks, idx, run)
            if reason:
                unmask[idx] = reason
        alpha = [i for i in run if etoks[i][0][0].isalpha()]
        if _subject_collapsed(etoks, run):
            unmask[alpha[-1]] = "subject_head_collapsed"
    if not unmask:
        return st, collections.Counter()
    new = _render_structure(en, etoks, segments, set(unmask))
    return new, collections.Counter(unmask.values())


def make_structure25(en):
    """Regenerate frame for EN-changed slots, same retain rules."""
    etoks = _en_tokens(en)
    retain = []
    prev = ""
    for i, (tok, s, e) in enumerate(etoks):
        low = tok.lower()
        nxt = etoks[i + 1][0].lower() if i + 1 < len(etoks) else ""
        keep = False
        if not tok[0].isalnum():
            keep = True
        elif low in _r23.FUNCTION or low in AUX25 or \
                low in FUNCTION25 or low in COMPARATIVES25:
            keep = True
        elif low in VERB_FORMS25 or low in STRUCT_VERBS:
            keep = True
        elif low.endswith(("ing", "ed", "ly")):
            keep = True
        elif low.endswith(_r23.ADJ_SUFFIX):
            keep = True
        elif low.endswith("s") and not low.endswith(
                ("ss", "us", "is", "ics", "'s")):
            keep = True
        elif prev in AUX25 or prev == "to":
            keep = True
        elif tok[0].isdigit():
            keep = True
        elif _unmask_reason(etoks, i, [i]):
            keep = True
        retain.append(keep)
        if tok[0].isalnum():
            prev = low
    if all(retain):
        cand = [i for i, (t, s, e) in enumerate(etoks)
                if t[0].isalpha() and t.lower() not in _r23.FUNCTION
                and t.lower() not in AUX25
                and t.lower() not in VERB_FORMS25
                and t.lower() not in COMPARATIVES25
                and not t.lower().endswith(("ing", "ed", "ly"))]
        if cand:
            retain[max(cand, key=lambda i: len(etoks[i][0]))] = False
    segments = []
    i = 0
    while i < len(etoks):
        if retain[i]:
            segments.append(["tok", i])
            i += 1
        else:
            run = []
            while i < len(etoks) and not retain[i]:
                run.append(i)
                i += 1
            segments.append(["ph", "[nội dung]", run])
    return _render_structure(en, etoks, segments, set())


def fix_structures(changed_en_paths):
    for path, rec in records():
        if path in changed_en_paths:
            new = make_structure25(rec["en"])
            # surgical pass on regenerated frame as well
            new, kinds = repair_structure(rec["en"], new)
            if new != rec.get("structure"):
                rec["structure"] = new
                counts["structure_regenerated_en_changed"] += 1
                counts["structure_records_changed"] += 1
            continue
        new, kinds = repair_structure(rec["en"],
                                      rec.get("structure", ""))
        if new != rec.get("structure"):
            rec["structure"] = new
            counts["structure_records_changed"] += 1
            for k, v in kinds.items():
                counts[f"structure_unmasked_{k}"] += v


# ---------------------------------------------------------------- guards
ENGLISH_IN_VI = set(
    "displacement outweigh displaces displacing must ensure "
    "immediate habitat".split())


def guards():
    g = collections.Counter()
    for path, rec in records():
        g["records"] += 1
        for cue in rec["words"]:
            g["cues"] += 1
            kind = cue_defect25(rec["en"], cue)
            if kind:
                g[f"words_defect_{kind}"] += 1
                g["words_defect_total"] += 1
            if cue.lower() not in rec["en"].lower():
                g["words_not_in_en"] += 1
        if any(a != b and a.lower() in b.lower()
               for a in rec["words"] for b in rec["words"]):
            g["words_nested_slots"] += 1
        for k, v in structure_defects25(
                rec["en"], rec.get("structure", "")).items():
            g[f"structure_defect_{k}"] += v
            g["structure_defect_total"] += v
        if re.search(r"\[nội dung\]\s+\[nội dung\]",
                     rec.get("structure", "")):
            g["structure_adjacent_placeholders"] += 1
        if not re.search(r"\[[^\]]+\]", rec.get("structure", "")):
            g["structure_no_placeholder"] += 1
        for field in ("vi", "idea"):
            toks = [t.lower() for t in WORD_RE.findall(rec[field])]
            if any(t in ENGLISH_IN_VI for t in toks):
                g[f"english_in_{field}"] += 1
        if "Thế đào tạo" in rec["idea"] and \
                "Vì thế đào tạo" not in rec["idea"]:
            g["idea_fragment_the_dao_tao"] += 1
    return g


def main():
    before = guards()
    exacts()
    fix_words()
    # second pass: extension may expose a further severing
    fix_words()
    changed_en = {p for p, f in envi_changes if f == "en"}
    fix_structures(changed_en)
    after = guards()
    if not DRY:
        for fn in FILES:
            (ROOT / fn).write_text(
                json.dumps(DATA[fn], ensure_ascii=False, indent=2)
                + "\n", encoding="utf-8")
    print("guards before:", dict(sorted(before.items())))
    print("guards after: ", dict(sorted(after.items())))
    print("counts:", dict(sorted(counts.items())))
    by_field = collections.Counter(f for _, f in envi_changes)
    print(f"EN/VI/label slots changed: {len(envi_changes)} "
          f"{dict(by_field)}")
    for path, field in envi_changes:
        print(f"  {field}: {path}")
    for w in warnings:
        print("WARNING:", w)


if __name__ == "__main__":
    main()
