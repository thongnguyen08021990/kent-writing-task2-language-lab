#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN3 slice SOURCE: alt C28/C29 (a/b/c).

Owner confirmation verbatim: "Xác nhận, cứ xử lý repo Language Lab
tiếp đi" — authorised. Base
2f9aaeee9e68bdf9884b738438de68d86ffb16bf, branch
fix/language-lab-academic-v2. Blocking only per the 39 frozen
classes; corpus-wide candidate scan, hand-read all candidates,
hand-edit confirmed, guard below. Owns ONLY 2025.json + 2026.json
cue (words) / idea fields. Overlay mirror: reopen3_sync.py.
Pipeline: reopen3_source.py -> reopen3_ovb.py -> reopen3_sync.py.
No commit/push/merge/deploy. Idempotent, exact-keyed (old string +
EN anchor; exact copy counts pinned in guard). Scratch scans:
~/workspace/.reopen3-src/.

Universe: alt = non-primary body routes (2025 929 + 2026 702 =
1,631 routes, 8,318 records, 11,809 cues; 7,185 unique EN+cue,
5,047 unique EN+idea). Shared records repeat across stances/
bodies and into primary copies; every copy of a confirmed record
is fixed so the same defect does not survive in a sibling copy
(source copies counted per edit below; overlay copies in sync).

Confirmation2 E (alt seed3905) blocking, all confirmed in scan:
de112-2025 "verification support innovation" (a), de18-2026
"treats unkind" (b), de104-2026 NP-only idea (c).

(a) Cue severed from coordinated subject/predicate. Generators:
cue preceded by and/or with noun+base-verb (27 unique), cue
preceded by and/or ending adverb (3), singular-noun+base-verb
cue start anywhere (81), cue ending before and/or+base-verb
(103). Hand-read all: 103/103 ending-before-coordination are
complete VP/NP chunks (rejected); confirmed 8 unique cues /
15 source copies: verification support innovation x3,
philosophy develop critical thinking x4, social pressure often
x2 (adverb-final, verb cut), occupations actually require x2,
informal support students x1, Reporting improvement need x1,
practice in punctuality, turn-taking and completing x1,
rehearse shoulder x1. Rejected incl. media give / lifestyle
choices influence (plural subject, grammatical standalone),
noun support/work/change/need/influence readings, complete
clauses. Cues rewritten verbatim-complete from EN.

(b) Cue verb(+adjective/object) with mandatory complement cut
(treat/regard/view/present/interpret/use/treating X as Y;
make/leave/keep/find X Adj; modifier severed from head).
Generators: as-frame verb in cue, "as" within 8 tokens after
cue (8; broader frame list 20), make/leave/keep/find/render/
turn complement adjective right after cue (22) or later in
clause (13), cue-final adjective + head noun after (27),
call/name/label + consider/deem/judge word-boundary (11+14,
all false: call/label nouns, judge = assess), cue-final
comparative without frame verb (114). Hand-read all:
confirmed 24 unique cues / 42 source copies (10 as-frame,
8 make/leave/keep/find complement, makes-planning-meals
long-distance complement, working product seem outdated,
basic need governments, imported product cheaper, the local
need clearer, turn a genuine university). Rejected incl.
present material / recognises a real limitation (as in another
clause), use fresh water as they like (as = manner), complement
already inside cue, make = create, leave = depart/noun,
noun -er endings. Cues completed verbatim from EN.

(c) Idea NP-only list, predicate/claim dropped. Generators:
idea comma list <=14 words after label strip (237 unique),
idea <=7 words no comma (82). Hand-read all: terse-but-complete
shorthand with VI verb/adjectival predicate kept (declared
residual, reopen C29 line); confirmed 22 unique ideas / 55
source copies incl. de104 coaching list x6, demand list x6,
addiction list x6, breaking-news NP x4. Ideas rewritten with
predicate faithful to route EN/VI, label prefix kept where the
old idea carried one.

