#!/usr/bin/env python3
"""Round 9 BLOCKING semantic fixes (source 2025/2026 + academic-v2).

Scope (parent tasks, 2026-12-21):
- Tab2: in_sentence term absent from example (exact + corpus scan),
  duplicate examples with mismatched VI / agent.
- 2025: de52 scope narrowing, de56 STEM/maximise, de55 EU coordination
  example, de96 conclusion verdict, de32 proposition shift, de57
  singular/primarily, de72 ideal-subset verdict, tab4 intro/conclusion
  endpoint truncation corpus-wide.
- 2026: de31 view_b self-defeating, de84 integrated no comparison,
  de93 conditional mismatch, de100 paraphrase modal/agent (+ corpus
  paraphrase modal/agent drift), de128 forecast tautology, de129
  outweigh without disadvantage side; analogous integrated-comparison
  (de8/de72/de81/de96) and conditional-outweigh (de18/de141) cases
  found by corpus scan.
Sync academic slots/tab3 example+formula, position/label, tab4 chains.
No commit. Idempotent: exact-match edits find nothing on re-run;
tab4 endpoint rebuild is a no-op once endpoints are full.

Run: python3 fix/round9_blocking.py && python3 fix/cloze_assembly.py \
  && python3 fix/round3_exercises.py && python3 fix/round3b_frames.py \
  && python3 fix/round7_vocab_hints.py && node fix/round8_js_academic.mjs \
  && node check.js
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = {2025: json.loads((ROOT / "2025.json").read_text(encoding="utf-8")),
       2026: json.loads((ROOT / "2026.json").read_text(encoding="utf-8"))}
ACAD = json.loads((ROOT / "academic-v2.json").read_text(encoding="utf-8"))
PROMPTS = {(p["year"], p["id"]): p for p in ACAD["prompts"]}

touched = []
tab4_pairs = {}
positions = {}
labels = {}
tab4_chain_edits = {}   # (year, de, stance, index) -> full chain text
counts = {}


def bump(k, n=1):
    counts[k] = counts.get(k, 0) + n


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
    elif vi is not None:
        if old_vi.rstrip(".") in r["idea"]:
            r["idea"] = r["idea"].replace(old_vi.rstrip("."),
                                          vi.rstrip("."))
        elif en is not None:
            r["idea"] = f"{r.get('title', 'Ý')}: {vi.rstrip('.')}"
    if words is not None:
        r["words"] = words
    else:
        r["words"] = [w for w in r["words"]
                      if w.lower() in r["en"].lower()]
        if not r["words"]:
            tail = re.sub(r"[^A-Za-z' -]", "", r["en"]).split()
            r["words"] = [" ".join(tail[-2:])]
    if structure is not None:
        r["structure"] = structure
    m = re.search(r"cụm then chốt: (.+)\.$", r.get("structure", ""))
    if m and m.group(1).lower() not in r["en"].lower() and r["words"]:
        r["structure"] = r["structure"].replace(
            f"cụm then chốt: {m.group(1)}.",
            f"cụm then chốt: {r['words'][0]}.")
    for w in r["words"]:
        assert w.lower() in r["en"].lower(), (year, de, stance, slot, w,
                                              r["en"])
    assert r["idea"] != r["vi"], (year, de, stance, slot)
    touched.append((year, de, stance, section, route, slot))
    if vi is not None and vi != old_vi:
        add_pair(year, de, old_vi.rstrip("."), vi.rstrip("."))
        add_pair(year, de,
                 old_vi.rstrip(".")[0].lower() + old_vi.rstrip(".")[1:],
                 vi.rstrip(".")[0].lower() + vi.rstrip(".")[1:])
    bump("records")
    return r


def all_records(year, de, stances=None):
    out = []
    for stance, sv in SRC[year][de]["stances"].items():
        if stances and stance not in stances:
            continue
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


def replace_matching(year, de, old_en, en=None, vi=None, idea=None,
                     words=None, structure=None, stances=None):
    n = 0
    for stance, section, route, slot in all_records(year, de, stances):
        if rec(year, de, stance, section, route, slot)["en"] == old_en:
            set_rec(year, de, stance, section, route, slot, en=en, vi=vi,
                    idea=idea, words=words, structure=structure)
            n += 1
    if n:
        bump(f"replace:{year}{de}", n)
    return n


def phrase_replace(year, de, en_pairs=(), vi_pairs=(), stances=None):
    for stance, section, route, slot in all_records(year, de, stances):
        r = rec(year, de, stance, section, route, slot)
        en, vi, idea = r["en"], r["vi"], r["idea"]
        for a, b in en_pairs:
            en = en.replace(a, b)
        for a, b in vi_pairs:
            vi = vi.replace(a, b)
            idea = idea.replace(a, b)
        if en != r["en"] or vi != r["vi"]:
            set_rec(year, de, stance, section, route, slot,
                    en=en if en != r["en"] else None,
                    vi=vi if vi != r["vi"] else None,
                    idea=idea if idea != r["idea"] else None)


def set_position(year, de, stance, pos=None, label=None):
    if pos is not None:
        positions[(year, de, stance)] = pos
    if label is not None:
        labels[(year, de, stance)] = label


def vocab(year, de, idx, en=None, vi=None):
    v = PROMPTS[(year, de)]["tab2_vocabulary"][idx]
    if en is not None and v["example_en"] != en:
        v["example_en"] = en
        bump("vocab")
    if vi is not None and v["example_vi"] != vi:
        v["example_vi"] = vi
        bump("vocab_vi")


def paraphrase(year, de, idx, en=None, vi=None, note=None,
               sync_intro1=True):
    para = PROMPTS[(year, de)]["tab1_paraphrase"]["paraphrases"][idx]
    old_en = para["en"]
    changed = False
    for key, val in (("en", en), ("vi", vi), ("note", note)):
        if val is not None and para[key] != val:
            para[key] = val
            changed = True
    if changed:
        bump("paraphrase")
    if sync_intro1 and en is not None and old_en != en:
        # intro1 slots that copied the old paraphrase follow it
        replace_matching(year, de, old_en, en=en, vi=para["vi"],
                         idea="Diễn đạt lại đề: "
                              + para["vi"].rstrip("."))


# =====================================================================
# TAB2: term absent from example / duplicate example with mismatched VI
# =====================================================================
vocab(2026, "de19", 0,
      "Cultural exchange through student visits and joint festivals can "
      "deepen mutual understanding without requiring either country to "
      "abandon its traditions.",
      "Giao lưu văn hóa qua các chuyến thăm của học sinh và lễ hội chung "
      "có thể làm sâu sắc hiểu biết lẫn nhau mà không đòi hỏi nước nào "
      "phải từ bỏ truyền thống của mình.")
vocab(2026, "de19", 6,
      "Regular contact between traders and students can build mutual "
      "understanding, making disagreements easier to discuss calmly.",
      "Tiếp xúc thường xuyên giữa thương nhân và học sinh có thể xây "
      "dựng hiểu biết lẫn nhau, giúp các bất đồng dễ được bàn bạc bình "
      "tĩnh hơn.")
vocab(2026, "de19", 10,
      "Small producers can use international trade fairs to find "
      "sustainable markets for distinctive local products.",
      "Nhà sản xuất nhỏ có thể dùng hội chợ thương mại quốc tế để tìm "
      "thị trường bền vững cho sản phẩm địa phương đặc trưng.")
vocab(2026, "de8", 11,
      "Supporters of the first view argue that job satisfaction matters "
      "because meaningful work can sustain motivation over many years.",
      "Người ủng hộ quan điểm thứ nhất lập luận rằng sự hài lòng trong "
      "công việc quan trọng vì công việc có ý nghĩa có thể duy trì động "
      "lực trong nhiều năm.")
# de8: VI named first/second view where EN names the agent instead
vocab(2026, "de8", 4, vi="Người ưu tiên an toàn việc làm lập luận rằng "
      "có việc làm lâu dài quan trọng vì thu nhập ổn định bảo vệ mọi "
      "người khỏi bất ổn tài chính nghiêm trọng.")
vocab(2026, "de8", 6, vi="Người ưu tiên hài lòng trong công việc lập "
      "luận rằng sự hài lòng trong công việc quan trọng vì công việc có "
      "ý nghĩa có thể duy trì động lực trong nhiều năm.")
vocab(2026, "de8", 7, vi="Người ưu tiên an toàn việc làm lập luận rằng "
      "có việc làm lâu dài quan trọng vì thu nhập ổn định bảo vệ mọi "
      "người khỏi bất ổn tài chính nghiêm trọng.")
vocab(2026, "de12", 6,
      "The opportunity cost of an expensive space mission is the "
      "hospital equipment or school repairs that the same public money "
      "cannot then fund.",
      "Chi phí cơ hội của một sứ mệnh không gian tốn kém là trang thiết "
      "bị bệnh viện hoặc việc sửa chữa trường học mà cùng khoản ngân "
      "sách công đó không còn chi trả được.")
vocab(2026, "de12", 11,
      "Public funds spent on space exploration cannot simultaneously be "
      "used to repair schools or expand basic health services.",
      "Ngân sách công chi cho khám phá vũ trụ không thể đồng thời dùng "
      "để sửa trường học hay mở rộng dịch vụ y tế cơ bản.")
vocab(2025, "de50", 3,
      "An e-book can be distributed to many readers without printing or "
      "shipping physical copies.",
      "Sách điện tử có thể được phân phối tới nhiều độc giả mà không "
      "cần in ấn hay vận chuyển bản giấy.")
vocab(2025, "de50", 2,
      "Electronic storage allows a whole library of writing to be kept "
      "on one small device.",
      "Lưu trữ điện tử cho phép giữ cả một thư viện văn bản trên một "
      "thiết bị nhỏ.")
vocab(2026, "de17", 0,
      "Good international relations matter more than ever because "
      "today's global problems demand collective action at a speed and "
      "scale that earlier, more localised crises rarely required.")
vocab(2026, "de63", 3,
      "Credible enforcement makes penalties a real deterrent rather "
      "than a threat that offenders can ignore.",
      "Thực thi đáng tin cậy khiến hình phạt thành biện pháp răn đe "
      "thật sự thay vì lời đe dọa mà người phạm tội có thể phớt lờ.")
# expansion items whose example dropped/reversed the term
vocab(2025, "de39", 8,
      "Predictable road behaviour by drivers and cyclists reduces "
      "confusion at junctions.",
      "Hành vi giao thông dễ dự đoán của người lái xe và người đi xe "
      "đạp làm giảm nhầm lẫn tại các nút giao.")
vocab(2026, "de35", 1,
      "Young people should be free to pursue a career they value.",
      "Người trẻ nên được tự do theo đuổi một nghề họ coi trọng.")
vocab(2026, "de52", 11,
      "Parents may struggle to absorb a cost such as a sudden rise in "
      "childcare fees.",
      "Cha mẹ có thể chật vật gánh một chi phí như khoản tăng đột ngột "
      "của phí chăm sóc trẻ.")
vocab(2026, "de59", 11,
      "A traceable error in an automated decision can be identified and "
      "corrected.",
      "Một lỗi truy vết được nguyên nhân trong quyết định tự động có "
      "thể được xác định và sửa chữa.")
vocab(2026, "de76", 1,
      "An international language can reduce communication costs between "
      "countries.",
      "Một ngôn ngữ quốc tế có thể giảm chi phí giao tiếp giữa các "
      "quốc gia.")
vocab(2026, "de102", 11,
      "They should be banned from taking part in sports competitions.",
      "Họ nên bị cấm tham gia các cuộc thi thể thao.")
vocab(2026, "de107", 8,
      "Meeting neighbours regularly can create a sense of belonging.",
      "Gặp gỡ hàng xóm thường xuyên có thể tạo cảm giác thuộc về.")
vocab(2026, "de114", 2,
      "Predictable rules help people plan their lives with confidence.",
      "Quy tắc có thể dự đoán giúp mọi người hoạch định cuộc sống một "
      "cách tự tin.")
vocab(2026, "de115", 10,
      "Seeing the total cost of a trip helps travellers budget "
      "realistically.",
      "Thấy tổng chi phí của chuyến đi giúp du khách lập ngân sách sát "
      "thực tế.")
# duplicate example_en with mismatched / agent-shifted VI
vocab(2025, "de38", 1, vi="An toàn giao thông đường bộ cần cách tiếp "
      "cận toàn diện.")
vocab(2025, "de38", 11, vi="An toàn giao thông đường bộ cần cách tiếp "
      "cận toàn diện.")
vocab(2026, "de6", 9, vi="Người không đủ khả năng chi trả nhà ở cần "
      "được hỗ trợ hiệu quả, nhưng cam kết cấp nhà miễn phí cho mọi "
      "trường hợp khó có thể biện minh khi chi phí bảo trì gây áp lực "
      "ngân sách và nhà phù hợp có thể không có ở nơi gia đình cần.")
for de, idx, vi in [
    ("de132", 6, "Người phê phán tăng trưởng không kiểm soát cho rằng "
     "tăng trưởng không kiểm soát có thể gây hại môi trường khi sản "
     "lượng cao hơn phụ thuộc vào nhiên liệu hóa thạch, khai thác tài "
     "nguyên và chuyển đổi đất."),
    ("de132", 7, "Người phê phán tăng trưởng không kiểm soát cho rằng "
     "tăng trưởng không kiểm soát có thể gây hại môi trường khi sản "
     "lượng cao hơn phụ thuộc vào nhiên liệu hóa thạch, khai thác tài "
     "nguyên và chuyển đổi đất."),
    ("de133", 11, "Người ủng hộ sản xuất phim và truyền hình trong "
     "nước cho rằng sản xuất trong nước quan trọng vì phim và truyền "
     "hình giúp gìn giữ ngôn ngữ, câu chuyện và góc nhìn địa phương."),
    ("de140", 7, "Người nhấn mạnh tham vọng cá nhân trong giáo dục cho "
     "rằng giáo dục cũng nên giúp cá nhân theo đuổi tham vọng riêng vì "
     "người học khác nhau về thế mạnh, sở thích và quan niệm về cuộc "
     "sống đáng giá."),
]:
    vocab(2026, de, idx, vi=vi)
for idx in (0, 10, 11):
    vocab(2026, "de137", idx, vi="Người phê phán sự đồng nhất toàn cầu "
          "cho rằng sự đồng nhất toàn cầu có thể làm suy yếu kinh tế và "
          "văn hóa địa phương khi doanh nghiệp nhỏ đặc trưng bị chuỗi "
          "lớn thay thế.")

# =====================================================================
# 2025 de52 completely_agree: broaden from excessive/mobile use back to
# communication technology in general, weighing its advantages
# =====================================================================
replace_matching(
    2025, "de52",
    "Communication technology can reduce the quality of face-to-face "
    "relationships when people check devices instead of responding to "
    "those around them.",
    en="Communication technology can reduce the quality of face-to-face "
       "relationships when constant messages, calls and online feeds "
       "compete with the people who are physically present.",
    vi="Công nghệ truyền thông có thể làm giảm chất lượng các mối quan "
       "hệ trực tiếp khi tin nhắn, cuộc gọi và nguồn tin trực tuyến "
       "liên tục cạnh tranh với những người đang có mặt.",
    words=["face-to-face relationships", "physically present"],
    stances={"completely_agree"})
replace_matching(
    2025, "de52",
    "At family meals or during conversations, repeated phone checking "
    "can make others feel ignored and reduce meaningful exchanges.",
    en="At family meals or during conversations, repeatedly turning to "
       "messages or feeds can make others feel ignored and reduce "
       "meaningful exchanges.",
    vi="Trong bữa ăn gia đình hoặc lúc trò chuyện, việc liên tục quay "
       "sang tin nhắn hay nguồn tin trực tuyến có thể khiến người khác "
       "cảm thấy bị phớt lờ và làm giảm những trao đổi có ý nghĩa.",
    words=["make others feel ignored"],
    stances={"completely_agree"})
replace_matching(
    2025, "de52",
    "Even when mobile platforms help people stay connected, "
    "communication technology can undermine their relationships or "
    "sense of well-being.",
    en="Communication technology plainly helps people coordinate work "
       "and stay in touch across distance, but that convenience is "
       "outweighed when the same channels repeatedly displace "
       "undivided attention from family and friends.",
    vi="Công nghệ truyền thông rõ ràng giúp con người phối hợp công "
       "việc và giữ liên lạc qua khoảng cách, nhưng sự tiện lợi đó bị "
       "vượt qua khi chính các kênh ấy liên tục lấn át sự chú ý trọn "
       "vẹn dành cho gia đình và bạn bè.",
    words=["stay in touch across distance", "undivided attention"],
    stances={"completely_agree"})
replace_matching(
    2025, "de52",
    "Frequent mobile notifications can also undermine sustained "
    "concentration and reduce the quality of work or study.",
    en="Frequent notifications from messaging, email and social "
       "platforms can also undermine sustained concentration and "
       "reduce the quality of work or study.",
    vi="Thông báo liên tục từ các nền tảng nhắn tin, thư điện tử và "
       "mạng xã hội cũng có thể làm giảm khả năng tập trung kéo dài và "
       "chất lượng làm việc hoặc học tập.",
    words=["sustained concentration"],
    stances={"completely_agree"})
replace_matching(
    2025, "de52",
    "These accumulated losses in attention may outweigh the "
    "convenience of being reachable at every moment.",
    en="These accumulated losses in attention and recovery time "
       "outweigh the advantage of being reachable at every moment, "
       "because the same reachability is what keeps interrupting "
       "concentrated work and rest.",
    vi="Những tổn thất tích lũy về khả năng tập trung và thời gian "
       "phục hồi này vượt lợi ích của việc luôn có thể được liên hệ "
       "bất cứ lúc nào, vì chính khả năng liên hệ thường trực ấy liên "
       "tục làm gián đoạn công việc tập trung và nghỉ ngơi.",
    words=["reachable at every moment"],
    stances={"completely_agree"})
phrase_replace(
    2025, "de52",
    en_pairs=[
        ("repeatedly checks a phone throughout dinner",
         "repeatedly checks messages throughout dinner"),
        ("Mobile devices make it easy to continue conversations with "
         "absent contacts",
         "Messaging and email make it easy to continue conversations "
         "with absent contacts"),
        ("they may start checking their devices in anticipation",
         "they may start checking their messages in anticipation"),
        ("check a screen", "check incoming messages"),
    ],
    vi_pairs=[
        ("công nghệ truyền thông di động", "công nghệ truyền thông"),
        ("liên tục kiểm tra điện thoại trong suốt bữa tối",
         "liên tục kiểm tra tin nhắn trong suốt bữa tối"),
        ("Thiết bị di động giúp mọi người dễ tiếp tục trò chuyện",
         "Nhắn tin và thư điện tử giúp mọi người dễ tiếp tục trò chuyện"),
        ("chủ động kiểm tra thiết bị để chờ tin mới",
         "chủ động kiểm tra tin nhắn để chờ tin mới"),
        ("rời mắt để xem màn hình", "rời mắt để xem tin nhắn đến"),
        ("việc sử dụng quá mức vẫn", "công nghệ truyền thông vẫn"),
        ("nền tảng di động", "nền tảng số"),
    ],
    stances={"completely_agree"})

# =====================================================================
# 2025 de56 completely_agree: scientific research, not STEM; no
# absolute maximise claim
# =====================================================================
replace_matching(
    2025, "de56",
    "Fields such as medicine, engineering, and computer science drive "
    "innovation, save lives, and fuel economic growth.",
    en="Scientific research across fields such as medicine, "
       "agriculture, environmental science and engineering can drive "
       "innovation, save lives and support economic growth.",
    vi="Nghiên cứu khoa học trong các lĩnh vực như y học, nông "
       "nghiệp, khoa học môi trường và kỹ thuật có thể thúc đẩy đổi "
       "mới, cứu sống và hỗ trợ tăng trưởng kinh tế.",
    words=["Scientific research", "economic growth"],
    stances={"completely_agree"})
replace_matching(
    2025, "de56",
    "By directing limited funds towards STEM fields, governments can "
    "maximise the social return on public investment.",
    en="By directing limited funds towards scientific research, "
       "governments can concentrate scarce money on work with a "
       "comparatively large and measurable public return, rather than "
       "spreading it so thinly that urgent studies cannot be "
       "completed.",
    vi="Bằng cách hướng ngân sách hạn chế vào nghiên cứu khoa học, "
       "chính phủ có thể tập trung nguồn tiền khan hiếm vào những công "
       "trình có lợi ích công tương đối lớn và đo lường được, thay vì "
       "rải quá mỏng đến mức các nghiên cứu cấp thiết không thể hoàn "
       "thành.",
    words=["scientific research", "measurable public return"],
    stances={"completely_agree"})
replace_matching(
    2025, "de56",
    "Concentrating a larger share of scarce research funding in STEM "
    "could accelerate medical and technological advances with clear "
    "public benefits.",
    en="Reserving scarce research funding for scientific research "
       "could accelerate advances in health, food production, energy "
       "and environmental protection that have clear public benefits.",
    vi="Dành riêng ngân sách nghiên cứu khan hiếm cho nghiên cứu khoa "
       "học có thể đẩy nhanh các tiến bộ về y tế, sản xuất lương "
       "thực, năng lượng và bảo vệ môi trường mang lại lợi ích công rõ "
       "ràng.",
    words=["scientific research", "public benefits"],
    stances={"completely_agree"})

# =====================================================================
# 2025 de55: body1 must present View A (single global legal system),
# not mere coordination (EU example / harmonising)
# =====================================================================
replace_matching(
    2025, "de55",
    "For example, shared EU rules on cross-border trade illustrate how "
    "legal coordination can reduce uncertainty, even though the Union "
    "does not operate under one uniform legal code.",
    en="For example, if one global commercial code governed "
       "cross-border contracts, a seller and buyer in different "
       "countries would know in advance which rules on payment, "
       "delivery and liability applied to their agreement.",
    vi="Chẳng hạn, nếu một bộ luật thương mại toàn cầu duy nhất điều "
       "chỉnh các hợp đồng xuyên biên giới, người bán và người mua ở "
       "hai nước khác nhau sẽ biết trước những quy tắc nào về thanh "
       "toán, giao hàng và trách nhiệm áp dụng cho thỏa thuận của họ.",
    words=["one global commercial code", "cross-border contracts"])
replace_matching(
    2025, "de55",
    "By harmonising laws on trade, contracts, and intellectual "
    "property, a unified framework could reduce disputes and "
    "facilitate international cooperation.",
    en="A single legal system covering trade, contracts and "
       "intellectual property would replace conflicting national "
       "rules with one set of standards, reducing disputes and "
       "facilitating international cooperation.",
    vi="Một hệ thống pháp luật duy nhất bao phủ thương mại, hợp đồng "
       "và sở hữu trí tuệ sẽ thay các quy tắc quốc gia xung đột bằng "
       "một bộ tiêu chuẩn chung, làm giảm tranh chấp và tạo thuận lợi "
       "cho hợp tác quốc tế.",
    words=["A single legal system", "one set of standards"])
replace_matching(
    2025, "de55",
    "Common minimum legal protections could make it easier to pursue "
    "abuses that cross national borders.",
    en="A single global code could also set the same legal "
       "protections everywhere, making it easier to pursue abuses "
       "that cross national borders.",
    vi="Một bộ luật toàn cầu duy nhất cũng có thể đặt ra cùng những "
       "bảo đảm pháp lý ở mọi nơi, giúp xử lý vi phạm vượt biên giới "
       "quốc gia dễ hơn.",
    words=["A single global code"])

# =====================================================================
# 2025 de96 default: conclusion restates the negative verdict; support
# is a condition for limiting harm, not a replacement verdict
# =====================================================================
replace_matching(
    2025, "de96",
    "On balance, AI's productivity gains should be accompanied by "
    "realistic support for displaced workers; otherwise, rapid "
    "automation can deepen unemployment and inequality.",
    en="Overall, this is a negative development: although AI raises "
       "productivity, it is displacing workers faster than many can "
       "retrain, so realistic support for displaced workers is "
       "necessary to limit unemployment and inequality, but the need "
       "for such support does not make the overall change positive.",
    vi="Nhìn chung, đây là một sự phát triển tiêu cực: dù AI nâng cao "
       "năng suất, nó đang thay thế người lao động nhanh hơn khả năng "
       "đào tạo lại của nhiều người, vì vậy hỗ trợ thực tế cho người "
       "bị thay thế là cần thiết để hạn chế thất nghiệp và bất bình "
       "đẳng, nhưng nhu cầu hỗ trợ đó không khiến thay đổi này nhìn "
       "chung thành tích cực.",
    words=["negative development", "displacing workers"],
    stances={"default"})

# =====================================================================
# 2025 de32 largely_disagree: restore the proposition (large
# companies use sports events to promote their products); drop the
# major/harms strengthening in tab1
# =====================================================================
paraphrase(2025, "de32", 1,
           en="It is sometimes argued that using sports events to "
              "promote products has a negative impact on sport itself.",
           vi="Đôi khi người ta cho rằng việc dùng sự kiện thể thao để "
              "quảng bá sản phẩm tác động tiêu cực đến chính thể thao.",
           note="Đổi cấu trúc danh hóa; giữ chủ thể ngầm là các công "
                "ty lớn dùng sự kiện thể thao để quảng bá sản phẩm, "
                "không thêm major và không mạnh hóa thành harms.")
set_position(2025, "de32", "largely_disagree",
             pos="Dù thừa nhận quảng bá sản phẩm qua sự kiện thể thao "
                 "có thể tạo rủi ro, tôi phần lớn không đồng ý rằng "
                 "việc các công ty lớn dùng sự kiện thể thao để quảng "
                 "bá sản phẩm tác động tiêu cực đến thể thao nói "
                 "chung, vì khoản tiền họ trả cho quyền quảng bá cung "
                 "cấp nguồn lực quan trọng cho thể thao.",
             label="Không đồng ý phần lớn: quảng bá sản phẩm của công "
                   "ty lớn hỗ trợ thể thao")
replace_matching(
    2025, "de32",
    "A common argument is that using sports events to promote "
    "products has a negative impact on sport.",
    en="Some people think that the use of sports events by large companies "
       "to promote their products has a negative impact on sport.",
    vi="Một số người cho rằng việc các công ty lớn dùng sự kiện thể "
       "thao để quảng bá sản phẩm tác động tiêu cực đến thể thao.",
    words=["large companies", "promote their products"],
    stances={"largely_disagree"})
replace_matching(
    2025, "de32",
    "While I acknowledge that commercialisation can create risks, I "
    "largely disagree that it has a negative impact on sport overall, "
    "because corporate sponsorship provides important financial "
    "resources.",
    en="While I acknowledge that product promotion can create risks, "
       "I largely disagree that the use of sports events by large companies "
       "to promote their products has a negative impact on sport "
       "overall, because the fees they pay for promotional rights "
       "provide important financial resources.",
    vi="Dù thừa nhận quảng bá sản phẩm có thể tạo rủi ro, tôi phần "
       "lớn không đồng ý rằng việc các công ty lớn dùng sự kiện thể "
       "thao để quảng bá sản phẩm tác động tiêu cực đến thể thao nói "
       "chung, vì khoản tiền họ trả cho quyền quảng bá cung cấp nguồn "
       "lực tài chính quan trọng.",
    words=["I largely disagree", "large companies",
           "promote their products"],
    stances={"largely_disagree"})
replace_matching(
    2025, "de32",
    "Critics argue that corporate sponsorship can undermine the "
    "integrity and spirit of competitive sports.",
    en="Critics argue that large companies promoting their products "
       "at sports events can undermine the integrity and spirit of "
       "competitive sport.",
    vi="Các nhà phê bình cho rằng việc các công ty lớn quảng bá sản "
       "phẩm tại sự kiện thể thao có thể làm xói mòn tính chính trực "
       "và tinh thần của thể thao cạnh tranh.",
    words=["large companies", "promoting their products"],
    stances={"largely_disagree"})
replace_matching(
    2025, "de32",
    "However, I largely disagree because, when properly managed, "
    "corporate sponsorship can provide substantial financial support "
    "for sport.",
    en="However, I largely disagree because, when promotional rights "
       "are properly managed, the fees large companies pay to promote "
       "their products at sports events can provide substantial "
       "financial support for sport.",
    vi="Tuy nhiên, tôi phần lớn không đồng ý vì khi quyền quảng bá "
       "được quản lý phù hợp, khoản tiền các công ty lớn trả để quảng "
       "bá sản phẩm tại sự kiện thể thao có thể mang lại nguồn lực "
       "tài chính đáng kể cho thể thao.",
    words=["I largely disagree", "large companies",
           "promote their products"],
    stances={"largely_disagree"})
replace_matching(
    2025, "de32",
    "Overall, I largely disagree that corporate sponsorship has a "
    "negative impact on sport: it provides vital resources for "
    "competitions, training facilities and young athletes, although "
    "commercialisation creates risks that safeguards must control.",
    en="Overall, I largely disagree that the use of sports events "
       "by large companies to promote their products has a negative "
       "impact "
       "on sport: the promotional fees provide important resources "
       "for competitions, training facilities and young athletes, "
       "although the risks to integrity need safeguards.",
    vi="Nhìn chung, tôi phần lớn không đồng ý rằng việc các công ty "
       "lớn dùng sự kiện thể thao để quảng bá sản phẩm tác động tiêu "
       "cực đến thể thao: phí quảng bá cung cấp nguồn lực quan trọng "
       "cho giải đấu, cơ sở huấn luyện và vận động viên trẻ, dù rủi "
       "ro đối với tính chính trực cần biện pháp bảo vệ.",
    words=["I largely disagree", "large companies",
           "promote their products"],
    stances={"largely_disagree"})
replace_matching(
    2025, "de32",
    "Better facilities and athlete development can raise sporting "
    "standards and improve the quality of major competitions.",
    en="Better facilities and athlete development can raise sporting "
       "standards and improve the quality of competitions.",
    vi="Cơ sở vật chất tốt hơn và việc phát triển vận động viên có "
       "thể nâng cao tiêu chuẩn chuyên môn và chất lượng của các giải "
       "đấu.",
    stances={"largely_disagree"})
replace_matching(
    2025, "de32",
    "The Olympic Games and the FIFA World Cup rely heavily on "
    "sponsorship from major global brands.",
    en="Large companies promote their products at events such as the "
       "Olympic Games and the FIFA World Cup, and the fees they pay "
       "help fund those competitions.",
    vi="Các công ty lớn quảng bá sản phẩm tại những sự kiện như Thế "
       "vận hội Olympic và FIFA World Cup, và khoản tiền họ trả giúp "
       "tài trợ cho các giải đấu đó.",
    words=["Large companies", "promote their products"],
    stances={"largely_disagree"})
replace_matching(
    2025, "de32",
    "A community tournament might be able to hire referees and "
    "provide medical cover after a local company funds the event.",
    en="A community tournament might be able to hire referees and "
       "provide medical cover after a large company pays to promote "
       "its products at the event.",
    vi="Một giải đấu cộng đồng có thể thuê trọng tài và bố trí hỗ trợ "
       "y tế sau khi một công ty lớn trả tiền để quảng bá sản phẩm tại "
       "giải.",
    words=["large company", "promote its products"],
    stances={"largely_disagree"})

# =====================================================================
# 2025 de57 disagree: singular an organisation, replacement
# proposition, no primarily split
# =====================================================================
set_position(2025, "de57", "disagree",
             pos="Hợp tác quốc tế thiết yếu nhưng một tổ chức quốc tế "
                 "duy nhất không nên thay thế trách nhiệm của mỗi "
                 "chính phủ quốc gia, vì chính phủ có thẩm quyền và "
                 "hiểu biết địa phương để thực thi tại chỗ.")
replace_matching(
    2025, "de57",
    "While international cooperation is essential for global issues "
    "like climate change, I disagree that an international "
    "organisation should replace national responsibility, as "
    "governments remain best positioned to enforce environmental "
    "policies locally.",
    en="While international cooperation is essential for global "
       "issues like climate change, I disagree that solving "
       "environmental problems should be the responsibility of an "
       "international organisation rather than each national "
       "government, because governments have the authority and local "
       "knowledge to enforce environmental policies.",
    vi="Dù hợp tác quốc tế thiết yếu đối với những vấn đề toàn cầu "
       "như biến đổi khí hậu, tôi không đồng ý rằng giải quyết các "
       "vấn đề môi trường nên là trách nhiệm của một tổ chức quốc tế "
       "thay vì mỗi chính phủ quốc gia, vì chính phủ có thẩm quyền và "
       "hiểu biết địa phương để thực thi chính sách môi trường.",
    words=["an international organisation",
           "rather than each national government"],
    stances={"disagree"})
replace_matching(
    2025, "de57",
    "Supporters of international organisations argue that "
    "international organisations are uniquely positioned to "
    "coordinate global responses to environmental crises.",
    en="Supporters of this view argue that an international "
       "organisation is uniquely positioned to coordinate a global "
       "response to environmental crises.",
    vi="Người ủng hộ quan điểm này cho rằng một tổ chức quốc tế có "
       "vị thế đặc biệt để điều phối phản ứng toàn cầu trước các "
       "khủng hoảng môi trường.",
    words=["an international organisation"],
    stances={"disagree"})
replace_matching(
    2025, "de57",
    "However, I disagree that international bodies should replace "
    "national responsibility, as governments have the authority and "
    "local knowledge to enforce real change.",
    en="However, I disagree that an international organisation "
       "should take over responsibility from each national "
       "government, as governments have the authority and local "
       "knowledge to enforce real change.",
    vi="Tuy nhiên, tôi không đồng ý rằng một tổ chức quốc tế nên "
       "tiếp nhận trách nhiệm thay mỗi chính phủ quốc gia, vì chính "
       "phủ có thẩm quyền và hiểu biết địa phương để thực thi thay "
       "đổi thực sự.",
    words=["an international organisation",
           "each national government"],
    stances={"disagree"})
replace_matching(
    2025, "de57",
    "National governments can pass laws, regulate industries, and "
    "allocate budgets in ways that international organisations "
    "cannot.",
    en="National governments can pass laws, regulate industries and "
       "allocate budgets in ways that a single international "
       "organisation cannot.",
    vi="Chính phủ quốc gia có thể thông qua luật, điều chỉnh ngành "
       "công nghiệp và phân bổ ngân sách theo cách mà một tổ chức "
       "quốc tế duy nhất không thể.",
    words=["a single international organisation"],
    stances={"disagree"})
replace_matching(
    2025, "de57",
    "National governments should remain primarily responsible, as "
    "they have the authority, local knowledge, and accountability to "
    "enforce effective change, even though international cooperation "
    "is essential for global environmental issues.",
    en="Solving environmental problems should therefore remain the "
       "responsibility of each national government rather than an "
       "international organisation, because governments have the "
       "authority, local knowledge and accountability to enforce "
       "effective change, even though international cooperation is "
       "essential for global environmental issues.",
    vi="Vì vậy, giải quyết các vấn đề môi trường nên vẫn là trách "
       "nhiệm của mỗi chính phủ quốc gia thay vì một tổ chức quốc tế, "
       "vì chính phủ có thẩm quyền, hiểu biết địa phương và trách "
       "nhiệm giải trình để thực thi thay đổi hiệu quả, dù hợp tác "
       "quốc tế thiết yếu đối với những vấn đề môi trường toàn cầu.",
    words=["each national government",
           "rather than an international organisation"],
    stances={"disagree"})
phrase_replace(
    2025, "de57",
    en_pairs=[("international bodies may overlook",
               "an international organisation may overlook")],
    vi_pairs=[("các tổ chức quốc tế có thể bỏ qua",
               "một tổ chức quốc tế có thể bỏ qua")],
    stances={"disagree"})

# =====================================================================
# 2025 de72 default: weigh the actual trend (including bad examples);
# predominance, not an ideal genuine-talent subset
# =====================================================================
set_position(2025, "de72", "default",
             pos="Xu hướng này phần lớn tích cực: người trẻ chủ yếu "
                 "ngưỡng mộ thành tích và kỹ năng nhìn thấy được của "
                 "người nổi tiếng, còn hành vi xấu của một số nhân "
                 "vật thường bị phê phán công khai nên ảnh hưởng bắt "
                 "chước hẹp hơn lợi ích động lực mà đa số người hâm "
                 "mộ nhận được.",
             label="Phần lớn tích cực")
replace_matching(
    2025, "de72",
    "While uncritical admiration of media personalities and sports "
    "stars can have negative effects, I believe this trend is largely "
    "positive when young people admire figures for genuine talent and "
    "positive contributions, rather than blind worship.",
    en="Although some admired figures set a poor example, I believe "
       "this trend is largely positive overall, because young people "
       "mainly admire visible achievement and skill, while misconduct "
       "by a minority of celebrities is usually criticised publicly "
       "rather than simply copied.",
    vi="Dù một số nhân vật được ngưỡng mộ nêu gương xấu, tôi tin xu "
       "hướng này nhìn chung phần lớn là tích cực, vì người trẻ chủ "
       "yếu ngưỡng mộ thành tích và kỹ năng nhìn thấy được, trong khi "
       "hành vi sai trái của một thiểu số người nổi tiếng thường bị "
       "phê phán công khai chứ không đơn giản được bắt chước.",
    words=["largely positive overall", "mainly admire"],
    stances={"default"})
replace_matching(
    2025, "de72",
    "However, I believe this trend is largely positive when young "
    "people admire celebrities for genuine talent and positive "
    "contributions.",
    en="However, the trend is largely positive in practice because "
       "admiration usually attaches first to what a performer or "
       "athlete can demonstrably do, and that is the part most young "
       "fans try to copy.",
    vi="Tuy nhiên, xu hướng này trong thực tế phần lớn là tích cực "
       "vì sự ngưỡng mộ thường gắn trước hết với điều một nghệ sĩ "
       "hoặc vận động viên chứng minh được bằng năng lực, và đó là "
       "phần đa số người hâm mộ trẻ cố gắng bắt chước.",
    words=["largely positive in practice", "usually attaches"],
    stances={"default"})
replace_matching(
    2025, "de72",
    "That discipline can carry over into schoolwork or training, "
    "where steady effort matters more than talent alone.",
    en="Bad examples do cause real harm, but they are the minority "
       "case: misconduct typically brings public criticism, lost "
       "sponsors or legal consequences, which teach most young "
       "followers to separate the achievement they admire from the "
       "behaviour they should reject, so the motivating effect "
       "reaches far more young people than the imitation of "
       "misconduct does.",
    vi="Gương xấu đúng là gây hại thật, nhưng đó là trường hợp thiểu "
       "số: hành vi sai trái thường dẫn tới phê phán công khai, mất "
       "nhà tài trợ hoặc hậu quả pháp lý, điều dạy đa số người theo "
       "dõi trẻ phân biệt thành tích họ ngưỡng mộ với hành vi họ nên "
       "bác bỏ, vì vậy tác động tạo động lực đến với nhiều người trẻ "
       "hơn nhiều so với việc bắt chước hành vi sai trái.",
    words=["minority case", "far more young people"],
    stances={"default"})
replace_matching(
    2025, "de72",
    "Admiration for public figures is positive when it centres on "
    "genuine achievement rather than uncritical celebrity worship.",
    en="Overall, young people's admiration for media personalities "
       "and sports stars is a largely positive development: the "
       "motivation most fans draw from visible achievement outweighs "
       "the narrower harm done when a minority copy the poor "
       "behaviour of some figures.",
    vi="Nhìn chung, sự ngưỡng mộ của người trẻ đối với nhân vật "
       "truyền thông và ngôi sao thể thao là một sự phát triển phần "
       "lớn tích cực: động lực đa số người hâm mộ rút ra từ thành "
       "tích nhìn thấy được vượt tác hại hẹp hơn khi một thiểu số "
       "bắt chước hành vi xấu của một số nhân vật.",
    words=["largely positive development", "outweighs"],
    stances={"default"})

# =====================================================================
# 2026 de31 view_b_stronger: defend View B consistently (women
# unsuitable for an equal, fully deployable role), instead of a
# conditional View A conclusion
# =====================================================================
set_position(2026, "de31", "view_b_stronger",
             pos="Quan điểm B mạnh hơn: phụ nữ không phù hợp với vai "
                 "trò ngang bằng, sẵn sàng triển khai đầy đủ trong "
                 "cảnh sát và quân đội, vì mọi thành viên đều có thể "
                 "phải đảm nhiệm nhiệm vụ thể chất cực đoan không dự "
                 "đoán trước và bài kiểm tra cá nhân không đo được "
                 "khả năng duy trì hiệu quả đó.")
replace_matching(
    2026, "de31",
    "Although many duties depend on judgement, discipline and "
    "technical skill rather than maximum strength, I believe women "
    "are less suited as a group to roles where extreme physical "
    "demands are essential, because sustained performance under "
    "combat conditions is exactly what individual tests measure "
    "least well.",
    en="Although many individual duties depend on judgement, "
       "discipline and technical skill, I believe the second view is "
       "stronger: women are unsuitable for an equal role in a "
       "country's police or military forces, because every member "
       "must remain deployable for extreme physical tasks that "
       "cannot be predicted or tested in advance.",
    vi="Dù nhiều nhiệm vụ riêng lẻ phụ thuộc vào phán đoán, kỷ luật "
       "và kỹ năng kỹ thuật, tôi tin quan điểm thứ hai mạnh hơn: phụ "
       "nữ không phù hợp với vai trò ngang bằng trong lực lượng cảnh "
       "sát hay quân đội của một quốc gia, vì mọi thành viên đều "
       "phải sẵn sàng triển khai cho những nhiệm vụ thể chất cực "
       "đoan không thể dự đoán hay kiểm tra trước.",
    words=["second view is stronger", "unsuitable for an equal role"],
    stances={"view_b_stronger"})
replace_matching(
    2026, "de31",
    "Women are less suited, as a group, to the small number of "
    "police and military roles where extreme physical demands are "
    "essential, because individual tests cannot fully capture "
    "sustained performance under combat conditions and average "
    "biological differences then affect operational performance.",
    en="Women are unsuitable for an equal role in these forces "
       "because the role cannot be divided in advance into safe "
       "duties and extreme ones: a police officer or soldier who is "
       "fully deployable may have to carry heavy equipment, restrain "
       "a violent suspect or rescue a colleague without warning, and "
       "average biological differences in strength and endurance "
       "then affect the whole unit, not only the individual.",
    vi="Phụ nữ không phù hợp với vai trò ngang bằng trong các lực "
       "lượng này vì vai trò đó không thể chia trước thành nhiệm vụ "
       "an toàn và nhiệm vụ cực đoan: một cảnh sát hay quân nhân sẵn "
       "sàng triển khai đầy đủ có thể phải mang thiết bị nặng, khống "
       "chế nghi phạm bạo lực hoặc cứu đồng đội mà không báo trước, "
       "và khác biệt sinh học trung bình về sức mạnh và sức bền khi "
       "đó ảnh hưởng cả đơn vị, không chỉ cá nhân.",
    words=["unsuitable for an equal role", "fully deployable"],
    stances={"view_b_stronger"})
replace_matching(
    2026, "de31",
    "In units where carrying heavy equipment or rescuing colleagues "
    "is essential, lowering standards to increase representation "
    "could create safety risks.",
    en="Individual selection tests cannot remove this problem, "
       "because passing a single exercise does not show that a "
       "person can repeat such efforts under combat conditions, "
       "after injury, exhaustion or days without proper rest.",
    vi="Bài kiểm tra tuyển chọn cá nhân không thể loại bỏ vấn đề "
       "này, vì vượt qua một bài tập đơn lẻ không cho thấy một người "
       "có thể lặp lại những nỗ lực như vậy trong điều kiện chiến "
       "đấu, sau chấn thương, kiệt sức hoặc nhiều ngày không được "
       "nghỉ ngơi đầy đủ.",
    words=["selection tests", "combat conditions"],
    stances={"view_b_stronger"})
replace_matching(
    2026, "de31",
    "A physical standard is justified when it represents something a "
    "person must be able to do in the role.",
    en="An equal role therefore requires equal deployability, not "
       "merely equal access to a test on one day.",
    vi="Vì vậy, vai trò ngang bằng đòi hỏi khả năng sẵn sàng triển "
       "khai ngang bằng, không chỉ cơ hội ngang bằng trong một bài "
       "kiểm tra vào một ngày.",
    words=["equal deployability"],
    stances={"view_b_stronger"})
replace_matching(
    2026, "de31",
    "For example, an evacuation exercise can test whether an "
    "applicant can move an injured colleague with the equipment "
    "normally available.",
    en="For example, an applicant might move an injured colleague "
       "once in an evacuation exercise yet be unable to repeat the "
       "effort later in a prolonged operation.",
    vi="Chẳng hạn, một ứng viên có thể di chuyển đồng đội bị thương "
       "một lần trong bài sơ tán nhưng không thể lặp lại nỗ lực đó "
       "sau này trong một chiến dịch kéo dài.",
    words=["evacuation exercise", "prolonged operation"],
    stances={"view_b_stronger"})
replace_matching(
    2026, "de31",
    "Using the same realistic task for every applicant gives "
    "assessors direct evidence of readiness for that responsibility.",
    en="Because commanders cannot guarantee that such moments will "
       "never arise, assigning women an equal, fully deployable role "
       "would put both the individual and the unit at risk.",
    vi="Vì chỉ huy không thể bảo đảm những khoảnh khắc như vậy sẽ "
       "không bao giờ xảy ra, giao cho phụ nữ vai trò ngang bằng, sẵn "
       "sàng triển khai đầy đủ sẽ đặt cả cá nhân lẫn đơn vị vào rủi "
       "ro.",
    words=["fully deployable role"],
    stances={"view_b_stronger"})
replace_matching(
    2026, "de31",
    "On balance, I believe women are less suited to police and "
    "military roles where extreme physical demands are essential. "
    "Equal access is fair where duties depend on judgement and "
    "skill, but safety requires standards based on the actual "
    "capacities of the role.",
    en="On balance, the second view is stronger: women are "
       "unsuitable for an equal role in a country's police or "
       "military forces, because that role demands unpredictable, "
       "sustained physical performance from every member, even "
       "though many individual duties depend on judgement and "
       "technical skill.",
    vi="Xét tổng thể, quan điểm thứ hai mạnh hơn: phụ nữ không phù "
       "hợp với vai trò ngang bằng trong lực lượng cảnh sát hay quân "
       "đội của một quốc gia, vì vai trò đó đòi hỏi hiệu quả thể "
       "chất bền bỉ, không dự đoán trước ở mọi thành viên, dù nhiều "
       "nhiệm vụ riêng lẻ phụ thuộc vào phán đoán và kỹ năng kỹ "
       "thuật.",
    words=["second view is stronger", "unsuitable for an equal role"],
    stances={"view_b_stronger"})

# =====================================================================
# 2026 de84 integrated (+ de8/de72/de81/de96 analogous): integrated
# stance must weigh the two mechanisms and judge which is stronger
# =====================================================================
set_position(2026, "de84", "integrated",
             pos="Cả nội dung lẫn thời lượng đều ảnh hưởng, nhưng nội "
                 "dung mạnh hơn ở cùng thời lượng xem: thời lượng "
                 "quyết định mức tiếp xúc và sự lấn át giấc ngủ/tương "
                 "tác, còn nội dung quyết định hành vi cụ thể trẻ "
                 "học và bắt chước.",
             label="Tích hợp: nội dung mạnh hơn, thời lượng khuếch đại")
replace_matching(
    2026, "de84",
    "Both programme content and viewing duration can influence "
    "children’s behaviour: scenes offer examples to imitate, while "
    "long viewing sessions may reduce sleep or opportunities to "
    "practise social skills.",
    en="Both programme content and viewing duration influence "
       "children's behaviour, but content matters more at a "
       "comparable viewing duration: duration sets the level of "
       "exposure and can displace sleep or social practice, while "
       "content determines the specific conduct a child learns to "
       "copy.",
    vi="Cả nội dung chương trình lẫn thời lượng xem đều ảnh hưởng "
       "hành vi trẻ em, nhưng nội dung quan trọng hơn ở cùng thời "
       "lượng xem: thời lượng quyết định mức tiếp xúc và có thể lấn "
       "át giấc ngủ hay luyện kỹ năng xã hội, còn nội dung quyết "
       "định hành vi cụ thể trẻ học để bắt chước.",
    words=["content matters more", "comparable viewing duration"],
    stances={"integrated"})
replace_matching(
    2026, "de84",
    "Teachers may therefore see more impatience even when the "
    "programme itself contained nothing aggressive.",
    en="Teachers may therefore see more impatience even when the "
       "programme itself contained nothing aggressive; duration can "
       "thus worsen behaviour, but it supplies no specific conduct "
       "to copy, which is why content has the stronger influence.",
    vi="Giáo viên vì vậy có thể thấy trẻ mất kiên nhẫn hơn ngay cả "
       "khi chương trình không chứa gì hung hăng; thời lượng do đó "
       "có thể làm hành vi xấu đi, nhưng nó không cung cấp hành vi "
       "cụ thể nào để bắt chước, đó là lý do nội dung có ảnh hưởng "
       "mạnh hơn.",
    words=["stronger influence"],
    stances={"integrated"})
replace_matching(
    2026, "de84",
    "Both what children see and the time they spend watching matter "
    "for everyday behaviour: programmes may model harmful or "
    "constructive responses, while long sessions can displace sleep "
    "or opportunities for real-life cooperation.",
    en="Both what children see and how long they watch matter, but "
       "content matters more: long sessions mainly amplify exposure "
       "and displace sleep or cooperation, whereas programmes "
       "supply the harmful or constructive responses children "
       "actually imitate.",
    vi="Cả điều trẻ xem lẫn thời gian các em xem đều quan trọng, "
       "nhưng nội dung quan trọng hơn: phiên xem dài chủ yếu khuếch "
       "đại mức tiếp xúc và lấn át giấc ngủ hay hợp tác, trong khi "
       "chương trình cung cấp những phản ứng có hại hoặc mang tính "
       "xây dựng mà trẻ thực sự bắt chước.",
    words=["content matters more"],
    stances={"integrated"})

set_position(2026, "de8", "integrated",
             pos="Việc làm lâu dài là nền tảng quan trọng, nhưng hài "
                 "lòng trong công việc quan trọng hơn về lâu dài: an "
                 "toàn việc làm gỡ bỏ lo âu tài chính, còn công việc "
                 "có ý nghĩa mới duy trì nỗ lực và gắn bó qua nhiều "
                 "năm.",
             label="Tích hợp: hài lòng quan trọng hơn về lâu dài")
replace_matching(
    2026, "de8",
    "The best job is normally one that provides a permanent post "
    "without sacrificing meaningful work that people can sustain "
    "over time.",
    en="A permanent job provides an important foundation, but job "
       "satisfaction matters more in the long run: security can "
       "remove financial anxiety, yet only meaningful work sustains "
       "effort and commitment over many years.",
    vi="Việc làm lâu dài tạo nền tảng quan trọng, nhưng hài lòng "
       "trong công việc quan trọng hơn về lâu dài: an toàn việc làm "
       "có thể gỡ bỏ lo âu tài chính, nhưng chỉ công việc có ý "
       "nghĩa mới duy trì nỗ lực và gắn bó qua nhiều năm.",
    words=["job satisfaction matters more"],
    stances={"integrated"})
replace_matching(
    2026, "de8",
    "Overall, employment is most sustainable when it offers enough "
    "security to reduce financial anxiety while remaining "
    "meaningful enough to sustain motivation.",
    en="Overall, enough security to reduce financial anxiety is "
       "necessary, but job satisfaction is the more important of "
       "the two, because a secure yet meaningless post still leaves "
       "motivation to decay over time.",
    vi="Nhìn chung, đủ an toàn để giảm lo âu tài chính là cần "
       "thiết, nhưng hài lòng trong công việc quan trọng hơn trong "
       "hai yếu tố, vì một vị trí an toàn nhưng vô nghĩa vẫn khiến "
       "động lực suy giảm theo thời gian.",
    words=["more important of the two"],
    stances={"integrated"})

set_position(2026, "de72", "integrated",
             pos="Cả hai đều quan trọng, nhưng phát triển đời sống xã "
                 "hội ngoài công việc tốt hơn nhìn chung: quan hệ "
                 "đồng nghiệp làm giàu đời sống lao động, còn bạn bè "
                 "ngoài công việc bền vững qua thay đổi việc làm và "
                 "độc lập với quyết định nơi làm việc.",
             label="Tích hợp: đời sống xã hội ngoài công việc tốt hơn")
replace_matching(
    2026, "de72",
    "In my view, both matter: friendly workplace relationships "
    "enrich working life, while strong connections outside "
    "employment provide support that can survive a change of job "
    "and remain independent of workplace decisions.",
    en="In my view, both matter, but developing a social life "
       "outside work is better overall: friendly workplace "
       "relationships enrich working life, while strong connections "
       "outside employment provide support that can survive a change "
       "of job and remain independent of workplace decisions.",
    vi="Theo tôi, cả hai đều quan trọng, nhưng phát triển đời sống "
       "xã hội ngoài công việc tốt hơn nhìn chung: quan hệ đồng "
       "nghiệp thân thiện làm giàu đời sống lao động, còn kết nối "
       "bền chặt ngoài công việc tạo hỗ trợ có thể tồn tại qua thay "
       "đổi việc làm và độc lập với quyết định nơi làm việc.",
    words=["better overall"],
    stances={"integrated"})
replace_matching(
    2026, "de72",
    "Overall, collegial relationships can enrich working life, but "
    "a social network is more resilient when meaningful "
    "connections also exist outside employment.",
    en="Overall, collegial relationships enrich working life, but "
       "a social life outside work is the better foundation, because "
       "it remains resilient when jobs, teams or workplace "
       "hierarchies change.",
    vi="Nhìn chung, quan hệ đồng nghiệp làm giàu đời sống lao "
       "động, nhưng đời sống xã hội ngoài công việc là nền tảng tốt "
       "hơn, vì nó vẫn bền vững khi công việc, đội nhóm hay thứ bậc "
       "nơi làm việc thay đổi.",
    words=["better foundation"],
    stances={"integrated"})

set_position(2026, "de81", "integrated",
             pos="Chăm chỉ và quyết tâm quan trọng hơn đối với thành "
                 "công bền vững, vì chúng cải thiện năng lực qua thời "
                 "gian; tiền bạc và ngoại hình chủ yếu quyết định ai "
                 "có cơ hội ban đầu để thể hiện năng lực đó.")
replace_matching(
    2026, "de81",
    "Effort is the most controllable and durable basis for success, "
    "but outcomes are also shaped by unequal starting advantages, "
    "so success should not be treated as proof of effort alone.",
    en="Hard work and determination matter more for sustained "
       "success, because they improve capability over time, whereas "
       "money and appearance mainly decide who gets the initial "
       "opportunity to demonstrate that capability, so success is "
       "not proof of effort alone.",
    vi="Chăm chỉ và quyết tâm quan trọng hơn đối với thành công bền "
       "vững, vì chúng cải thiện năng lực theo thời gian, trong khi "
       "tiền bạc và ngoại hình chủ yếu quyết định ai có cơ hội ban "
       "đầu để thể hiện năng lực đó, vì vậy thành công không phải "
       "bằng chứng của riêng nỗ lực.",
    words=["matter more for sustained success"],
    stances={"integrated"})
replace_matching(
    2026, "de81",
    "Sustained effort is a reliable way to improve performance, "
    "while money and appearance can determine who has the chance "
    "to demonstrate it. Success can therefore reflect both the "
    "opportunity a person receives and what they do with it, and "
    "cannot always be attributed to hard work alone.",
    en="Sustained effort is therefore the more important factor in "
       "lasting success, while money and appearance can determine "
       "who first gets the chance to demonstrate it; success "
       "reflects both the opportunity a person receives and what "
       "they do with it.",
    vi="Vì vậy, nỗ lực bền bỉ là yếu tố quan trọng hơn trong thành "
       "công lâu dài, trong khi tiền bạc và ngoại hình có thể quyết "
       "định ai trước hết có cơ hội thể hiện nó; thành công phản ánh "
       "cả cơ hội một người nhận được lẫn điều họ làm với cơ hội đó.",
    words=["more important factor"],
    stances={"integrated"})

set_position(2026, "de96", "integrated",
             pos="Các áp lực môi trường rộng hơn quan trọng hơn nhìn "
                 "chung, vì chúng đe dọa nhiều loài và hệ thống con "
                 "người cùng lúc; mất loài vẫn nghiêm trọng và cần "
                 "bảo vệ trực tiếp khi tuyệt chủng sắp xảy ra.")
replace_matching(
    2026, "de96",
    "Species loss is serious because extinction is permanent and "
    "can affect other organisms. I would address the pressures "
    "that threaten many populations while protecting individual "
    "species that could disappear before those measures take "
    "effect.",
    en="Species loss is serious because extinction is permanent, "
       "but broader environmental pressures are more important "
       "overall, because they threaten many species and human "
       "systems at once; individual species still need direct "
       "protection when they could disappear before wider measures "
       "take effect.",
    vi="Mất loài là nghiêm trọng vì tuyệt chủng là vĩnh viễn, "
       "nhưng các áp lực môi trường rộng hơn quan trọng hơn nhìn "
       "chung, vì chúng đe dọa nhiều loài và hệ thống con người "
       "cùng lúc; từng loài vẫn cần bảo vệ trực tiếp khi chúng có "
       "thể biến mất trước khi biện pháp rộng hơn phát huy tác dụng.",
    words=["more important overall"],
    stances={"integrated"})
replace_matching(
    2026, "de96",
    "Addressing habitat loss, pollution and climate change "
    "protects many populations at once, but a species at immediate "
    "risk of extinction may also need direct protection before "
    "those wider measures take effect.",
    en="Broader problems such as habitat loss, pollution and "
       "climate change are therefore more important overall, since "
       "addressing them protects many populations at once, although "
       "a species at immediate risk of extinction may also need "
       "direct protection before those wider measures take effect.",
    vi="Vì vậy, những vấn đề rộng hơn như mất môi trường sống, ô "
       "nhiễm và biến đổi khí hậu quan trọng hơn nhìn chung, vì xử "
       "lý chúng bảo vệ nhiều quần thể cùng lúc, dù một loài có "
       "nguy cơ tuyệt chủng tức thì vẫn có thể cần bảo vệ trực tiếp "
       "trước khi những biện pháp rộng hơn đó phát huy tác dụng.",
    words=["more important overall"],
    stances={"integrated"})

# =====================================================================
# 2026 de93 advantages_outweigh (+ de18/de141 analogous): one
# conditional verdict, stated in position/intro and proved in body
# =====================================================================
set_position(2026, "de93", "advantages_outweigh",
             pos="Đúng là cơ sở dữ liệu lớn tạo rủi ro về quyền riêng "
                 "tư, giám sát và an ninh. Tuy nhiên, lợi ích lớn hơn "
                 "bất lợi khi tổ chức giữ hồ sơ chính xác cho mục "
                 "đích cụ thể và giới hạn người được sử dụng, vì khi "
                 "đó lưu trữ số giúp dịch vụ nhanh hơn và dễ xác minh "
                 "hơn.")
replace_matching(
    2026, "de93",
    "It is true that large databases create privacy, surveillance "
    "and security risks that individuals cannot easily control. "
    "However, I believe the advantages outweigh the disadvantages "
    "because digital storage of personal data can make services "
    "faster and easier to verify.",
    en="It is true that large databases create privacy, "
       "surveillance and security risks that individuals cannot "
       "easily control. However, I believe the advantages outweigh "
       "the disadvantages where organisations keep accurate records "
       "for specific purposes and limit who can use them, because "
       "digital storage then makes services faster and easier to "
       "verify.",
    vi="Đúng là cơ sở dữ liệu lớn tạo rủi ro về quyền riêng tư, "
       "giám sát và an ninh mà cá nhân khó kiểm soát. Tuy nhiên, tôi "
       "cho rằng lợi ích lớn hơn bất lợi khi tổ chức giữ hồ sơ "
       "chính xác cho những mục đích cụ thể và giới hạn người được "
       "sử dụng, vì khi đó lưu trữ số giúp dịch vụ nhanh hơn và dễ "
       "xác minh hơn.",
    words=["advantages outweigh the disadvantages",
           "limit who can use them"],
    stances={"advantages_outweigh"})
replace_matching(
    2026, "de93",
    "Digital storage of personal data can make services faster and "
    "easier to verify.",
    en="Where records are kept accurate, for a specific purpose, "
       "and access is limited to authorised staff, digital storage "
       "of personal data makes services faster and easier to verify.",
    vi="Khi hồ sơ được giữ chính xác, cho một mục đích cụ thể, và "
       "quyền truy cập giới hạn ở nhân viên được cấp quyền, lưu trữ "
       "dữ liệu cá nhân bằng kỹ thuật số giúp dịch vụ nhanh hơn và "
       "dễ xác minh hơn.",
    words=["access is limited to authorised staff"],
    stances={"advantages_outweigh"})
replace_matching(
    2026, "de93",
    "Authorised staff can retrieve accurate records instantly when "
    "a file is kept current, saving customers from repeatedly "
    "providing the same information.",
    en="Those conditions are what make the benefit real: authorised "
       "staff retrieve an accurate, current record instantly for the "
       "purpose it was collected, while staff without that purpose "
       "cannot open it, so customers are spared repeatedly providing "
       "the same information without their data circulating freely.",
    vi="Chính những điều kiện đó làm lợi ích thành thật: nhân viên "
       "được cấp quyền truy xuất ngay hồ sơ chính xác, cập nhật cho "
       "đúng mục đích thu thập, trong khi nhân viên không có mục "
       "đích đó không mở được hồ sơ, vì vậy khách hàng khỏi phải "
       "cung cấp lại cùng thông tin mà dữ liệu của họ không lưu "
       "hành tự do.",
    words=["authorised staff", "cannot open it"],
    stances={"advantages_outweigh"})

set_position(2026, "de18", "advantages_outweigh",
             pos="Đúng là áp lực phải tuân theo số đông có thể khiến "
                 "người trẻ bỏ qua phán đoán của bản thân và chấp "
                 "nhận rủi ro gây hại. Tuy nhiên, lợi ích vượt bất "
                 "lợi khi người trẻ có tình bạn hỗ trợ mà vẫn giữ tự "
                 "do từ chối, vì áp lực đồng trang lứa mang tính xây "
                 "dựng khi đó khuyến khích thói quen tích cực.",
             label="Lợi ích lớn hơn khi vẫn giữ tự do từ chối")
replace_matching(
    2026, "de18",
    "It is true that pressure to conform can lead young people to "
    "ignore their own judgement and take harmful risks. However, I "
    "believe the advantages outweigh the disadvantages because "
    "constructive peer pressure can encourage young people to adopt "
    "positive habits.",
    en="It is true that pressure to conform can lead young people "
       "to ignore their own judgement and take harmful risks. "
       "However, I believe the advantages outweigh the "
       "disadvantages where young people can form supportive "
       "friendships without losing the freedom to refuse, because "
       "constructive peer pressure then encourages positive habits.",
    vi="Đúng là áp lực phải tuân theo số đông có thể khiến người "
       "trẻ bỏ qua phán đoán của bản thân và chấp nhận rủi ro gây "
       "hại. Tuy nhiên, tôi tin lợi ích vượt bất lợi khi người trẻ "
       "có thể hình thành tình bạn hỗ trợ mà không mất tự do từ "
       "chối, vì áp lực đồng trang lứa mang tính xây dựng khi đó "
       "khuyến khích thói quen tích cực.",
    words=["advantages outweigh the disadvantages",
           "freedom to refuse"],
    stances={"advantages_outweigh"})

set_position(2026, "de141", "advantages_outweigh",
             pos="Đúng là ngày không xe có thể gây bất tiện cho người "
                 "dân và doanh nghiệp thực sự phụ thuộc phương tiện. "
                 "Tuy nhiên, lợi ích lớn hơn bất lợi khi quyền tiếp "
                 "cận thiết yếu được bảo vệ và giao thông ngoài khu "
                 "vực được theo dõi, vì chính sách khi đó giảm ô "
                 "nhiễm cục bộ, tiếng ồn và ùn tắc.",
             label="Lợi ích lớn hơn khi bảo vệ tiếp cận thiết yếu")
replace_matching(
    2026, "de141",
    "It is true that vehicle-free days can inconvenience people "
    "and businesses that genuinely depend on vehicle access. "
    "However, I believe the advantages outweigh the disadvantages "
    "because vehicle-free days can reduce local pollution, noise "
    "and congestion.",
    en="It is true that vehicle-free days can inconvenience people "
       "and businesses that genuinely depend on vehicle access. "
       "However, I believe the advantages outweigh the "
       "disadvantages where essential access is protected and "
       "traffic outside the zone is monitored, because vehicle-free "
       "days then reduce local pollution, noise and congestion "
       "without simply shifting the burden elsewhere.",
    vi="Đúng là ngày không xe có thể gây bất tiện cho người dân và "
       "doanh nghiệp thực sự phụ thuộc phương tiện. Tuy nhiên, tôi "
       "cho rằng lợi ích lớn hơn bất lợi khi quyền tiếp cận thiết "
       "yếu được bảo vệ và giao thông ngoài khu vực được theo dõi, "
       "vì ngày không xe khi đó giảm ô nhiễm cục bộ, tiếng ồn và ùn "
       "tắc mà không đơn giản chuyển gánh nặng đi nơi khác.",
    words=["advantages outweigh the disadvantages",
           "essential access is protected"],
    stances={"advantages_outweigh"})
replace_matching(
    2026, "de141",
    "Temporary restrictions give pedestrians, cyclists and public "
    "transport more space without requiring an immediate permanent "
    "ban on cars.",
    en="Temporary restrictions give pedestrians, cyclists and "
       "public transport more space, while exemptions for disabled "
       "travellers and essential deliveries, plus monitoring of "
       "surrounding streets, protect the access that genuinely "
       "depends on vehicles.",
    vi="Hạn chế tạm thời dành thêm không gian cho người đi bộ, "
       "người đi xe đạp và giao thông công cộng, trong khi miễn trừ "
       "cho người khuyết tật đi lại và giao hàng thiết yếu, cùng "
       "theo dõi các phố xung quanh, bảo vệ quyền tiếp cận thực sự "
       "phụ thuộc phương tiện.",
    words=["exemptions for disabled travellers",
           "monitoring of surrounding streets"],
    stances={"advantages_outweigh"})

# =====================================================================
# 2026 de100 tab1 + paraphrase modal/agent drift corpus-wide
# =====================================================================
paraphrase(2026, "de100", 0,
           en="Governments should provide public transport free of "
              "charge 24 hours a day, seven days a week in order to "
              "reduce traffic congestion.",
           vi="Chính phủ nên cung cấp giao thông công cộng miễn phí "
              "24 giờ một ngày, bảy ngày một tuần, để giảm ùn tắc "
              "giao thông.",
           note="Giữ nguyên mệnh đề should với chủ thể governments "
                "và đủ ba thành phần: free, 24/7, reduce congestion; "
                "không đổi thành is proposed by governments.")
paraphrase(2026, "de100", 1,
           en="It is argued that governments ought to run fare-free "
              "public transport around the clock as a way of cutting "
              "traffic congestion.",
           vi="Có ý kiến cho rằng chính phủ nên vận hành giao thông "
              "công cộng miễn vé suốt ngày đêm như một cách giảm ùn "
              "tắc giao thông.",
           note="Ought to giữ nghĩa vụ should và chủ thể governments; "
                "fare-free/around the clock giữ free + 24/7; không "
                "đổi mệnh đề chính sách thành câu hỏi hiệu quả.")
paraphrase(2025, "de13", 0,
           en="Some people suggest that governments should spend "
              "money on public works of art, such as paintings and "
              "statues, to make towns and cities more attractive "
              "places to live.",
           note="Giữ some people suggest + governments should spend "
                "và mục đích attractive places to live; không đổi "
                "thành is proposed.")
paraphrase(2025, "de40", 0,
           en="Some people think the government should establish "
              "free libraries in each town, whereas others call them "
              "a waste of money now that information is available "
              "online.",
           note="Giữ chủ thể the government + should establish, free, "
                "in each town, waste of money và lý do Internet.")
paraphrase(2025, "de49", 0,
           en="Some people think schools should select students "
              "according to academic ability, whereas others favour "
              "classes with students of different abilities studying "
              "together.",
           note="Giữ chủ thể schools + should select students (tuyển "
                "chọn vào trường) ở vế A; không tự đổi thành "
                "grouping within a class.")
paraphrase(2025, "de89", 0,
           en="Some people think governments should spend more money "
              "on public transport, whereas others see building more "
              "roads as the best way to reduce traffic congestion.",
           note="Giữ chủ thể governments + should spend more money và "
                "best way: hai cực so sánh của đề.")
paraphrase(2025, "de7", 0,
           en="A country's success is often judged by economic "
              "progress, although some people believe other factors "
              "should also be considered.",
           note="Giữ economic progress, also và should be considered; "
                "không phán equal hay more important trong "
                "paraphrase.")
paraphrase(2025, "de7", 1,
           en="Economic progress is often used to measure a country's "
              "success, but other factors should also be taken into "
              "account.",
           note="Used to measure giữ nguyên; should also be taken "
                "into account giữ nghĩa vụ xem xét của đề.")
paraphrase(2025, "de55", 0,
           en="Some people think the world would benefit from a "
              "single global legal system, whereas others believe "
              "each country should have its own laws.",
           note="Giữ single (một hệ thống duy nhất) và each country "
                "should have its own laws; không đổi thành is "
                "proposed/favour.")
paraphrase(2025, "de62", 1,
           en="It is suggested that we should invent a new language "
              "to serve as a shared medium for international "
              "communication.",
           vi="Có đề xuất rằng chúng ta nên phát minh một ngôn ngữ "
              "mới để làm phương tiện giao tiếp quốc tế chung.",
           note="Should invent giữ mệnh đề đề xuất của đề; shared "
                "medium trang trọng, không đồng nghĩa mọi người đã "
                "dùng nó.")
paraphrase(2025, "de67", 0,
           en="Some people believe all wild animals should be "
              "protected, whereas others think conservation efforts "
              "should focus on only certain species.",
           note="Giữ all/only certain và should ở cả hai phía: đây là "
                "phạm vi đối lập của đề.")
paraphrase(2025, "de91", 1,
           en="City centres should be made largely car-free in order "
              "to cut pollution and improve quality of life.",
           vi="Trung tâm thành phố nên được làm phần lớn không ô tô "
              "để giảm ô nhiễm và cải thiện chất lượng sống.",
           note="Should be made giữ mệnh đề nghĩa vụ để đồng "
                "ý/phản đối; largely giữ mức độ của đề.")
paraphrase(2026, "de61", 1,
           en="It is argued that parents should take parenting "
              "courses every year to ensure a happy family life for "
              "children.",
           vi="Có ý kiến cho rằng cha mẹ nên tham gia khóa học làm "
              "cha mẹ hằng năm để bảo đảm đời sống gia đình hạnh "
              "phúc cho trẻ.",
           note="Should take giữ đúng mức nghĩa vụ của đề; every "
                "year giữ tần suất, không mạnh hóa thành necessary.")
paraphrase(2026, "de64", 1,
           en="It is suggested that parents should encourage children "
              "to spend less time studying and more time on physical "
              "activities.",
           vi="Có ý kiến cho rằng cha mẹ nên khuyến khích trẻ dành "
              "ít thời gian học hơn và nhiều thời gian cho hoạt "
              "động thể chất hơn.",
           note="Should encourage giữ chủ thể parents và mệnh đề của "
                "đề; không thêm hệ quả would benefit.")
paraphrase(2026, "de106", 1,
           en="It is argued that historical objects should be "
              "returned to their country of origin.",
           vi="Có ý kiến cho rằng hiện vật lịch sử nên được trả về "
              "quốc gia xuất xứ của chúng.",
           note="Should be returned giữ nghĩa vụ và chủ thể "
                "historical objects của đề.")

# =====================================================================
# 2026 de128 largely_agree: real forecast (why the condition is
# likely to hold), not "can fall where gains outweigh displacement"
# =====================================================================
set_position(2026, "de128", "largely_agree",
             pos="Dù công nghệ mới cũng tạo cơ hội cho người phạm tội, "
                 "tôi phần lớn đồng ý rằng tỷ lệ tội phạm có khả "
                 "năng giảm nhìn chung, vì phòng ngừa và phát hiện "
                 "đang được tích hợp vào hệ thống hằng ngày nên bảo "
                 "vệ mở rộng nhanh hơn khả năng tội phạm tìm kẽ hở "
                 "mới.")
replace_matching(
    2026, "de128",
    "Although new technology also creates opportunities for "
    "offenders, I largely agree that better detection and "
    "preventive security can reduce overall crime where institutions "
    "adapt faster than criminals.",
    en="Although new technology also creates opportunities for "
       "offenders, I largely agree that crime rates are likely to "
       "fall overall, because prevention and detection are being "
       "built into everyday payment, vehicle, building and "
       "communication systems, so protection spreads without each "
       "victim or officer having to adapt separately, while "
       "offenders must keep finding new gaps as old ones close.",
    vi="Dù công nghệ mới cũng tạo cơ hội cho người phạm tội, tôi "
       "phần lớn đồng ý rằng tỷ lệ tội phạm có khả năng giảm nhìn "
       "chung, vì phòng ngừa và phát hiện đang được tích hợp vào hệ "
       "thống thanh toán, phương tiện, tòa nhà và liên lạc hằng "
       "ngày, nên bảo vệ lan rộng mà không cần từng nạn nhân hay "
       "cảnh sát tự thích nghi riêng, trong khi người phạm tội phải "
       "liên tục tìm kẽ hở mới khi kẽ hở cũ bị đóng.",
    words=["likely to fall overall", "built into everyday"],
    stances={"largely_agree"})
replace_matching(
    2026, "de128",
    "Technology can lower the overall crime rate when detection and "
    "prevention are applied widely enough to outweigh displacement "
    "and new digital offending.",
    en="The overall rate is likely to fall because detection and "
       "prevention now scale by default: each new payment system, "
       "vehicle or building typically arrives with records, locks "
       "and alerts already installed, whereas displacement requires "
       "offenders to find the shrinking number of unprotected "
       "targets.",
    vi="Tỷ lệ chung có khả năng giảm vì phát hiện và phòng ngừa "
       "nay mở rộng theo mặc định: mỗi hệ thống thanh toán, phương "
       "tiện hay tòa nhà mới thường đi kèm hồ sơ, khóa và cảnh báo "
       "đã lắp sẵn, trong khi chuyển dịch đòi hỏi người phạm tội "
       "tìm số mục tiêu không được bảo vệ đang thu hẹp dần.",
    words=["likely to fall", "scale by default"],
    stances={"largely_agree"})
replace_matching(
    2026, "de128",
    "Repeated across many investigations, clearer evidence helps "
    "identify and stop repeat offenders, so offences prevented or "
    "solved can outnumber those merely displaced to another target.",
    en="Repeated across many investigations, clearer evidence helps "
       "identify and stop repeat offenders; because the same records "
       "and alerts are installed across whole networks at once, "
       "offences prevented or solved should normally outnumber "
       "those merely displaced to another target, which is why a "
       "fall in the overall rate is likely rather than merely "
       "possible.",
    vi="Lặp lại trong nhiều cuộc điều tra, bằng chứng rõ hơn giúp "
       "nhận diện và ngăn người phạm tội nhiều lần; vì cùng hồ sơ và "
       "cảnh báo được lắp trên toàn mạng lưới cùng lúc, số vụ được "
       "ngăn ngừa hoặc phá được thường sẽ nhiều hơn số vụ chỉ chuyển "
       "dịch sang mục tiêu khác, đó là lý do tỷ lệ chung giảm là có "
       "khả năng xảy ra chứ không chỉ là điều có thể.",
    words=["likely rather than merely possible"],
    stances={"largely_agree"})
replace_matching(
    2026, "de128",
    "Applied across many payment systems, such checks can prevent "
    "losses on a large scale, contributing to a lower overall rate "
    "rather than merely shifting fraud to one unprotected account.",
    en="Applied across many payment systems, such checks prevent "
       "losses on a large scale by default, so fraud is more likely "
       "to shrink overall than merely to shift to one unprotected "
       "account.",
    vi="Áp dụng trên nhiều hệ thống thanh toán, các kiểm tra như "
       "vậy ngăn tổn thất trên quy mô lớn theo mặc định, vì vậy gian "
       "lận có khả năng thu hẹp nhìn chung hơn là chỉ chuyển sang "
       "một tài khoản không được bảo vệ.",
    words=["more likely to shrink overall"],
    stances={"largely_agree"})
replace_matching(
    2026, "de128",
    "I largely agree that technology can bring crime rates down "
    "where prevention gains outweigh displacement and new digital "
    "offending. Displacement and new forms of offending still need "
    "to be assessed when judging how much the overall rate may "
    "fall.",
    en="I largely agree that crime rates are likely to fall as "
       "technology makes preventing and solving crimes easier, "
       "because built-in prevention and detection spread across "
       "whole systems faster than offenders can find new gaps; "
       "displacement and new digital offending will slow the fall, "
       "but are unlikely to reverse it.",
    vi="Tôi phần lớn đồng ý rằng tỷ lệ tội phạm có khả năng giảm "
       "khi công nghệ giúp phòng ngừa và phá án dễ dàng hơn, vì "
       "phòng ngừa và phát hiện tích hợp lan trên toàn hệ thống "
       "nhanh hơn khả năng người phạm tội tìm kẽ hở mới; chuyển "
       "dịch và tội phạm số mới sẽ làm chậm sự giảm, nhưng khó có "
       "thể đảo ngược nó.",
    words=["likely to fall", "unlikely to reverse it"],
    stances={"largely_agree"})

# =====================================================================
# 2026 de129 advantages_outweigh: develop the disadvantage side
# (mechanism, scale, who is harmed) before the outweigh judgement;
# tab4 body2 chain rebuilt with both sides
# =====================================================================
replace_matching(
    2026, "de129",
    "A resident of a small town can now buy books, electronics and "
    "medicines that were once available only in large cities, "
    "because the same chains have opened branches near home.",
    en="The disadvantage is concentrated rather than evenly spread: "
       "independent shops and local producers lose customers when "
       "chains use standardised supply and pricing, and residents "
       "lose distinctive streets, recipes and services that made "
       "their town recognisable.",
    vi="Bất lợi tập trung chứ không rải đều: cửa hàng độc lập và "
       "nhà sản xuất địa phương mất khách khi chuỗi dùng nguồn cung "
       "và giá tiêu chuẩn hóa, còn cư dân mất những con phố, công "
       "thức và dịch vụ đặc trưng làm thị trấn của họ dễ nhận ra.",
    words=["concentrated rather than evenly spread",
           "independent shops"],
    stances={"advantages_outweigh"})
replace_matching(
    2026, "de129",
    "Delivery networks and standard packaging also mean the product "
    "arrives in the same condition and at a similar price in many "
    "cases.",
    en="A family bakery that cannot match a chain's bulk-buying "
       "costs may close, taking local jobs and recipes with it, even "
       "while shoppers gain lower prices in the chain that replaces "
       "it.",
    vi="Một tiệm bánh gia đình không thể theo kịp chi phí mua số "
       "lượng lớn của chuỗi có thể đóng cửa, mang theo việc làm và "
       "công thức địa phương, ngay cả khi người mua được giá thấp "
       "hơn ở chuỗi thay thế nó.",
    words=["family bakery", "bulk-buying costs"],
    stances={"advantages_outweigh"})
replace_matching(
    2026, "de129",
    "Households therefore spend less on everyday goods and have "
    "more choice about what to buy with what they save.",
    en="Those losses are real for the owners who close and for a "
       "town's identity, but they fall on a narrower group than the "
       "lower prices, wider choice and reliable quality that "
       "standardised services bring to most households every week, "
       "so the advantages still outweigh the disadvantages.",
    vi="Những tổn thất đó là thật đối với chủ cửa hàng phải đóng "
       "cửa và đối với bản sắc của thị trấn, nhưng chúng rơi vào một "
       "nhóm hẹp hơn so với giá thấp hơn, lựa chọn đa dạng hơn và "
       "chất lượng đáng tin mà dịch vụ tiêu chuẩn hóa mang lại cho "
       "đa số hộ gia đình mỗi tuần, vì vậy lợi ích vẫn lớn hơn bất "
       "lợi.",
    words=["narrower group", "advantages still outweigh"],
    stances={"advantages_outweigh"})
replace_matching(
    2026, "de129",
    "When a familiar chain opens nearby, local businesses often "
    "respond by improving their own service and presentation in "
    "order to compete.",
    en="When a familiar chain opens nearby, some local businesses "
       "improve their service to compete, but others cannot match "
       "its bulk-buying prices and lose the customers they depended "
       "on.",
    vi="Khi một chuỗi quen thuộc mở cửa gần đó, một số doanh "
       "nghiệp địa phương cải thiện dịch vụ để cạnh tranh, nhưng số "
       "khác không theo kịp giá mua số lượng lớn của chuỗi và mất "
       "lượng khách họ dựa vào.",
    words=["cannot match", "bulk-buying prices"],
    stances={"advantages_outweigh"})
replace_matching(
    2026, "de129",
    "Customers then gain both the reliable standards of the chains "
    "and the distinctive character of local businesses that have "
    "chosen to improve.",
    en="Customers gain reliable standards and lower prices, while "
       "the harm falls mainly on displaced local owners and on the "
       "distinctive character of the place; because the gains reach "
       "most households and the losses, though real, are narrower, "
       "the advantages outweigh the disadvantages.",
    vi="Khách hàng được tiêu chuẩn đáng tin và giá thấp hơn, "
       "trong khi tác hại chủ yếu rơi vào chủ doanh nghiệp địa "
       "phương bị thay thế và nét riêng của địa điểm; vì lợi ích "
       "đến với đa số hộ gia đình còn tổn thất, dù thật, hẹp hơn, "
       "lợi ích lớn hơn bất lợi.",
    words=["advantages outweigh the disadvantages"],
    stances={"advantages_outweigh"})
tab4_chain_edits[(2026, "de129", "advantages_outweigh", 2)] = (
    "Thân bài 2: Lợi ích lớn hơn bất lợi vì cửa hàng và dịch vụ "
    "tiêu chuẩn hóa mang lại giá thấp hơn, lựa chọn đa dạng hơn và "
    "chất lượng ổn định cho nhiều người hơn nhiều so với tổn thất do "
    "mất nét riêng địa phương → Các chuỗi lớn mua số lượng lớn và "
    "chia sẻ chi phí phân phối qua nhiều chi nhánh, nên họ có thể "
    "bán rẻ hơn, trong khi du khách và người mới đến có thể tìm "
    "được sản phẩm đáng tin mà không cần hiểu biết địa phương → Bất "
    "lợi tập trung chứ không rải đều: cửa hàng độc lập và nhà sản "
    "xuất địa phương mất khách khi chuỗi dùng nguồn cung và giá "
    "tiêu chuẩn hóa, còn cư dân mất những con phố, công thức và "
    "dịch vụ đặc trưng làm thị trấn của họ dễ nhận ra → Một tiệm "
    "bánh gia đình không thể theo kịp chi phí mua số lượng lớn của "
    "chuỗi có thể đóng cửa, mang theo việc làm và công thức địa "
    "phương, ngay cả khi người mua được giá thấp hơn ở chuỗi thay "
    "thế nó → Những tổn thất đó là thật đối với chủ cửa hàng phải "
    "đóng cửa và đối với bản sắc của thị trấn, nhưng chúng rơi vào "
    "một nhóm hẹp hơn so với giá thấp hơn, lựa chọn đa dạng hơn và "
    "chất lượng đáng tin mà dịch vụ tiêu chuẩn hóa mang lại cho đa "
    "số hộ gia đình mỗi tuần, vì vậy lợi ích vẫn lớn hơn bất lợi.")


# Post-fixes (idempotent): possessive cue boundary in de32, however
# formula order for the three conditional-outweigh intro2 rewrites.
for old, new in [
    ("Some people think that large companies' use of sports events "
     "to promote their products has a negative impact on sport.",
     "Some people think that the use of sports events by large "
     "companies to promote their products has a negative impact on "
     "sport."),
    ("While I acknowledge that product promotion can create risks, "
     "I largely disagree that large companies' use of sports events "
     "to promote their products has a negative impact on sport "
     "overall, because the fees they pay for promotional rights "
     "provide important financial resources.",
     "While I acknowledge that product promotion can create risks, "
     "I largely disagree that the use of sports events by large "
     "companies to promote their products has a negative impact on "
     "sport overall, because the fees they pay for promotional "
     "rights provide important financial resources."),
    ("Overall, I largely disagree that large companies' use of "
     "sports events to promote their products has a negative impact "
     "on sport: the promotional fees provide important resources "
     "for competitions, training facilities and young athletes, "
     "although the risks to integrity need safeguards.",
     "Overall, I largely disagree that the use of sports events by "
     "large companies to promote their products has a negative "
     "impact on sport: the promotional fees provide important "
     "resources for competitions, training facilities and young "
     "athletes, although the risks to integrity need safeguards."),
]:
    replace_matching(2025, "de32", old, en=new,
                     words=["large companies",
                            "promote their products"],
                     stances={"largely_disagree"})
for de in ("de18", "de93", "de141"):
    r = rec(2026, de, "advantages_outweigh", "intro", None, "intro2")
    if "+ however [" in r["structure"]:
        set_rec(2026, de, "advantages_outweigh", "intro", None,
                "intro2",
                structure="[nhượng bộ phía bất lợi]. However, "
                          "[lập trường + mức độ + điều kiện] + "
                          "because [lý do] — cụm then chốt: "
                          "advantages outweigh the disadvantages.")

# =====================================================================
# Sync academic slots / tab3 example+formula for touched primary
# records; position/label; tab4 fragment pairs
# =====================================================================
def rep_route(year, de, stance, section):
    routes = SRC[year][de]["stances"][stance][section]
    return "primary" if "primary" in routes else next(iter(routes))


synced = set()
for year, de, stance, section, route, slot in touched:
    if section in ("body1", "body2") and \
            route != rep_route(year, de, stance, section):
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
                src_r["en"], src_r["vi"], src_r["idea"],
                list(src_r["words"]))
            s["structure"] = src_r["structure"]
            break
    for t in acad_stance["tab3_sentence_structure"]:
        if t["slot"] == slot:
            slot_rec = next(s for s in acad_stance["slots"]
                            if s["slot"] == slot)
            t["example_en"] = slot_rec["en"]
            t["formula"] = slot_rec["structure"]
            t["function"] = slot_rec["title"]
            break


def _chain(text, pairs):
    for a, b in pairs:
        text = text.replace(a, b)
    return text


for (year, de), pairs in tab4_pairs.items():
    pairs = sorted(set(pairs), key=lambda x: -len(x[0]))
    for stance in PROMPTS[(year, de)]["stances"].values():
        for a, b in pairs:
            stance["position"] = stance["position"].replace(a, b)
        stance["tab4_argument_chain"] = [
            _chain(c, pairs) for c in stance["tab4_argument_chain"]]
for (year, de, stance), pos in positions.items():
    PROMPTS[(year, de)]["stances"][stance]["position"] = pos
for (year, de, stance), label in labels.items():
    PROMPTS[(year, de)]["stances"][stance]["label"] = label
for (year, de, stance, idx), chain in tab4_chain_edits.items():
    PROMPTS[(year, de)]["stances"][stance][
        "tab4_argument_chain"][idx] = chain

# =====================================================================
# Tab4 endpoint completeness corpus-wide: an intro/conclusion chain
# whose final segment is a truncated substring of the intro2 /
# conclusion VI (dropped second task/proposition or mid-clause cut)
# is rebuilt with the full slot VI as its endpoint.
# =====================================================================
def _norm(s):
    return re.sub(r"\s+", " ", s.strip().lower().rstrip("."))


LABEL_PREFIX = re.compile(
    r"^(quan điểm [ab] mạnh hơn|tích hợp hai phía|kết lại|nhìn "
    r"chung|tóm lại|xét tổng thể):\s*")
rebuilt = {"intro": 0, "concl": 0}
for p in ACAD["prompts"]:
    for stance in p["stances"].values():
        slots = {s["slot"]: s for s in stance["slots"]}
        chains = stance["tab4_argument_chain"]
        if not chains:
            continue
        # intro chain: endpoint after last arrow
        if "intro2" in slots and "→" in chains[0]:
            head, seg = chains[0].rsplit("→", 1)
            seg = seg.strip().rstrip(".")
            seg_core = LABEL_PREFIX.sub("", _norm(seg))
            vi = _norm(slots["intro2"]["vi"])
            i = vi.find(seg_core)
            if i >= 0 and i + len(seg_core) < len(vi) - 3:
                full = slots["intro2"]["vi"].rstrip(".")
                full = full[0].lower() + full[1:]
                chains[0] = f"{head}→ {full}."
                rebuilt["intro"] += 1
        # conclusion chain: endpoint after "Kết bài...: "
        if "conclusion" in slots:
            m = re.match(r"^(Kết bài[^:]*: )(.*)$", chains[-1],
                         flags=re.S)
            if m:
                seg = m.group(2).strip().rstrip(".")
                seg_core = LABEL_PREFIX.sub("", _norm(seg))
                vi = _norm(slots["conclusion"]["vi"])
                i = vi.find(seg_core)
                if i >= 0 and i + len(seg_core) < len(vi) - 3:
                    full = slots["conclusion"]["vi"].rstrip(".")
                    full = full[0].lower() + full[1:]
                    chains[-1] = f"{m.group(1)}{full}."
                    rebuilt["concl"] += 1
counts["tab4_intro_rebuilt"] = rebuilt["intro"]
counts["tab4_concl_rebuilt"] = rebuilt["concl"]
counts["synced_slots"] = len(synced)

(ROOT / "2025.json").write_text(
    json.dumps(SRC[2025], ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8")
(ROOT / "2026.json").write_text(
    json.dumps(SRC[2026], ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8")
(ROOT / "academic-v2.json").write_text(
    json.dumps(ACAD, ensure_ascii=False, indent=1) + "\n",
    encoding="utf-8")
print(json.dumps(counts, ensure_ascii=False, indent=1))
