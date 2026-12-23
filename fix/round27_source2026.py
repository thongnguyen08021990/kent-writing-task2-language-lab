#!/usr/bin/env python3
"""Round-27 SOURCE-2026 fixes.

Owns ONLY 2026.json + handwriting.json (+ this script).  No overlay
(academic-v2.json), JS, check.js, docs, commit/push/merge/deploy:
the integrator syncs overlay slots from the EN/VI/idea/title/label/
words/structure paths printed here.  IDs/slot names preserved.

Fixes: de27 alt 'enhance CSR' -> 'demonstrate CSR' (x3) + truncated
largely_disagree body1 alternative route label rewritten complete;
de114 alt 'economic opportunities are applied fairly' -> genuinely
open; de120 largely_agree alt 'some payment' -> full-cost defence;
de61 concession 'Requiring attendance' -> 'Expecting attendance'
(should-level, matching largely_disagree) + label; prompt-title
corpus: all 155 2026 titles scanned, truncated/garbled/telegraphic
titles rewritten as grammatical topic titles preserving meaning
(2025.json not owned here); de153 view_a body2 b2s1 idea gist
rewritten to match EN/VI; alt minors (de12 possessive dropped in
structure x3, de90 over-long alt detail shortened, de151 truncated
route label + VI, de46 dangling words cue, de49/de44 VI,
guided-negative handwriting VI/title).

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
changes = []          # (path, field) for overlay sync
warnings = []
DRY = "--dry-run" in sys.argv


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


def replace_in(de, field, old, new, routes_contain=None):
    """Exact substring replacement in field(s) across a prompt.

    VI fixes pass ("vi", "idea"): idea gists often copy the VI
    verbatim and must not keep the old wording.
    """
    fields = (field,) if isinstance(field, str) else field
    for path, st, sec, rt, slot, r in list(records(de)):
        if routes_contain and routes_contain not in rt:
            continue
        for f in fields:
            if old in r[f]:
                _set(path, r, f, r[f].replace(old, new))


def words_replace(de, old, new):
    for path, st, sec, rt, slot, r in list(records(de)):
        if old in r["words"]:
            r["words"] = [new if w == old else w for w in r["words"]]
            changes.append((path, "words"))
            counts["changed_words"] += 1


# ------------------------------------------------------------ titles
# All 155 scanned; only truncated/garbled/telegraphic keyword-string
# titles rewritten (grammatical topic title, meaning preserved).
TITLES = {
    "de2": "Compulsory Art Classes in High School",
    "de3": "Busy Lifestyles, Eating Habits and Health",
    "de4": "The Importance of Social Skills and Qualifications",
    "de5": "Solving Urgent Global Problems through "
           "International Cooperation",
    "de7": "How Age Affects Shopping Habits",
    "de9": "Quality of Life in the Twenty-First Century",
    "de10": "Do Teachers Have More Influence after School Starts?",
    "de13": "Putting Private Information Online",
    "de14": "Learning How People Live from Film or Writing",
    "de16": "TV, Computer Games and Children's Mental Abilities",
    "de18": "Do the Disadvantages of Peer Pressure Outweigh "
            "the Advantages?",
    "de20": "Why People Buy Imported Food Instead of Local Food",
    "de21": "Global Food Variety: A Positive or Negative "
            "Development?",
    "de22": "Living Alone or in Small Family Units in Cities",
    "de25": "Should Everyone Be Vegetarian?",
    "de26": "Reducing the Income Gap for a Happier Society",
    "de29": "Contacting Intelligent Life on Other Planets",
    "de30": "Family versus Outside Influences on Child Development",
    "de31": "Women in the Police and Military",
    "de32": "Why Fewer Students Choose Science Subjects",
    "de33": "Children Taking Sport Seriously or Playing for Leisure",
    "de34": "Alternative Energy: A Positive or Negative Development?",
    "de35": "Choosing a Desired or a Realistic Career",
    "de38": "Are Portable Electronic Games Harmful?",
    "de39": "Western-Style Clothes Replacing Traditional Clothes",
    "de40": "Who Should Pay for Retirement: Governments or "
            "Individuals?",
    "de41": "Food Travelling Thousands of Miles",
    "de42": "Researching Family History: Reasons and Effects",
    "de47": "Why Students Find It Hard to Concentrate at School",
    "de48": "Why Elderly People Do Not Exercise Regularly",
    "de49": "Should Dangerous Sports Be Banned?",
    "de50": "Banning Dangerous Sports or Allowing Free Choice",
    "de53": "Is Scientific Research a Waste of Time and Money?",
    "de59": "Robots: Important for the Future or Dangerous?",
    "de60": "Is Animal Extinction a Natural Process?",
    "de61": "Annual Parenting Courses for Parents",
    "de62": "Free Education or Students Paying for University?",
    "de63": "Stricter Punishments to Improve Road Safety",
    "de64": "Less Study and More Physical Activity for Children",
    "de65": "Global Action to Reduce Fossil Fuel Use",
    "de66": "The Value of Studying History",
    "de67": "Are Public Libraries Obsolete?",
    "de68": "Why There Is Not Enough Recycling",
    "de71": "Do the Advantages of Credit Cards Outweigh the "
            "Disadvantages?",
    "de72": "A Job's Income and Social Life",
    "de75": "Learning Practical Skills Alone or from a Teacher",
    "de76": "English as a Global Language",
    "de77": "Raising Fuel Prices to Protect the Environment",
    "de79": "Laws Limiting Working Hours",
    "de80": "Money as the Main Motivation to Work",
    "de81": "Hard Work versus Money and Appearance in Success",
    "de82": "Solving Traffic Problems by Living in Cities",
    "de83": "Museums Focusing on Their Own Country's Works",
    "de85": "Adapting to Climate Change versus Preventing It",
    "de86": "Climate Change as a Business Risk or Opportunity",
    "de87": "Should Detailed Crime Reporting Be Limited?",
    "de88": "Is News Irrelevant and a Waste of Time?",
    "de90": "Schools Teaching Children Good Behaviour",
    "de92": "How Computers and Mobile Phones Affect Reading "
            "and Writing",
    "de93": "Personal Data Held by Companies: Advantages and "
            "Disadvantages",
    "de95": "Banning All Forms of Advertising",
    "de96": "Species Loss versus Other Environmental Problems",
    "de98": "Traditional Foods Replaced by International Fast Food",
    "de100": "Free Public Transport Around the Clock",
    "de102": "Banning Young People from Sports Competitions",
    "de103": "International Cooperation for the Environment "
             "or Business",
    "de104": "Sports Facilities for Top Athletes or Ordinary People",
    "de105": "Spending Money to Look Younger",
    "de107": "Living Online without Face-to-Face Contact",
    "de111": "Who Should Tackle Transport Pollution?",
    "de112": "Throwing Away Broken Items Instead of Repairing Them",
    "de113": "Relocating Companies to Ease Traffic and "
             "Housing Problems",
    "de116": "Being Rich and Helping Others",
    "de120": "Should Students Pay the Full Cost of University?",
    "de121": "Replacing School Books with Films, Games and Computers",
    "de123": "Economic Development and the Loss of Social Values",
    "de124": "Why People Use Bicycles Less",
    "de125": "Is Life Better for Older People Today?",
    "de126": "Can Individuals Improve the Environment?",
    "de128": "Will Technology Reduce Crime?",
    "de129": "Places Around the World Becoming More Similar",
    "de132": "Economic Growth, Poverty and the Environment",
    "de133": "Foreign Films versus Locally Produced Films",
    "de134": "Why Consumers Are Less Influenced by Advertising",
    "de135": "Online Courses Replacing Face-to-Face "
             "University Teaching",
    "de136": "The Growing Influence of News",
    "de137": "The Same Shops and Products Around the World",
    "de139": "Parents Pressuring Children to Succeed",
    "de140": "Education for Society or Personal Ambition",
    "de141": "Vehicle-Free Days in City Centres",
    "de144": "Should Governments Cap Extremely High Salaries?",
    "de145": "The Rapid Growth of Cities",
    "de146": "Spending Money on Searching for Life on Other Planets",
    "de154": "Should Everyone Own a Car, a TV and a Fridge?",
    "de155": "Government Spending on Large Public Art",
}

# ---------------------------------------------------------------- guards
GUARDS = [
    ("de27_enhance_csr", "de27", None, r"enhance corporate social"),
    ("de27_label_truncated", "de27", "largely_disagree",
     r"mà nếu phải tự lo$"),
    ("de114_opportunities_applied", "de114", None,
     r"economic opportunities are applied fairly"),
    ("de120_some_payment_agree_alt", "de120", "largely_agree",
     r"Requiring some payment"),
    ("de61_requiring_attendance", "de61", None,
     r"Requiring attendance|Yêu cầu dự mỗi năm"),
    ("de153_idea_income_location", "de153", "view_a_stronger",
     r"giảm những rào cản đi học do thu nhập"),
    ("de12_structure_no_possessive", "de12", None,
     r"original \[nội dung\] hardware"),
    ("de90_long_detail", "de90", None,
     r"raise a concern if someone is left out or given"),
    ("de151_label_truncated", "de151", None,
     r"^Thay thế — với người có hành vi nhẹ"),
    ("de46_words_fragment", "de46", None,
     r"^leave too little time to take the steps$"),
    ("de49_vi_operators", "de49", None, r"đơn vị thiếu năng lực"),
    ("de44_vi_dua_trai_nghiem", "de44", None, r"dựa trải nghiệm cũ"),
]


def guards():
    g = {}
    for name, de, st, pat in GUARDS:
        n = 0
        for path, s, sec, rt, slot, r in records(de):
            if st and s != st:
                continue
            if re.search(pat, " ".join([r["en"], r["vi"], r["idea"],
                                        r["title"],
                                        " ".join(r["words"]),
                                        r.get("structure", "")])):
                n += 1
        if de == "de27" and st:
            lab = D[de]["stances"][st]["route_labels"]["body1"][
                "alternative"]
            n += bool(re.search(pat, lab))
        if de == "de151":
            for sv in D[de]["stances"].values():
                for sec in ("body1", "body2"):
                    for lab in sv["route_labels"][sec].values():
                        n += bool(re.search(pat, lab))
        g[name] = n
    g["de46_words_fragment"] = sum(
        "leave too little time to take the steps" in r["words"]
        for _, _, _, _, _, r in records("de46"))
    g["titles_telegraphic_named"] = sum(
        D[de]["title"] in ("Imported Food Causes Local",
                           "Credit Cards Outweigh",
                           "News Irrelevant Waste",
                           "Foreign Films vs Local",
                           "Life Other Planets Spending")
        for de in ("de20", "de71", "de88", "de133", "de146"))
    return g


def exacts():
    # ---------------------------------------------------------- de27
    csr_en = ("Such investments demonstrate corporate social "
              "responsibility and improve a company's public image "
              "in the community.")
    csr_idea = ("Những khoản đầu tư như vậy thể hiện trách nhiệm "
                "xã hội của doanh nghiệp và cải thiện hình ảnh công "
                "chúng của công ty trong cộng đồng.")
    csr_words = ["Such investments demonstrate corporate social "
                 "responsibility"]
    for st, sec, slot in (("largely_agree", "body2", "b2s2"),
                          ("largely_disagree", "body1", "b1s2"),
                          ("completely_agree", "body1", "b1s2")):
        S("de27", st, sec, slot, en=csr_en, idea=csr_idea,
          words=csr_words, routes=["alternative"])
    label("de27", "largely_disagree", "body1", "alternative",
          "Thay thế — công ty lớn cung cấp cơ sở thể thao và sinh "
          "hoạt xã hội mà nhân viên và cư dân không thể tự duy trì "
          "riêng lẻ")

    # --------------------------------------------------------- de114
    S("de114", "default", "body1", "b1s2",
      en="When laws and public services are applied fairly and "
         "economic opportunities are genuinely open, people are "
         "more likely to trust one another and the state.",
      vi="Khi pháp luật và dịch vụ công được áp dụng công bằng và "
         "cơ hội kinh tế thực sự mở, người dân có xu hướng tin "
         "tưởng lẫn nhau và tin vào nhà nước hơn.",
      idea="Lý do trực tiếp: Khi pháp luật và dịch vụ công được áp "
           "dụng công bằng và cơ hội kinh tế thực sự mở, người dân "
           "có xu hướng tin tưởng lẫn nhau và tin vào nhà nước hơn",
      words=["applied fairly",
             "economic opportunities are genuinely open"],
      routes=["editorial_2026_alternative"])

    # --------------------------------------------------------- de120
    S("de120", "largely_agree", "body2", "b2s2",
      en="Requiring graduates to repay the full cost is fair "
         "because the private benefits are theirs, and "
         "income-linked repayment can spread that full amount "
         "over the years when they can afford it.",
      vi="Yêu cầu người tốt nghiệp trả đủ toàn bộ chi phí là công "
         "bằng vì lợi ích cá nhân thuộc về họ, và việc trả theo "
         "thu nhập có thể chia toàn bộ số tiền đó qua những năm "
         "họ đủ khả năng chi trả.",
      idea="Lý do trực tiếp: trả đủ toàn bộ là công bằng vì lợi "
           "ích cá nhân thuộc về người tốt nghiệp, trả theo thu "
           "nhập chia đều toàn bộ số tiền",
      words=["repay the full cost is fair",
             "spread that full amount"],
      routes=["editorial_2026_alternative"])

    # ---------------------------------------------------------- de61
    S("de61", "largely_agree", "body1", "b1_six_a_branch",
      en="Expecting attendance every year can impose different "
         "costs on parents with different schedules.",
      vi="Kỳ vọng tham dự mỗi năm có thể đặt chi phí khác nhau "
         "lên cha mẹ có lịch khác nhau.",
      idea="Cơ chế: Kỳ vọng tham dự mỗi năm có thể đặt chi phí "
           "khác nhau lên cha mẹ có lịch khác nhau (ý chính)",
      words=["Expecting attendance every year",
             "impose different costs"],
      routes=["editorial_2026_alternative"])
    label("de61", "largely_agree", "body1",
          "editorial_2026_alternative",
          "Thay thế — kỳ vọng dự mỗi năm có thể đặt chi phí khác "
          "nhau lên cha mẹ có lịch khác nhau")

    # -------------------------------------------------------- titles
    for de, new in TITLES.items():
        if D[de]["title"] != new:
            D[de]["title"] = new
            changes.append((f"2026.json/{de}/title", "prompt_title"))
            counts["changed_prompt_title"] += 1

    # --------------------------------------------------------- de153
    S("de153", "view_a_stronger", "body2", "b2s1",
      idea="Luận điểm chính: chính phủ nên thường tổ chức đưa đón "
           "cho mọi học sinh vì dịch vụ công cung cấp chuyến đi "
           "đáng tin cậy, nhất quán ở quy mô từng gia đình riêng "
           "lẻ không sánh được")

    # ---------------------------------------------------- alt minors
    # de12: possessive dropped in structure frame (alt branch x3)
    replace_in("de12", "structure",
               "without buying the original [nội dung] hardware",
               "without buying the original [nội dung]'s hardware")
    # de90: over-long alt detail (24 words) shortened (x2)
    for st, sec in (("largely_agree", "body2"),
                    ("largely_disagree", "body1")):
        S("de90", st, sec, sec[0] + sec[-1] + "_six_a_detail",
          en="A teacher can show the group how to raise a concern "
             "about being left out or given an unfair share.",
          vi="Giáo viên có thể chỉ nhóm cách nêu vấn đề khi bị gạt "
             "ra hoặc phải làm phần việc không công bằng.",
          idea="Cụ thể hóa: Giáo viên có thể chỉ nhóm cách nêu vấn "
               "đề khi bị gạt ra hoặc phải làm phần việc không "
               "công bằng (ý chính)",
          words=["raise a concern", "given an unfair share"],
          routes=["editorial_2026_alternative"])
    # de151: truncated route label (x3) + VI
    de151_label = ("Thay thế — kế hoạch có giám sát cho người phạm "
                   "tội nhẹ gắn với vấn đề chưa từng được xử lý")
    for st, sec, route in (("view_b_stronger", "body2",
                            "alternative"),
                           ("integrated", "body2", "alternative"),
                           ("view_a_stronger", "body1",
                            "alternative")):
        label("de151", st, sec, route, de151_label)
    replace_in("de151", ("vi", "idea"),
               "Tuy nhiên, tôi tin các hình phạt thay thế",
               "Tôi tin các hình phạt thay thế")
    replace_in("de151", ("vi", "idea"),
               "xử lý hoàn cảnh liên quan hành vi thay vì",
               "xử lý hoàn cảnh liên quan đến hành vi phạm tội "
               "thay vì")
    # de46: dangling words cue (x2) + subject-mismatch cue (x3)
    words_replace("de46", "leave too little time to take the steps",
                  "too little time to take the steps needed")
    words_replace("de46",
                  "unfulfilling jobs often experience sustained "
                  "frustration",
                  "remain in unfulfilling jobs")
    # de49 VI: inexperienced operators / reduce attendance
    replace_in("de49", ("vi", "idea"),
               "ngăn đơn vị thiếu năng lực khiến người tham gia",
               "ngăn đơn vị vận hành thiếu kinh nghiệm khiến người "
               "tham gia")
    replace_in("de49", ("vi", "idea"),
               "có thể phải giảm số người khi đội",
               "có thể phải giảm số người tham gia khi đội")
    # de44 VI: missing 'vào' / calque (x4 / x2)
    replace_in("de44", ("vi", "idea"),
               "dựa trải nghiệm cũ, giới hạn điều quảng cáo thay "
               "đổi được",
               "dựa vào trải nghiệm trước đó, qua đó giới hạn mức "
               "quảng cáo có thể thay đổi quyết định")
    replace_in("de44", ("vi", "idea"),
               "xây dựng sự quen thuộc tiềm thức",
               "tạo sự quen thuộc trong tiềm thức")
    # guided-negative (handwriting.json negative): VI + title
    neg = H["negative"]
    _set("handwriting.json/negative/intro2", neg["intro2"], "vi",
         neg["intro2"]["vi"].replace(
             "luyện tập quý giá trong tạo hình chữ",
             "luyện tập quý giá trong việc tạo hình chữ"))
    _set("handwriting.json/negative/conclusion", neg["conclusion"],
         "vi", neg["conclusion"]["vi"].replace(
             "cơ hội hữu ích để luyện viết và",
             "cơ hội hữu ích để luyện viết tay và"))
    _set("handwriting.json/negative/b2_six_a_implication",
         neg["b2_six_a_implication"], "title", "Ý nghĩa rộng hơn")


def main():
    before = guards()
    exacts()
    # structure regen + words validation for EN-changed slots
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
    # words cues must sit inside EN everywhere we touched words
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
    print(f"titles rewritten: {counts['changed_prompt_title']}"
          f"/{len(TITLES)} listed, 155 scanned")
    by_field = collections.Counter(f for _, f in changes)
    print(f"slots changed: {len(changes)} {dict(by_field)}")
    for path, field in changes:
        print(f"  {field}: {path}")
    for w in warnings:
        print("WARNING:", w)


if __name__ == "__main__":
    main()