Guard (--check, also run after apply): every old cue/idea absent
from source, every new cue/idea present at its exact pinned
source copy count, every new cue verbatim in its record EN,
alt cue/record totals pinned, and the candidate generators
above rerun on alt routes returning exactly the hand-read
reject-pool counts (a new candidate fails until hand-read).
NOT complete/merge-ready; final independent sample still required.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (class, old cue, new cue, EN anchor, pinned source copies)
CUE_EDITS = [
    ("a", "verification support innovation",
     "habits of measurement and verification support innovation",
     "Those habits of measurement and verification support innovation", 2),  # HT-06 recount: one copy cue rewritten in fullread A
    ("a", "philosophy develop critical thinking",
     "literature, history, and philosophy develop critical thinking",
     "Subjects such as literature, history, and philosophy develop", 4),
    ("a", "social pressure often",
     # CONFIRM9FIX C28: cue completed further (drive families + to-buy complement)
     "Advertisements and social pressure often drive families to buy items they do not genuinely need",
     "Advertisements and social pressure often drive families to buy items they do not genuinely need", 2),
    ("a", "occupations actually require",
     "the skills those occupations actually require",
     "whether a young person has the skills those occupations", 2),
    ("a", "informal support students",
     "informal support students relied on at home",
     "remove the informal support students relied on at home", 1),
    ("a", "Reporting improvement need",
     "Reporting improvement need not mean praising institutions uncritically",
     "Reporting improvement need not mean praising institutions", 1),
    ("a", "practice in punctuality, turn-taking and completing",
     "practice in punctuality, turn-taking and completing shared tasks with classmates",
     "repeated practice in punctuality, turn-taking and completing", 1),
    ("a", "rehearse shoulder",
     "rehearse shoulder checks and hand signals",
     "could rehearse shoulder checks and hand signals", 1),
    ("b", "working product seem outdated",
     "make a working product seem outdated",
     "can make a working product seem outdated", 2),
    ("b", "basic need governments",
     "regard safe shelter as a basic need",
     "I regard safe shelter as a basic need governments", 3),
    ("b", "imported product cheaper",
     "make an imported product cheaper",
     "Scale can also make an imported product cheaper", 1),
    ("b", "the local need clearer",
     "make the link between the development and the local need clearer",
     "would make the link between the development and the local need clearer", 2),
    ("b", "turn a genuine university",
     "turn a genuine university offer into a place they cannot take up",
     "can turn a genuine university offer into a place", 1),
    ("b", "come to view improvement",
     "come to view improvement as impossible",
     "audiences may come to view improvement as impossible", 2),
    ("b", "treat repeated on-screen interactions",
     "treat repeated on-screen interactions as examples of how to settle disagreements",
     "Children may treat repeated on-screen interactions as examples", 3),
    ("b", "present every credit card",
     "present every credit card as dangerous",
     "might present every credit card as dangerous", 1),
    ("b", "treats unkind",
     "treats unkind behaviour as normal",
     "repeatedly treats unkind behaviour as normal", 2),
    ("b", "present a branded toy",
     "present a branded toy as something that every popular child owns",
     "might present a branded toy as something that every popular child owns", 1),
    ("b", "interpret the recommendation",
     "interpret the recommendation as an independent opinion",
     "may interpret the recommendation as an independent opinion", 1),
    ("b", "use major international events",
     "use major international events as material for existing history or citizenship lessons",
     "to use major international events as material for existing history", 4),
    ("b", "treating an automated match",
     "treating an automated match as conclusive proof",
     "danger of treating an automated match as conclusive proof", 3),
    ("b", "treating all commercial information",
     "treating all commercial information as harmful",
     "without treating all commercial information as harmful", 1),
    ("b", "treating routine overtime",
     "treating routine overtime as necessary",
     "rather than treating routine overtime as necessary", 1),
    ("b", "leave minor behavioural problems",
     "leave minor behavioural problems unaddressed",
     "can leave minor behavioural problems unaddressed", 1),
    ("b", "keep its stories and memories",
     "keep its stories and memories alive",
     "can therefore keep its stories and memories alive", 1),
    ("b", "leave users",
     "leave users feeling drained",
     "can leave users feeling drained", 1),
    ("b", "may keep a population",
     "may keep a population viable",
     "may keep a population viable long enough", 3),
    ("b", "find the advert",
     "find the advert annoying",
     "even when they find the advert annoying", 2),
    ("b", "leave essential tasks",
     "leave essential tasks postponed",
     "can leave essential tasks postponed", 1),
    ("b", "found a particular pair of shoes",
     "found a particular pair of shoes comfortable",
     "has repeatedly found a particular pair of shoes comfortable", 2),
    ("b", "leaves the risk of delay",
     "leaves the risk of delay unchanged",
     "Removing the fare leaves the risk of delay unchanged", 2),
    ("b", "reduces daily pressure and makes planning meals",
     "makes planning meals around work or school schedules more realistic",
     "makes planning meals around work or school schedules more realistic", 1),
]

# (old idea, new idea, EN anchor, pinned source copies)
IDEA_EDITS = [
    ("Huấn luyện, khoa học thể thao, địa điểm thi đấu chuyên dụng",
     "Huấn luyện chất lượng cao, khoa học thể thao và địa điểm chuyên dụng có thể cải thiện thành tích và tạo ra thành tựu quốc gia rõ ràng",
     "High-quality coaching, sports science and purpose-built venues can improve performance", 6),
    ("Tiếp cận cơ sở, chuyên gia",
     "Chương trình đại học cho tiếp cận phòng thí nghiệm, thiết bị và nhân sự đủ trình độ",
     "University programmes give access to laboratories, equipment and qualified staff", 1),
    ("Quan điểm B phía đối lập: giáo dục, truyền di sản",
     "Quan điểm B phía đối lập: bảo tàng chủ yếu giáo dục, bảo tồn và truyền di sản văn hóa",
     "primary purpose of museums should be educational, as they preserve and transmit cultural heritage", 2),
    ("Nhu cầu năng lượng tái tạo, công trình tiết kiệm, nông nghiệp chống chịu",
     "Nhu cầu có thể tăng với năng lượng tái tạo, công trình tiết kiệm năng lượng, nông nghiệp chống chịu",
     "Demand can grow for renewable energy, energy-efficient buildings, resilient agriculture", 6),
    ("Nghiện, thiếu kỹ năng, khó khăn tài chính",
     "Một số hành vi phạm pháp gắn với nghiện, thiếu kỹ năng, khó khăn tài chính",
     "Some offending is linked to addiction, limited skills or financial difficulties", 6),
    ("Thân chính: y học, vệ sinh, giáo dục, bảo đảm vật chất",
     "Thân chính: đời sống hiện đại cải thiện chất lượng sống qua y học, vệ sinh, giáo dục, bảo đảm vật chất",
     "Modern life offers major improvements in quality of life through medicine", 2),
    ("Áp lực ngoài công việc: tài chính, chăm sóc, đi lại",
     "Áp lực ngoài công việc: tài chính, chăm sóc, đi lại khiến ít thời gian, sức lực nghỉ ngơi",
     "financial pressure to accept overtime, caring duties and long commutes leave little time", 1),
    ("Quan điểm A phía đối lập: mẫu hành động, lời nói để sao chép",
     "Quan điểm A phía đối lập: chương trình làm mẫu hành động, lời nói để trẻ sao chép",
     "programmes model specific actions and words that children can copy", 2),
    ("Nhượng bộ: công nghệ tăng văn bản tiếp xúc, tạo ra",
     "Nhượng bộ: công nghệ số củng cố đọc viết nhờ tăng văn bản tiếp xúc và tạo ra",
     "Admittedly, digital technology can also strengthen reading and writing", 2),
    ("Công nghệ tăng văn bản tiếp xúc, tạo ra",
     "Công nghệ số củng cố đọc viết nhờ tăng văn bản tiếp xúc và tạo ra",
     "Digital technology can also strengthen reading and writing by dramatically increasing", 2),
    ("Cơ sở dữ liệu lớn: rủi ro riêng tư, giám sát, bảo mật",
     "Cơ sở dữ liệu lớn tạo rủi ro riêng tư, giám sát, bảo mật khó kiểm soát",
     "Large databases create privacy, surveillance and security risks", 2),
    ("Nhượng bộ phía đồng ý: tài trợ bền vững, tuyến đêm quy hoạch",
     "Nhượng bộ phía đồng ý: miễn phí vé cần tài trợ bền vững, tuyến đêm ít khách phải quy hoạch kỹ",
     "fare-free transport needs a sustainable funding source, and low-demand night services must be planned", 2),
    ("Áp lực ngay lên nhà, giao thông, dịch vụ thiết yếu",
     "Dân số tăng nhanh gây áp lực ngay lên nhà ở, giao thông, dịch vụ thiết yếu",
     "Rapid population growth places immediate pressure on housing", 2),
    ("Phụ thuộc xe cá nhân: ùn tắc, ô nhiễm, đất đường/đỗ",
     "Phụ thuộc xe cá nhân gây ùn tắc, ô nhiễm, nhu cầu đất đường/đỗ lớn",
     "Heavy dependence on private cars creates congestion, air pollution", 2),
    ("Giao thông thường xuyên, đi bộ/xe đạp an toàn, phí đỗ/ùn tắc",
     "Giao thông công cộng thường xuyên, tuyến đi bộ/xe đạp an toàn, phí đỗ/ùn tắc đổi tiện lợi và chi phí tương đối của các phương thức",
     "Frequent public transport, safe walking and cycling routes, parking charges and congestion pricing change", 2),
    ("Luận điểm tài chính của tài trợ",
     "Tài trợ doanh nghiệp mang lợi ích tài chính lớn mà tổ chức thể thao phụ thuộc nhiều",
     "corporate sponsorship brings substantial financial benefits that sports organisations heavily depend on", 2),
    ("Chuẩn bị hệ thống + văn bằng",
     "Chuẩn bị có hệ thống và văn bằng khiến đại học là lộ trình đáng tin cậy nhất",
     "This structured preparation, plus the credential that certifies it, is what makes university the most reliable route", 1),
    ("Hai động lực chính của trì hoãn",
     "Trì hoãn sinh con do ưu tiên sự nghiệp và áp lực tài chính",
     "The decision to delay having children is driven by career priorities and financial pressures", 2),
    ("Trang đặt + thu nhập khả dụng",
     "Trang đặt giúp so sánh, tự đặt chuyến nước ngoài dễ hơn; thu nhập khả dụng giúp hộ trước đây không đi được nay chi trả được",
     "Planning websites make overseas journeys easier to compare and book without an agent", 2),
    ("Tin nóng nhiều góc nhìn mọi lúc",
     "Người dùng tiếp cận tin nóng nhiều góc nhìn mọi lúc",
     "Users can access breaking news from multiple perspectives at any time", 4),
    ("Cơ hội tập trung",
     "Siêu đô thị tạo cơ hội kinh tế nhờ tập trung việc làm, dịch vụ chuyên biệt, đại học, thị trường lớn",
     "Mega-cities can create economic opportunity by concentrating jobs", 2),
    ("Nhượng bộ phía đồng ý: thêm người không quy hoạch",
     "Nhượng bộ phía đồng ý: thêm người không quy hoạch làm ùn tắc, áp lực nhà ở tệ hơn",
     "simply moving more people into cities can worsen congestion and housing pressure", 2),
]

# Post-fix hand-read reject-pool pins (candidate generators on alt
# routes, unique EN+cue / EN+idea). Filled from archive pipeline run.
POOL_PINS = {  # HT-06 fullread recount exact after A source cue/EN edits
    "a_noun_baseverb": 24,
    "a_adverb_final": 2,
    "a_noun_baseverb_anywhere": 77,
    "a_before_coordination": 104,
    "b_as_frame": 2,
    "b_as_frame_broad": 10,
    "b_complement_adjacent": 14,
    "b_complement_clause": 5,
    "b_adj_head": 27,
    "b_call_name_label": 11,
    "b_consider_deem_judge": 15,
    "b_comparative_no_frame": 110,
    "c_comma_list": 226,
    "c_short_no_comma": 75,
}
ALT_RECORDS = 8318
ALT_CUES = 11817  # HT-06 fullread recount exact


def load(year):
    return json.loads((ROOT / f"{year}.json").read_text(encoding="utf-8"))


def save(year, data):
    (ROOT / f"{year}.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8")


def all_records(data):
    for de, prompt in data.items():
        for sid, stance in prompt["stances"].items():
            for body in ("body1", "body2"):
                for route, records in stance[body].items():
                    for slot, rec in records.items():
                        if isinstance(rec, dict) and "en" in rec:
                            yield de, sid, body, route, slot, rec


def alt_records(data):
    for item in all_records(data):
        if item[3] != "primary":
            yield item


def apply_edits():
    changed = []
    for year in (2025, 2026):
        data = load(year)
        dirty = False
        for de, sid, body, route, slot, rec in all_records(data):
            where = f"{year}/{de}/{sid}/{body}/{route}/{slot}"
            for _cls, old, new, anchor, _pin in CUE_EDITS:
                if anchor not in rec["en"]:
                    continue
                words = rec.get("words", [])
                if old in words:
                    words[words.index(old)] = new
                    rec["words"] = words
                    changed.append(f"{where}.words {old!r} -> {new!r}")
                    dirty = True
            for old, new, anchor, _pin in IDEA_EDITS:
                if anchor not in rec["en"]:
                    continue
                if rec.get("idea") == old:
                    rec["idea"] = new
                    changed.append(f"{where}.idea {old!r} -> {new!r}")
                    dirty = True
        if dirty:
            save(year, data)
    return changed


VERBS = set(
    "support make help allow enable encourage discourage prevent reduce "
    "increase improve create provide give offer lead cause drive shape "
    "influence affect determine require need produce generate build "
    "develop maintain protect promote undermine weaken strengthen limit "
    "expand extend cover include involve reflect represent show "
    "demonstrate reveal indicate suggest mean become remain seem appear "
    "feel look sound stay keep leave turn grow fall rise change vary "
    "differ matter exist occur happen work live play study learn teach "
    "train use apply adopt choose decide consider treat regard view see "
    "describe define classify call name label find render".split())
VERBS_ANYWHERE = set(
    "support make help allow enable encourage discourage prevent reduce "
    "increase improve create provide give offer lead cause drive shape "
    "influence affect determine require need produce generate build "
    "develop maintain protect promote undermine weaken strengthen limit "
    "expand extend cover include involve reflect represent show "
    "demonstrate reveal indicate suggest mean become remain seem appear "
    "feel look sound stay keep leave turn grow fall rise change vary "
    "differ matter exist occur happen".split())
ADV = set(
    "often usually frequently repeatedly gradually directly effectively "
    "also then still now sometimes always never rarely generally "
    "typically increasingly mainly largely partly fully already eventually "
    "finally consequently therefore however nevertheless instead otherwise "
    "similarly likewise meanwhile recently currently previously originally "
    "naturally clearly certainly probably possibly perhaps almost nearly "
    "quite rather very too enough alone together apart away back forward "
    "onward".split())
ADJWORDS = set(
    "unkind kind unfair fair unsafe safe healthy unhealthy important "
    "necessary essential possible impossible difficult easy hard simple "
    "complex clear unclear certain uncertain likely unlikely ready willing "
    "able unable aware afraid alive alone asleep awake glad sorry sure "
    "true false right wrong good bad better worse best worst main major "
    "minor key central local national global public private social "
    "economic political environmental physical mental emotional financial "
    "legal illegal formal informal normal abnormal usual unusual common "
    "rare popular serious severe mild strong weak rich poor young old new "
    "modern traditional cultural educational medical technical practical "
    "theoretical personal professional commercial industrial agricultural "
    "urban rural".split())
STOP = set(
    "and or but because when while if so that which who whom whose where "
    "than then there here more most less least very quite rather too also "
    "still now often usually".split())


def candidate_pools(datasets):
    uniq_cue = {}
    uniq_idea = {}
    alt_recs = 0
    alt_cues = 0
    for data in datasets:
        for _de, _sid, _body, _route, _slot, rec in alt_records(data):
            alt_recs += 1
            alt_cues += len(rec.get("words", []))
            for cue in rec.get("words", []):
                uniq_cue.setdefault((rec["en"], cue), 0)
            uniq_idea.setdefault((rec["en"], rec.get("idea", "")), 0)
    pools = {key: 0 for key in POOL_PINS}
    adj_suffix = re.compile(r"(er|est|ed|ing|able|ible|ive|ous|ful|less|ant|ent|ary|ory|ic|al)$")
    for en, cue in uniq_cue:
        i = en.lower().find(cue.lower())
        if i < 0:
            continue
        before = en[:i].strip().rstrip(",").split()
        after = en[i + len(cue):]
        ct = re.findall(r"[A-Za-z']+", cue.lower())
        preceded = bool(before) and before[-1].lower() in ("and", "or")
        if preceded:
            for j in range(1, min(4, len(ct))):
                if ct[j] in VERBS and ct[j - 1] not in (
                        "to", "can", "could", "will", "would", "may", "might",
                        "should", "must", "often", "also", "then", "still",
                        "now", "usually", "frequently", "repeatedly",
                        "gradually", "directly", "effectively", "hands-on",
                        "sustained", "personal", "focused", "hard", "paid",
                        "late-night"):
                    pools["a_noun_baseverb"] += 1
                    break
            if ct and ct[-1] in ADV:
                pools["a_adverb_final"] += 1
        for j in range(1, min(3, len(ct))):
            if (ct[j] in VERBS_ANYWHERE and not ct[j - 1].endswith("s")
                    and ct[j - 1] not in (
                        "to", "can", "could", "will", "would", "may", "might",
                        "should", "must", "often", "also", "then", "still",
                        "now", "usually", "a", "an", "the", "this", "that",
                        "these", "those", "more", "less", "most", "least",
                        "very", "quite", "rather", "too", "so", "as", "how",
                        "who", "which", "what", "when", "where", "why",
                        "whether", "if", "because", "although", "while",
                        "and", "or", "but")
                    and ct[0] not in VERBS_ANYWHERE and ct[0] not in ADV):
                pools["a_noun_baseverb_anywhere"] += 1
                break
        m = re.match(r"^\s*(and|or)\s+([A-Za-z]+)\b", after)
        if m and m.group(2).lower() in VERBS:
            pools["a_before_coordination"] += 1
        cl = cue.lower()
        aw = re.findall(r"[A-Za-z']+", after.lower())
        if " as " not in cl:
            if re.search(
                    r"\b(treats?|treated|regards?|regarded|views?|viewed|sees?|seen|"
                    r"describes?|described|considers?|considered|defines?|defined|"
                    r"classif\w+|recognis\w+|recogniz\w+|perceiv\w+|interpret\w*|"
                    r"counts?|accepts?|accepted|dismiss\w*|portray\w*|present\w*|"
                    r"characteris\w+|characteriz\w+)\b", cl) and "as" in aw[:8]:
                pools["b_as_frame"] += 1
            if re.search(
                    r"\b(treat\w*|regard\w*|view\w*|see|sees|seen|saw|describe\w*|"
                    r"consider\w*|define\w*|classif\w+|recognis\w+|recogniz\w+|"
                    r"perceiv\w+|interpret\w*|count\w*|accept\w*|dismiss\w*|"
                    r"portray\w*|present\w*|characteris\w+|characteriz\w+|think|"
                    r"thought|refer\w*|speak\w*|use\w*|serve\w*|act\w*|"
                    r"function\w*|qualif\w+|pass\w*|masquerad\w+|pose\w*)\b",
                    cl) and "as" in aw[:9]:
                pools["b_as_frame_broad"] += 1
        if re.search(r"\b(makes?|made|leaves?|left|keeps?|kept|renders?|rendered|finds?|found|turns?|turned)\b", cl) and aw:
            w = aw[0]
            if w in ("more", "less", "as") or (adj_suffix.search(w) and w not in STOP and len(w) > 3):
                pools["b_complement_adjacent"] += 1
        if re.search(r"\b(makes?|made|leaves?|left|keeps?|kept|renders?|rendered|finds?|found|considers?|considered|deems?|deemed|judges?|judged)\b", cl):
            clause = re.split(r"[.;]", after)[0]
            if (re.search(r"\b(more|less)\s+[A-Za-z]+(er|est|ive|ous|able|ible|ful|less|ant|ent|ary|ory|ic|al|ed|ing)\b", clause)
                    or re.search(r"\b(un\w+ed|unchanged|alive|viable|comfortable|annoying|postponed|unaddressed)\b", clause)):
                pools["b_complement_clause"] += 1
        if ct and aw and ct[-1] in ADJWORDS and aw[0] not in STOP and aw[0] not in (
                "to", "as", "for", "with", "in", "on", "at", "by", "from", "of"):
            pools["b_adj_head"] += 1
        if re.search(r"\b(calls?|called|names?|named|labels?|labelled|labeled|dubbed|termed)\b", cl):
            pools["b_call_name_label"] += 1
        if re.search(r"\b(considers?|considered|deems?|deemed|judges?|judged|pronounces?|pronounced|declares?|declared)\b", cl):
            pools["b_consider_deem_judge"] += 1
        if (len(ct) >= 2 and re.search(r"(er|est)$", ct[-1])
                and ct[-1] not in COMPARATIVE_EXCL
                and not re.search(
                    r"\b(makes?|made|leaves?|left|keeps?|kept|finds?|found|renders?|"
                    r"becomes?|became|gets?|got|grows?|grew|turns?|turned|seems?|"
                    r"seemed|looks?|looked|feels?|felt|appears?|appeared|remains?|"
                    r"remained|stays?|stayed|more|less|most|least|better|worse|"
                    r"best|worst)\b", cl)):
            pools["b_comparative_no_frame"] += 1
    for en, idea in uniq_idea:
        core = re.sub(r"^[^:]{1,40}:\s*", "", idea).replace("(ý chính)", "").strip()
        if "," in core and len(core.split()) <= 14:
            pools["c_comma_list"] += 1
        if "," not in core and len(core.split()) <= 7:
            pools["c_short_no_comma"] += 1
    return pools, alt_recs, alt_cues


COMPARATIVE_EXCL = set(
    "other rather whether together further over under after before never "
    "ever however whatever whenever wherever whoever water paper number "
    "member teacher worker leader consumer customer employer employee "
    "manager officer driver farmer writer reader speaker learner player "
    "visitor resident student parent child mother father sister brother "
    "matter centre center offer cover order answer character behaviour "
    "behavior labour labor favour favor honour honor neighbour neighbor "
    "future nature culture structure pressure measure feature failure "
    "exposure closure leisure pleasure treasure creature adventure "
    "literature temperature signature furniture agriculture architecture "
    "infrastructure manufacture procedure figure picture mixture gesture "
    "posture capture departure arrival survival approval refusal proposal "
    "removal renewal disposal festival hospital material potential "
    "essential initial official special social local national global "
    "central general several natural cultural physical mental medical "
    "legal formal normal usual equal final total real ideal rural urban "
    "human common modern certain foreign recent different important "
    "significant relevant frequent permanent independent dependent "
    "confident patient president incident accident evidence experience "
    "difference reference preference influence distance instance importance "
    "performance resistance assistance existence confidence competence "
    "intelligence violence silence science audience patience convenience "
    "consequence sequence absence presence licence license practice "
    "service office advice device choice voice price place space chance "
    "change range image message language package village damage advantage "
    "percentage average storage marriage knowledge college challenge "
    "exchange sentence defence defense offence offense expense response "
    "purpose course source resource force notice promise exercise increase "
    "decrease release disease purchase surface advance balance finance "
    "insurance guidance entrance appearance independence".split())


def check():
    problems = []
    datasets = [load(2025), load(2026)]
    cue_counts = {}
    idea_counts = {}
    for data in datasets:
        for _de, _sid, _body, _route, _slot, rec in all_records(data):
            for cue in rec.get("words", []):
                cue_counts[cue] = cue_counts.get(cue, 0) + 1
                if cue.lower() not in rec["en"].lower():
                    pass  # verbatim of new cues asserted below
            idea_counts[rec.get("idea")] = idea_counts.get(rec.get("idea"), 0) + 1
    for _cls, old, new, _anchor, pin in CUE_EDITS:
        if cue_counts.get(old, 0):
            problems.append(f"old cue remains x{cue_counts[old]}: {old!r}")
        if cue_counts.get(new, 0) != pin:
            problems.append(f"new cue count {cue_counts.get(new, 0)} != pin {pin}: {new!r}")
    for old, new, _anchor, pin in IDEA_EDITS:
        if idea_counts.get(old, 0):
            problems.append(f"old idea remains x{idea_counts[old]}: {old!r}")
        if idea_counts.get(new, 0) != pin:
            problems.append(f"new idea count {idea_counts.get(new, 0)} != pin {pin}: {new!r}")
    new_cues = {new for _c, _o, new, _a, _p in CUE_EDITS}
    for data in datasets:
        for de, sid, body, route, slot, rec in all_records(data):
            for cue in rec.get("words", []):
                if cue in new_cues and cue not in rec["en"]:
                    problems.append(
                        f"new cue not verbatim {de}/{sid}/{body}/{route}/{slot}: {cue!r}")
    pools, alt_recs, alt_cues = candidate_pools(datasets)
    if pools != POOL_PINS:
        problems.append(f"candidate pools {pools} != pins {POOL_PINS}")
    if alt_recs != ALT_RECORDS or alt_cues != ALT_CUES:
        problems.append(f"alt totals records={alt_recs} cues={alt_cues} "
                        f"!= {ALT_RECORDS}/{ALT_CUES}")
    return problems, pools


def main(argv):
    if argv[1:] == ["--check"]:
        problems, pools = check()
        print(f"reopen3_source guard: pools={pools} problems={len(problems)}")
        for problem in problems:
            print("FAIL", problem)
        return 1 if problems else 0
    changed = apply_edits()
    problems, pools = check()
    assert not problems, problems
    print(f"reopen3_source changed: {len(changed)} record fields")
    for line in changed:
        print(" ", line)
    print(f"reopen3_source post pools={pools}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
