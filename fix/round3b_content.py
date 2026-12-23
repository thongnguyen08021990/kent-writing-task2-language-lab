#!/usr/bin/env python3
"""Round-3b fresh-sample content blockers (2025 + 2026), idempotent, no commit.

Owner confirmed 2026-12-21. Transforms academic-v2.json, 2025.json,
2026.json, handwriting.json and the de153 gloss in lab-topics.js:

    python3 fix/round3b_content.py

Named fixes: 2025 de58 intro1 proportion/broadcast (3 stances synced to
the largely_agree intro), de10 analysis stance inversion, de50/de58/de82
pitfall QA leaks, de58/de106/de114 cloze hints, de98 frames, de26/de82
Vietnamese calques; 2026 de133 corrupted EN splice, de13 tab4 corrupt
chain, de63 idea negation drop (intro2 + conclusion assert the opposite),
de83 movable chunk containing the main clause (split, concession only
moves), de153 topic-pair gloss (school transport != travel to school),
de3 tab2 Vietnamese (highly processed / abstract advice), de23 duplicate
IPA (tab2 s/z vs pair), slot order (example after result) and gists,
de113 imperative tab2 examples + verbatim intro, de73 avoid-waste scope
(intro1 waste reduction/primarily), de43/de53/de123 truncated
gists/positions, de83/de103/de93 hints.

Corpus scans (fix all found):
- tab4 argument chains: regenerated from fixed slot ideas for every
  stance (kills 2026 mixed EN-VI template chains, meta slot references,
  truncated fragments); idea fields with English/meta labels rebuilt.
- truncated gist/position: idea cores that are a proper prefix of the VI
  sentence cut mid-phrase, subordinate-only (concession/condition)
  gists, incomplete endings and meta/English idea labels are rebuilt as
  a complete main-clause gist of the VI sentence; positions with no
  terminal punctuation, concession-only text or Thân bài/meta summaries
  are replaced by the stance intro-2 Vietnamese sentence.
- QA meta pitfalls/analysis/notes: internal references (cụm then chốt,
  câu dùng lại, bản dịch tiếng Việt, mở bài câu 1, integrated/stronger/
  primary stance codes, chuỗi/nhãn/body labels) rewritten as
  learner-facing warnings.
- idea negation drop: EN disagree with no Vietnamese negation in the
  idea is rebuilt from the VI main clause (không đồng ý preserved).
- cloze hints: quoted collocation tails ending in a function word are
  completed/trimmed to a complete phrase; POS mislabels in the sampled
  classes (V-ing before a noun, finite -ed verb as participle, noun
  subject as verb) are corrected.
- movable assembly chunks containing the main clause are split so only
  the concession clause moves (2025 de37/de102, 2026 de83).
- frames claiming can/may where the sentence has no modal are corrected;
  de98 frames rewritten by hand.
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
counts = Counter()
examples = {}


def bump(key, example=None):
    counts[key] += 1
    if example and key not in examples:
        examples[key] = example


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def save(name, obj):
    indent = 1 if name == "academic-v2.json" else 2
    (ROOT / name).write_text(
        json.dumps(obj, ensure_ascii=False, indent=indent) + "\n",
        encoding="utf-8")


# ------------------------------------------------------------------- gist
MARKERS = re.compile(
    r"^(Ví dụ|Chẳng hạn|Phải thừa nhận rằng|Thừa nhận rằng|Tuy nhiên|"
    r"Ngược lại|Xét chung|Nhìn chung|Hơn nữa|Đặc biệt|Cụ thể|Vì vậy|"
    r"Do đó|Vì thế|Kết quả là|Trên thực tế|Đồng thời|Trong khi đó|Mặt khác|"
    r"Trước hết|Cuối cùng|Tóm lại|Nói cách khác|Thật vậy|"
    r"Đáng chú ý là)[,:]?\s+", re.I)
FUNC_END = {"và", "hoặc", "nhưng", "vì", "để", "cho", "với", "của",
            "trong", "khi", "nếu", "mà", "là", "từ", "bằng", "qua",
            "một", "các", "những", "bị", "do", "tại", "giữa", "sau",
            "sẽ", "đã", "đang", "chưa", "rất", "quá", "thì", "ở",
            "trên", "dưới", "cùng", "như", "hay", "dù", "tuy", "bởi",
            "nhờ", "đến", "về"}
MAIN_STARTER = (
    r"tôi|điều này|việc này|họ|chúng|nó|các|những|trường học|gia đình|"
    r"chính phủ|người|học sinh|sinh viên|trẻ|cha mẹ|doanh nghiệp|"
    r"công ty|nhà nước|phụ huynh|giáo viên|bệnh nhân|khách hàng|"
    r"cư dân|nhân viên|người lao động|người dùng|người đọc|người xem|"
    r"khán giả|độc giả|tác giả|nghệ sĩ|bảo tàng|thư viện|đại học|"
    r"kết quả|hệ quả|điều đó|việc đó|sự|cách|mức|giá|tiền|thời gian|"
    r"áp lực|rủi ro|lợi ích|bất lợi|chi phí|nguồn|hạ tầng|giao thông|"
    r"nhà ở|việc làm|giáo dục|y tế|sức khỏe|môi trường|xã hội|"
    r"cộng đồng|thị trường|nền kinh tế|quốc gia|các nước|nhiều|"
    r"một số|phần lớn|đa số|hầu hết|không phải|chỉ khi|chỉ|vẫn|"
    r"cũng|thì|mới|khó|dễ|có thể|nên|phải|cần|sẽ|đã|đang|không|chưa")


def gist(vi):
    """Complete main-clause gist of a VI sentence; never cut mid-phrase."""
    s = re.sub(r"\s+", " ", (vi or "").strip())
    sents = [x.strip() for x in
             re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-ỸĐ])", s) if x.strip()]
    if len(sents) > 1:
        stance = [x for x in sents if re.search(
            r"\btôi\b.*(đồng ý|cho rằng|tin|coi|ủng hộ|phản đối|thấy)"
            r"|không đồng ý", x, re.I)]
        s = stance[0] if stance else sents[0]
    s = MARKERS.sub("", s).rstrip(".")
    if re.match(r"^(Dù|Mặc dù|Tuy|Đúng là|Khi|Nếu|Bằng cách|Để|"
                r"Trong khi|Vì|Do|Nhờ|Sau khi|Trước khi|Một khi|"
                r"Chừng nào|Miễn là|Trừ khi)\b", s, re.I):
        m = re.search(r",\s+(" + MAIN_STARTER + r")\b", s, re.I)
        if m and len(s[:m.start()].split()) >= 3 \
                and len(s[m.start() + 2:].split()) >= 4:
            s = s[m.start() + 2:]
        elif "," in s:
            for head, tail in (s.rsplit(",", i + 1)[0:1] +
                               [s.rsplit(",", i + 1)[-1]]
                               for i in range(s.count(","))):
                if len(head.split()) >= 4 and len(tail.split()) >= 5 \
                        and not re.match(
                            r"\s*(và|hoặc|hay|mà|cũng như|bởi|vì|đồng thời)\b",
                            tail):
                    s = tail.strip()
                    break
    if "; tôi " in s.lower():
        s = s[s.lower().index("; tôi ") + 2:]
    for sep in ["; ", ": ", ", vì ", ", nên ", ", trong khi ", ", nhưng ",
                ", dù ", ", mặc dù ", ", khi ", ", nếu ", ", để ",
                ", mà ", ", tuy nhiên ", ", đồng thời ", ", còn ",
                ", chứ không ", ", thay vì ", ", đặc biệt là ",
                ", nhất là ", ", bao gồm ", ", chẳng hạn "]:
        if sep in s and len(s.split(sep)[0].split()) >= 7:
            s = s.split(sep)[0]
            break
    if len(s.split()) > 24 and "," in s:
        parts = s.split(", ")
        kept = parts[0]
        for part in parts[1:]:
            if len((kept + ", " + part).split()) > 24:
                break
            kept = kept + ", " + part
        if len(kept.split()) >= 10:
            s = kept
    s = s.strip(" ,;:").rstrip(".")
    trim_end = {"và", "hoặc", "nhưng", "vì", "để", "cho", "với", "của",
                "mà", "là", "từ", "một", "các", "những", "thì", "hay",
                "dù", "tuy", "bởi", "nhờ", "sẽ", "đã", "đang", "rất",
                "quá", "vào", "khi", "nếu", "trong", "giữa"}
    while len(s.split()) > 5 \
            and s.split()[-1].strip(",;:").lower() in trim_end:
        s = " ".join(s.split()[:-1]).strip(" ,;:")
    return s[:1].upper() + s[1:] if s else s


LABEL_PREFIX = re.compile(r"^[^:]{1,45}:\s*")
META_IDEA = re.compile(
    r"\b(largely|completely|mainly|integrated|primary|default|stance|"
    r"slot|route|verdict|superlative)\b|Kết disagree|Disagree:|"
    r"Agree chung|Diễn đạt lại giữ|^Giữ [a-z]|benefit .* vs|\belite\b|"
    r"\bordinary\b|best single|in addition|Position [ABC]|"
    r"lập trường theo lập trường|best single measure|road safety nói chung|"
    r"\b(disadvantages|advantages|positive|negative)\b|mở bài câu|"
    r"khớp mở bài|\(qualifications\)",
    re.I)
INCOMPLETE_END = FUNC_END | {"dù", "chỉ", "thay", "kiểm", "gây", "hiệu",
                             "tồn", "chuẩn", "thiết", "hiện", "quan",
                             "đương", "nhập", "ngân", "lối", "buổi"}


def idea_core(idea):
    idea = (idea or "").strip()
    if ":" in idea[:50]:
        idea = LABEL_PREFIX.sub("", idea, count=1)
    return idea.rstrip(".")


def idea_needs_rebuild(en, vi, idea):
    core = idea_core(idea)
    if not core:
        return "empty"
    vi2 = MARKERS.sub("", (vi or "").strip())
    if vi2.lower().startswith(core.lower()) and len(vi2) > len(core) \
            and vi2[len(core)] == " ":
        return "prefix_truncated"
    if re.match(r"^(Dù|Mặc dù|Khi|Nếu|Bằng cách|Để|Vì|"
                r"Trong khi|Sau khi|Trước khi)\b", core) \
            and vi2.lower().startswith(core.lower()) \
            and vi2[len(core):len(core) + 2].startswith(","):
        return "subordinate_only"
    if re.search(r"\bdisagree\b", en or "", re.I) and not re.search(
            r"không|chưa|chẳng|phản đối|bác bỏ|bất đồng", idea or "", re.I):
        return "negation_drop"
    if META_IDEA.search(idea or ""):
        return "meta_en"
    last = core.split()[-1].strip(",;:").lower() if core.split() else ""
    if last in INCOMPLETE_END:
        return "incomplete_end"
    return None


TITLE_FIXES = [
    ("Luận điểm chính (view A: elite)",
     "Luận điểm chính (quan điểm A: vận động viên đỉnh cao)"),
    ("Luận điểm chính (view B: ordinary)",
     "Luận điểm chính (quan điểm B: người dân thông thường)"),
    ("Luận điểm chính (view A: horizontal)",
     "Luận điểm chính (quan điểm A: phát triển theo chiều ngang)"),
    ("Luận điểm chính (view B: vertical)",
     "Luận điểm chính (quan điểm B: xây dựng theo chiều cao)"),
    ("Luận điểm chính (view A", "Luận điểm chính (quan điểm A"),
    ("Luận điểm chính (view B", "Luận điểm chính (quan điểm B"),
    ("Hệ quả của cliff edge", "Hệ quả của ngưỡng mất hỗ trợ đột ngột"),
    ("Minh họa (b2s5)", "Minh họa"),
]


def clean_title(title, where=""):
    out = title or ""
    for old, new in TITLE_FIXES:
        out = out.replace(old, new)
    if out != title:
        bump("title_meta_cleaned", f"{where}: {out}")
    return out


def rebuilt_idea(en, vi, idea, title):
    label = clean_title((title or "").strip())
    # keep a clean function label from the old idea when present
    m = re.match(r"^([^:]{1,45}):\s*", (idea or "").strip())
    if m and not META_IDEA.search(m.group(1)) \
            and m.group(1).lower() not in ("kết", "agree", "disagree"):
        label = clean_title(m.group(1).strip())
    g = gist(vi)
    if re.search(r"\bdisagree\b", en or "", re.I) and not re.search(
            r"không|chưa|chẳng|phản đối|bác bỏ", g, re.I):
        g = "Không đồng ý: " + g[:1].lower() + g[1:]
    return f"{label}: {g}" if label else g


def fix_record_idea(rec, where):
    reason = idea_needs_rebuild(rec.get("en", ""), rec.get("vi", ""),
                                rec.get("idea", ""))
    if reason:
        new = rebuilt_idea(rec.get("en", ""), rec.get("vi", ""),
                           rec.get("idea", ""), rec.get("title", ""))
        if new != rec.get("idea"):
            bump(f"idea_{reason}", f"{where}: {new[:90]}")
            rec["idea"] = new


# ------------------------------------------------------------- text fixes
# (year, id) -> [(old, new), ...] applied recursively to the academic
# prompt and the matching year-file topic. Sentence changes are then
# synced into tab3 example/formula/cloze/assembly and cue words.
TEXT_FIXES = {
    (2025, "de58"): [
        ("Some people argue that news outlets should increase the "
         "proportion of positive stories they broadcast to the public.",
         "Some people argue that the media should report more positive "
         "news stories."),
        ("Một số người cho rằng cơ quan báo chí nên tăng tỷ lệ tin "
         "tích cực trong nội dung cung cấp cho công chúng.",
         "Một số người cho rằng truyền thông nên đưa thêm nhiều tin "
         "tích cực hơn."),
        ("Một số người: cơ quan báo chí nên tăng tỷ lệ tin tích cực "
         "trong nội dung cung cấp cho công chúng",
         "Mệnh đề: truyền thông nên đưa thêm tin tích cực"),
        ("cụm then chốt: positive stories.",
         "cụm then chốt: positive news stories."),
    ],
    (2025, "de26"): [
        ("Suy giảm đa dạng sinh học bị thúc đẩy bởi cả phá hủy môi "
         "trường sống lẫn những áp lực môi trường rộng hơn như biến "
         "đổi khí hậu.",
         "Suy giảm đa dạng sinh học xuất phát từ cả phá hủy môi "
         "trường sống lẫn những áp lực môi trường rộng hơn như biến "
         "đổi khí hậu."),
        ("việc san lấp vùng đất ngập nước để xây nhà",
         "việc tháo khô vùng đất ngập nước để xây nhà"),
        ("Các khu bảo tồn có thể bảo tồn môi trường sống quan trọng",
         "Các khu bảo vệ có thể giữ lại môi trường sống quan trọng"),
        ("và giảm phát thải làm trầm trọng biến đổi khí hậu.",
         "và giảm phát thải để hạn chế biến đổi khí hậu."),
        ("giảm phát thải để làm nhẹ áp lực khí hậu.",
         "giảm phát thải để giảm bớt áp lực khí hậu."),
        ("bị thúc đẩy bởi cả phá hủy môi trường sống",
         "xuất phát từ cả phá hủy môi trường sống"),
        ("san lấp vùng đất ngập nước", "tháo khô vùng đất ngập nước"),
        ("khu bảo tồn có thể bảo tồn", "khu bảo vệ có thể giữ lại"),
        ("giảm phát thải làm trầm trọng", "giảm phát thải để hạn chế"),
        ("làm nhẹ áp lực khí hậu", "giảm bớt áp lực khí hậu"),
        ("Áp lực khí hậu làm rối mùa sinh sản và nguồn thức ăn.",
         "Áp lực khí hậu làm gián đoạn mùa sinh sản và nguồn thức ăn."),
        ("làm nhẹ áp lực khí hậu lên các loài dễ tổn thương.",
         "giảm bớt áp lực khí hậu lên các loài dễ tổn thương."),
    ],
    (2025, "de82"): [
        ("Dù gia đình làm gương thói quen rác hằng ngày, tôi tin trường "
         "nên dẫn dắt giáo dục tái chế vì có thể dạy có tổ chức cho trẻ "
         "từ nhiều hoàn cảnh, được củng cố bằng thực hành ở nhà.",
         "Dù gia đình làm gương qua thói quen xử lý rác hằng ngày, tôi "
         "tin trường nên dẫn dắt giáo dục tái chế vì có thể tổ chức "
         "bài học có hệ thống cho trẻ từ nhiều hoàn cảnh, được củng cố "
         "bằng thực hành ở nhà."),
        ("làm gương thói quen rác hằng ngày",
         "làm gương qua thói quen xử lý rác hằng ngày"),
        ("có thể dạy có tổ chức cho trẻ",
         "có thể tổ chức bài học có hệ thống cho trẻ"),
        ("giúp hình thành và củng cố thói quen xử lý rác.",
         "giúp hình thành và củng cố thói quen xử lý rác hằng ngày."),
        ("trường có thể tạo thói quen phân loại rác bằng cách đặt thùng "
         "có nhãn rõ trong lớp và giải thích vì sao từng loại vật liệu "
         "cần được tách riêng.",
         "trường có thể tạo thói quen phân loại rác bằng cách đặt thùng "
         "có nhãn rõ trong lớp và yêu cầu học sinh tách giấy, nhựa và "
         "rác thực phẩm."),
        ("trẻ phân loại giấy và chai cùng cha mẹ mỗi ngày thực hành "
         "thói quen ngay nơi phần lớn rác hộ gia đình phát sinh.",
         "trẻ cùng cha mẹ phân loại giấy và chai mỗi ngày được thực "
         "hành ngay tại nơi phần lớn rác hộ gia đình phát sinh."),
        ("trẻ cùng cha mẹ đặt giấy và chai vào đúng thùng mỗi ngày, "
         "các em được luyện một quy trình thực tế",
         "trẻ cùng cha mẹ phân loại giấy và chai mỗi ngày, các em "
         "được luyện một thói quen thực tế"),
    ],
    (2026, "de133"): [
        ("Supporters of importing foreign films and programmes argue "
         "that they and television programmes are valuable because "
         "they expose audiences to different societies, ideas and "
         "production styles.",
         "Supporters of importing foreign films and programmes argue "
         "that foreign films and television programmes are valuable "
         "because they expose audiences to different societies, ideas "
         "and production styles."),
        ("cụm then chốt: expose audiences to different.",
         "cụm then chốt: expose audiences to different societies."),
        ("cụm then chốt: television help preserve local.",
         "cụm then chốt: help preserve local language."),
        ("Những người ủng hộ quan điểm này cho rằng phim và chương "
         "trình truyền hình nước ngoài có giá trị",
         "Những người ủng hộ nhập khẩu phim và chương trình nước "
         "ngoài cho rằng phim và chương trình truyền hình nước ngoài "
         "có giá trị"),
    ],
    (2026, "de73"): [
        ("Whether children should learn about recycling and waste "
         "reduction at school or primarily at home remains a subject "
         "of debate.",
         "There is disagreement over whether children should be "
         "taught to recycle and avoid waste at school or at home."),
        ("Việc trẻ em nên học về tái chế và giảm rác thải ở trường "
         "hay chủ yếu ở nhà vẫn là chủ đề tranh luận.",
         "Có tranh luận về việc trẻ nên được dạy tái chế và tránh "
         "lãng phí ở trường hay ở nhà."),
        ("Diễn đạt lại đề: Việc trẻ em nên học về tái chế",
         "Diễn đạt lại đề: Dạy trẻ tái chế và tránh lãng phí ở "
         "trường hay ở nhà"),
        ("waste reduction", "avoid waste"),
        ("Danh từ bổ nghĩa đứng trước “reduction” trong cụm danh từ "
         "của câu mẫu.",
         "Động từ kết hợp với “waste” trong câu mẫu."),
        ("dạy tái chế và giảm rác vì có thể giúp trẻ nắm được những "
         "nguyên tắc chung để thực hành.",
         "dạy tái chế và tránh lãng phí vì có thể giúp trẻ nắm được "
         "những nguyên tắc chung để thực hành."),
        ("Trường học nên dẫn dắt việc dạy tái chế và giảm rác",
         "Trường học nên dẫn dắt việc dạy tái chế và tránh lãng phí"),
        ("thói quen hằng ngày giúp trẻ thực sự giảm rác thải.",
         "thói quen hằng ngày giúp trẻ thực sự tránh lãng phí."),
        ("thói quen hằng ngày giúp trẻ thực sự giảm",
         "thói quen hằng ngày giúp trẻ thực sự tránh lãng phí"),
        ("cụm then chốt: remains a subject of debate.",
         "cụm then chốt: taught to recycle and avoid waste."),
    ],
    (2026, "de113"): [
        ("Traffic and housing problems could be solved by moving large "
         "companies, factories and their employees to the countryside.",
         "Some people argue that relocating large companies, factories "
         "and their employees to the countryside could solve traffic "
         "and housing problems."),
        ("Vấn đề giao thông và nhà ở có thể được giải quyết bằng cách "
         "chuyển các công ty lớn, nhà máy và nhân viên của chúng về "
         "nông thôn.",
         "Một số người cho rằng di dời các công ty lớn, nhà máy và "
         "nhân viên của chúng về nông thôn có thể giải quyết vấn đề "
         "giao thông và nhà ở."),
        ("Mệnh đề di dời lớn về nông thôn giải quyết tắc/nhà",
         "Diễn đạt lại đề: Di dời công ty, nhà máy và nhân viên về "
         "nông thôn để giải quyết giao thông và nhà ở"),
        ("Distribute housing demand more widely.",
         "Relocation can distribute housing demand more widely."),
        ("Phân bố nhu cầu nhà ở rộng hơn.",
         "Di dời có thể phân bố nhu cầu nhà ở rộng hơn."),
        ("Commute into one congested centre.",
         "Workers commute into one congested centre."),
        ("Đi vào một trung tâm ùn tắc.",
         "Người lao động đi vào một trung tâm ùn tắc."),
        ("Depend on transport links.",
         "Firms depend on transport links."),
        ("Phụ thuộc kết nối giao thông.",
         "Doanh nghiệp phụ thuộc vào kết nối giao thông."),
        ("Heavy traffic at peak times.",
         "Traffic is heavy at peak times."),
        ("Giao thông đông giờ cao điểm.",
         "Giao thông đông vào giờ cao điểm."),
        ("Create viable regional employment.",
         "Selected moves can create viable regional employment."),
        ("Tạo việc làm vùng khả thi.",
         "Di dời chọn lọc có thể tạo việc làm vùng khả thi."),
        ("cụm then chốt: could be solved.",
         "cụm then chốt: could solve traffic and housing problems."),
    ],
    (2026, "de28"): [
        ("chứng chỉ/trình độ nghề (qualifications)",
         "chứng chỉ/trình độ nghề"),
    ],
    (2026, "de3"): [
        ("thực phẩm chế biến sẵn trở nên dễ lựa chọn hơn",
         "thực phẩm chế biến sâu trở nên dễ lựa chọn hơn"),
        ("thay vì chỉ đưa ra lời khuyên dinh dưỡng chung chung.",
         "thay vì chỉ đưa ra lời khuyên dinh dưỡng trừu tượng."),
    ],
}


EXACT_FIXES = {
    "expose audiences to different":
        "expose audiences to different societies",
    "television help preserve local": "help preserve local language",
}


def apply_text_fixes(obj, fixes, where):
    if isinstance(obj, dict):
        for k, v in list(obj.items()):
            if k.startswith("source") or k in (
                    "route", "slot", "section", "mark",
                    "tab4_argument_chain"):  # regenerated from ideas
                continue
            if isinstance(v, str):
                nv = EXACT_FIXES.get(v, v)
                for old, new in fixes:
                    if old != new and old in nv:
                        nv = nv.replace(old, new)
                if nv != v:
                    bump("named_text_fix", f"{where}: {nv[:80]}")
                    obj[k] = nv
            else:
                apply_text_fixes(v, fixes, where)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            if isinstance(v, str):
                nv = EXACT_FIXES.get(v, v)
                for old, new in fixes:
                    if old != new and old in nv:
                        nv = nv.replace(old, new)
                if nv != v:
                    bump("named_text_fix", f"{where}: {nv[:80]}")
                    obj[i] = nv
            else:
                apply_text_fixes(v, fixes, where)


# ------------------------------------------------- tab3 sync after edits
def rebuild_assembly(en):
    text = en.strip().rstrip(".")
    parts = re.split(r"(?<=[,;])\s+", text)
    if len(parts) < 3:
        parts = re.split(
            r"\s+(?=(?:and|but|while|because|although|whereas|so that|"
            r"rather than|instead of)\b)", text)
    while len(parts) < 3:
        i = max(range(len(parts)), key=lambda j: len(parts[j].split()))
        w = parts[i].split()
        if len(w) < 2:
            break
        mid = len(w) // 2
        parts[i:i + 1] = [" ".join(w[:mid]), " ".join(w[mid:])]
    while len(parts) > 6:
        i = min(range(len(parts) - 1),
                key=lambda j: len(parts[j].split())
                + len(parts[j + 1].split()))
        parts[i:i + 2] = [parts[i] + " " + parts[i + 1]]
    chunks = [{"id": f"c{i + 1}", "role": "main_clause", "text": part}
              for i, part in enumerate(parts) if part]
    return {"chunks": chunks,
            "precedence": [[chunks[i]["id"], chunks[i + 1]["id"]]
                           for i in range(len(chunks) - 1)],
            "movable": [], "equivalent": []}


def sync_tab3(stance, where):
    tab3 = {t["slot"]: t for t in stance["tab3_sentence_structure"]}
    for sl in stance["slots"]:
        t3 = tab3.get(sl["slot"])
        if not t3:
            continue
        if t3.get("example_en") != sl["en"]:
            t3["example_en"] = sl["en"]
            bump("tab3_example_synced", f"{where}/{sl['slot']}")
        if t3.get("formula") != sl["structure"]:
            t3["formula"] = sl["structure"]
        words = [w for w in sl.get("words", [])
                 if w.lower() in sl["en"].lower()]
        if words and words != sl.get("words", []):
            bump("cue_words_filtered", f"{where}/{sl['slot']}: {words}")
            sl["words"] = words
        cloze = t3.get("cloze")
        if cloze and cloze.get("span"):
            text = cloze["span"].get("text", "")
            cur = cloze["span"].get("start", -1)
            if sl["en"][cur:cur + len(text)] != text:
                start = sl["en"].lower().find(text.lower())
                if start >= 0:
                    cloze["span"] = {"start": start,
                                     "end": start + len(text),
                                     "text": sl["en"][start:start + len(text)]}
                    cloze["answers"] = [cloze["span"]["text"]] + [
                        a for a in cloze.get("answers", [])
                        if a.lower() != text.lower()]
                    bump("cloze_span_relocated",
                         f"{where}/{sl['slot']}: {text}")
                elif "argue" in sl["en"]:
                    start = sl["en"].find("argue")
                    cloze["span"] = {"start": start, "end": start + 5,
                                     "text": "argue"}
                    cloze["target"] = "verb_pattern"
                    cloze["answers"] = ["argue", "contend", "maintain"]
                    cloze["hintVi"] = ("Động từ chính đi với mệnh đề that "
                                       "ngay sau chỗ trống.")
                    bump("cloze_retargeted", f"{where}/{sl['slot']}")
                elif "avoid" in sl["en"]:
                    start = sl["en"].find("avoid")
                    cloze["span"] = {"start": start, "end": start + 5,
                                     "text": "avoid"}
                    cloze["target"] = "collocation_head"
                    cloze["answers"] = ["avoid"]
                    cloze["hintVi"] = ("Động từ kết hợp với “waste” "
                                       "trong câu mẫu.")
                    bump("cloze_retargeted", f"{where}/{sl['slot']}")
        asm = t3.get("assembly")
        assemblies = asm if isinstance(asm, list) else [asm] if asm else []
        for a in assemblies:
            joined = " ".join(ch["text"] for ch in a.get("chunks", []))
            norm = lambda x: re.sub(r"\s+", " ", x).strip().rstrip(".")
            # multi-sentence records: assembly list is per sentence
            if len(assemblies) == 1 and norm(joined) != norm(sl["en"]):
                t3["assembly"] = rebuild_assembly(sl["en"])
                bump("assembly_rebuilt", f"{where}/{sl['slot']}")


# ------------------------------------------------------- QA meta cleanup
# Whole-line learner rewrites for cue/reuse/translation QA leaks.
PITFALL_REWRITE = {
    (2025, "de46", 1): "Dùng I firmly believe khi chưa nêu rõ mức đồng ý: cụm này khẳng định chắc chắn, không thay cho largely/completely.",
    (2025, "de50", 2): "Chỉ nói sách in cho hiểu sâu hoặc sách số tránh chi phí in ấn/vận chuyển mà không nối với tiêu chí cần thiết hay vai trò quan trọng của đề.",
    (2025, "de51", 1): "Đưa ví dụ cửa hàng nhỏ nhắm quảng cáo địa phương nhưng gọi đó là hệ quả: ví dụ phải minh họa đúng cơ chế vừa nêu, không thay cho hệ quả.",
    (2025, "de54", 2): "Nói tiếp xúc văn hóa làm yếu gắn kết với cội nguồn hoặc cải thiện quan hệ mà không chỉ rõ cơ chế: cần nối kinh doanh, tiếp xúc và hệ quả văn hóa.",
    (2025, "de56", 1): "Thu hẹp scientific research thành STEM, hoặc khẳng định maximise social return quá tuyệt đối: giữ phạm vi nghiên cứu khoa học và mức độ vừa phải.",
    (2025, "de58", 2): "Dựng hạn ngạch tin tích cực để phản bác thay vì mệnh đề đưa thêm tin tích cực (more); lặp lại cùng một câu ở hai đoạn thay vì phát triển ý mới.",
    (2025, "de60", 1): "Thêm lý do thiếu hỗ trợ vào luận điểm chính mà không triển khai ở thân bài: mỗi lý do nêu ra phải được chứng minh.",
    (2025, "de60", 2): "Dùng largely disagree cho đề không hỏi mức độ: trả lời đúng dạng câu hỏi của đề.",
    (2025, "de62", 2): "Gọi kết quả là universal language khi câu chưa chứng minh ngôn ngữ đó được dùng phổ quát: không gắn nhãn mạnh hơn bằng chứng.",
    (2025, "de75", 2): "Nhầm practise (động từ, Anh-Anh) với practice (danh từ): viết đúng loại từ trong câu.",
    (2025, "de82", 2): "Nói chung chung environmental education thay vì hai hành vi cụ thể của đề: tái chế vật liệu và tránh lãng phí.",
    (2025, "de108", 2): "Dùng I firmly believe thay cho mức độ đồng ý: nêu rõ largely/completely nếu đề hỏi mức độ.",
    (2025, "de110", 1): "Dịch calque kiểu 'phần lớn là phát triển tiêu cực' hay 'sống đô thị nhỏ gọn': viết tiếng Việt tự nhiên, đúng nghĩa câu tiếng Anh.",
    (2025, "de112", 2): "Dịch sai nghĩa kiểu 'hệ thống giáo dục rộng rãi' hay 'công dân gắn kết hơn': bản dịch phải khớp đúng ý câu tiếng Anh.",
    (2025, "de115", 2): "Lặp global food system hai lần trong cùng một câu hoặc cắt cụt thành global food: mỗi cụm chỉ dùng một lần, đầy đủ.",
    (2025, "de47", 2): "Liệt kê lợi ích đăng cai rời rạc mà không nối với điều kiện kiểm soát chi phí: lợi ích chỉ thuyết phục khi chi phí được kiểm soát.",
    (2025, "de48", 2): "Khẳng định người chủ động luôn đạt kết quả tốt hơn người dựa vào hỗ trợ mà không có căn cứ: so sánh phải có bằng chứng và không tự phá nhượng bộ.",
    (2025, "de51", 0): "Lặp cơ chế doanh thu quảng cáo ở hai câu liên tiếp: mỗi câu thân bài phải tiến thêm một bước lập luận.",
    (2025, "de52", 1): "Thu hẹp chủ thể thành excessive use khi đề nói công nghệ giao tiếp nói chung; lặp nguyên văn câu kết bài thay vì tổng hợp.",
    (2025, "de52", 2): "Nêu hệ quả giấc ngủ/lo âu nhưng gọi đó là cân trọng lượng: muốn cân phải đặt lợi ích và tác hại cạnh nhau.",
    (2025, "de54", 1): "Minh họa nhân quả gượng ép hoặc lặp cùng một ví dụ ở hai hướng trả lời: ví dụ phải khớp cơ chế của đoạn.",
    (2025, "de55", 0): "Sai hòa hợp chủ ngữ-động từ kiểu which increases; lặp nguyên văn câu ở hai hướng trả lời.",
    (2025, "de60", 3): "Đưa cơ hội nghề nghiệp vào đoạn bàn thích ứng nhu cầu học sinh: mỗi câu phải thuộc mạch lập luận của đoạn.",
    (2025, "de73", 2): "Dùng hai ví dụ liên tiếp mà không có cơ chế/hệ quả ở giữa: đoạn văn cần tiến từ luận điểm đến hệ quả, không chỉ xếp ví dụ.",
    (2025, "de74", 0): "Lặp nguyên văn câu nêu lập trường ở cả hai thân bài: thân bài phải chứng minh lập trường, không nhắc lại nó.",
    (2026, "de65", 2): "Đứt mạch lập luận: câu trước nói rò rỉ khí thải, câu sau lại nói trì hoãn mà không nối hai ý.",
    (2026, "de74", 1): "Nhượng bộ về chi phí nhưng ví dụ lại bàn vi phạm cố ý: ví dụ phải khớp luận điểm của đoạn.",
    (2026, "de84", 2): "Câu so sánh chỉ minh họa một phía: so sánh phải đặt hai phía cạnh nhau trên cùng tiêu chí.",
    (2026, "de85", 2): "Thêm ví dụ sau câu hệ quả làm đứt mạch đoạn: hệ quả phải là bước cuối của đoạn.",
    (2026, "de151", 2): "Ví dụ về tính dự đoán được không nối với lý do tội phạm nguy hiểm/công lý ở câu trước: ví dụ phải chứng minh đúng lý do vừa nêu.",
}

META_SUBS = [
    (r"mở bài câu lập trường", "câu nêu lập trường"),
    (r"Mở bài câu lập trường", "Câu nêu lập trường"),
    (r"mở bài câu 1", "câu mở đầu"),
    (r"Mở bài câu 1", "Câu mở đầu"),
    (r"câu lập trường ở mở bài", "câu nêu lập trường"),
    (r"Câu lập trường ở mở bài", "Câu nêu lập trường"),
    (r"ở mở bài/kết bài", "ở câu nêu lập trường và kết bài"),
    (r"mở bài/kết bài", "câu nêu lập trường và kết bài"),
    (r"mở bài–thân bài–kết bài", "mở bài, thân bài và kết bài"),
    (r"mở bài–kết bài", "mở bài và kết bài"),
    (r"intro–body–kết bài", "mở bài, thân bài và kết bài"),
    (r"ở mọi lập trường", ""),
    (r"mọi lập trường", "mọi hướng trả lời"),
    (r"hai lập trường trùng nhau", "hai hướng trả lời trùng nhau"),
    (r"lập trường trùng nhau", "hướng trả lời trùng nhau"),
    (r"mất ranh giới lập trường", "không phân biệt được hai hướng trả lời"),
    (r"nhãn lập trường", "hướng trả lời đã chọn"),
    (r"nhãn sai", "không khớp hướng trả lời đã chọn"),
    (r"tự mâu thuẫn nhãn lập trường", "tự mâu thuẫn với hướng trả lời đã chọn"),
    (r"Gắn nhãn quan điểm A mạnh hơn nhưng", "Nghiêng về quan điểm A nhưng"),
    (r"quan điểm A mạnh hơn", "quan điểm A"),
    (r"quan điểm B mạnh hơn", "quan điểm B"),
    (r"Quan điểm A mạnh hơn", "Quan điểm A"),
    (r"Quan điểm B mạnh hơn", "Quan điểm B"),
    (r"A-stronger", "quan điểm A"),
    (r"B-stronger", "quan điểm B"),
    (r"stronger stances", "hướng nghiêng hẳn một phía"),
    (r"Cả hai stronger lập trường", "Cả hai hướng nghiêng hẳn một phía"),
    (r"thành integrated trá hình", "thành ý kiến tích hợp trá hình"),
    (r"thành integrated", "thành ý kiến tích hợp"),
    (r"là integrated", "là ý kiến tích hợp"),
    (r"gần integrated", "gần ý kiến tích hợp"),
    (r"như integrated", "như ý kiến tích hợp"),
    (r"Integrated biến thành", "Ý kiến tích hợp biến thành"),
    (r"Integrated thiếu", "Ý kiến tích hợp thiếu"),
    (r"Integrated chỉ", "Ý kiến tích hợp chỉ"),
    (r"Integrated thêm", "Ý kiến tích hợp thêm"),
    (r"Integrated phải", "Ý kiến tích hợp phải"),
    (r"Integrated là", "Ý kiến tích hợp là"),
    (r"Integrated phân", "Ý kiến tích hợp phân"),
    (r"Integrated giữ", "Ý kiến tích hợp giữ"),
    (r"Integrated cần", "Ý kiến tích hợp cần"),
    (r"Integrated được", "Ý kiến tích hợp được"),
    (r"integrated phải", "ý kiến tích hợp phải"),
    (r"integrated mới", "ý kiến tích hợp mới"),
    (r"integrated chia", "ý kiến tích hợp chia"),
    (r"integrated kết hợp", "ý kiến tích hợp kết hợp"),
    (r"integrated lồng", "ý kiến tích hợp lồng"),
    (r"integrated dùng lại", "ý kiến tích hợp dùng lại"),
    (r"integrated và", "ý kiến tích hợp và"),
    (r"integrated/view stronger", "ý kiến tích hợp hoặc nghiêng một phía"),
    (r"integrated \(bối cảnh", "ý kiến tích hợp (bối cảnh"),
    (r"\(đó là integrated\)", "(đó là ý kiến tích hợp)"),
    (r"mở đường integrated", "mở đường cho ý kiến tích hợp"),
    (r"phân biệt integrated", "phân biệt với ý kiến tích hợp"),
    (r"bản dịch tiếng Việt", "bản dịch"),
    (r"Bản dịch tiếng Việt", "Bản dịch"),
    (r"chuỗi lập luận", "mạch lập luận"),
    (r"trong chuỗi", "trong mạch lập luận"),
    (r"lạc chuỗi", "lạc mạch lập luận"),
    (r"đứt chuỗi đoạn", "đứt mạch đoạn"),
    (r"Chuỗi minh họa", "Minh họa"),
    (r"Chuỗi Thân bài 2 quan điểm A: ", ""),
    (r"hướng lập luận thay thế", "hướng lập luận khác"),
    (r"hướng lập luận khác chỉ nói", "hướng trả lời khác chỉ nói"),
    (r"Nhãn opposing view", "Cách gọi quan điểm đối lập"),
    (r"nhãn opposing view", "cách gọi quan điểm đối lập"),
    (r"Nhãn so sánh", "Câu so sánh"),
    (r"Nhãn view không khớp thứ tự intro\.",
     "Thứ tự hai quan điểm ở thân bài không khớp thứ tự đã giới thiệu ở mở bài."),
    (r"Để nhãn mặc định che mất lập trường tích cực: ghi rõ xu hướng tích cực ngay ở lập trường\.",
     "Che mất lập trường tích cực: ghi rõ xu hướng tích cực ngay ở câu nêu lập trường."),
    (r"Gắn nhãn Hệ quả cho câu điều kiện/yêu cầu\.",
     "Gọi câu điều kiện/yêu cầu là hệ quả: hệ quả phải là kết quả suy ra từ ý trước."),
    (r"Dùng nhãn illiterate adults lặp lại thay cho mô tả tôn trọng, cụ thể\.",
     "Lặp lại cách gọi illiterate adults thay cho mô tả tôn trọng, cụ thể về người trưởng thành chưa biết đọc viết."),
    (r"body chính của quan điểm B", "thân bài chính của quan điểm B"),
    (r"ở body chính", "ở thân bài chính"),
    (r"Body nhượng bộ", "Thân bài nhượng bộ"),
    (r"Body chính", "Thân bài chính"),
    (r"Thân bài 1/2", "Hai thân bài"),
    (r"Thân bài 1 quan điểm A, Thân bài 2 quan điểm B",
     "Thân bài 1 bàn quan điểm A, thân bài 2 bàn quan điểm B"),
    (r"\bverdict\b", "phán quyết"),
    (r"\bVerdict\b", "Phán quyết"),
    (r"\bstance\b", "lập trường"),
    (r"\bslot\b", "câu"),
    (r"\broute\b", "hướng lập luận"),
    (r"primary", "chính"),
    (r"Primary", "Chính"),
    (r"calque; dùng", "dịch sát chữ; dùng"),
    (r": calque\.", ": dịch sát chữ, không tự nhiên."),
    (r"là calque\.", "là dịch sát chữ, không tự nhiên."),
    (r"Sai hoà hợp", "Sai hòa hợp"),
    (r"câu dùng lại ở", "lặp lại câu ở"),
    (r"câu dùng lại: ", ""),
    (r"dùng lại cùng một câu", "lặp lại cùng một câu"),
    (r"giống hệt nhau", "giống hệt nhau"),
    (r"pha loãng mức hoàn toàn", "làm yếu mức hoàn toàn"),
    (r"(?<!làm )mờ lập trường", "làm mờ lập trường"),
    (r"đảo lập trường", "đảo ngược lập trường"),
    (r"leakage", "rò rỉ"),
    (r"conditional theo skill type", "có điều kiện theo loại kỹ năng"),
    (r"only where", "chỉ trong trường hợp"),
    (r"distance learning", "học từ xa"),
    (r"harm và personal circumstances", "tác hại và hoàn cảnh cá nhân"),
    (r"adapt/surrendering control", "thích ứng/từ bỏ quyền kiểm soát"),
    (r"alternatives thường", "biện pháp thay thế thường"),
    (r"adopt quan điểm A", "bảo vệ quan điểm A"),
    (r"Opinion phải", "Ý kiến riêng phải"),
    (r"Opinion có thể", "Ý kiến riêng có thể"),
    (r"Opinion: ", "Ý kiến riêng: "),
    (r"Opinion A-stronger", "Ý kiến nghiêng về quan điểm A"),
    (r"Opinion B-stronger", "Ý kiến nghiêng về quan điểm B"),
    (r"opinion tổng hợp", "ý kiến tổng hợp"),
    (r"opinion rõ", "ý kiến rõ"),
    (r"opinion phải", "ý kiến phải"),
    (r"view nào thuyết phục hơn", "quan điểm nào thuyết phục hơn"),
    (r"view nói chung", "quan điểm nói chung"),
    (r"view stronger", "nghiêng một phía"),
    (r"forecast", "báo trước"),
    (r"Disagree nhưng mở bài/thân bài viết largely disagree",
     "Đề chỉ hỏi đồng ý hay không mà viết largely disagree"),
    (r"nhãn và văn bản lệch mức", "mức lập trường không khớp dạng đề"),
    (r"cụm then chốt phải có nguyên văn trong câu",
     "cụm từ trọng tâm phải khớp nội dung câu"),
    (r"cụm then chốt", "cụm từ trọng tâm"),
    (r"Cụm then chốt", "Cụm từ trọng tâm"),
    (r"Quan điểm ([AB]) stronger", r"Quan điểm \1 chiếm ưu thế"),
    (r"quan điểm ([AB]) stronger", r"quan điểm \1 chiếm ưu thế"),
    (r"\bstronger\b", "chiếm ưu thế"),
    (r"\bIntegrated\b", "Ý kiến tích hợp"),
    (r"\bintegrated\b", "ý kiến tích hợp"),
    (r"body chính", "thân bài chính"),
    (r"trong cùng chuỗi", "trong cùng mạch lập luận"),
]


def clean_meta(text, where):
    out = text
    for pat, repl in META_SUBS:
        out = re.sub(pat, repl, out)
    out = re.sub(r"\s+", " ", out).strip()
    out = out.replace(" .", ".").replace(" ,", ",")
    if out != text:
        bump("qa_meta_cleaned", f"{where}: {out[:90]}")
    return out


# ------------------------------------------------------------------ hints
HINT_FUNC_END = {"a", "an", "the", "to", "of", "for", "with", "without",
                 "by", "in", "on", "at", "from", "into", "across",
                 "alongside", "before", "after", "when", "while", "and",
                 "or", "but", "that", "which", "who", "as", "than",
                 "more", "most", "very", "so", "such", "each", "every",
                 "any", "some", "no", "its", "their", "his", "her",
                 "our", "your", "my", "this", "these", "those", "long",
                 "well", "far", "much", "many", "few", "own", "same",
                 "other", "another", "first", "new", "local", "current"}
# Hand hint rewrites keyed by (answer, sentence fragment).
HINT_HAND = [
    ("increase", "increase anxiety and emotional",
     "Động từ kết hợp với “anxiety and emotional fatigue” trong câu mẫu."),
    ("remain", "remain better informed without",
     "Động từ đi với cụm tính từ “better informed” trong câu mẫu."),
    ("report", "must report reality objectively, including",
     "Động từ kết hợp với “reality objectively” trong câu mẫu."),
    ("giving", "giving priority to uplifting",
     "Phân từ bổ nghĩa đi với “priority to uplifting stories” trong câu mẫu."),
    ("rising", "rising housing costs",
     "Tính từ đứng trước “housing costs” trong cụm danh từ của câu mẫu."),
    ("decline", "decline in births",
     "Danh từ then chốt đi với “in births” trong câu mẫu."),
    ("fall", "fall behind before they",
     "Động từ kết hợp với “behind” trong câu mẫu."),
    ("donated", "donated by a local",
     "Phân từ bổ nghĩa đi với “by a local family” trong câu mẫu."),
    ("preserve", "preserve the object alongside",
     "Động từ kết hợp với “the object” trong câu mẫu."),
    ("moved", "ideas moved across borders",
     "Động từ chính ở thì quá khứ, đi với “across borders” trong câu mẫu."),
    ("needs", "respond to needs that",
     "Danh từ then chốt đi với mệnh đề quan hệ “that many communities share” trong câu mẫu."),
    ("shifts", "shifts environmental costs across",
     "Động từ kết hợp với “environmental costs across borders” trong câu mẫu."),
    ("address", "address the source before",
     "Động từ kết hợp với “the source” trong câu mẫu."),
    ("testing", "testing requirements",
     "Danh từ bổ nghĩa đứng trước “requirements” trong cụm danh từ của câu mẫu."),
    ("kept", "kept current, saving",
     "Phân từ bị động đi với tính từ bổ ngữ “current” trong câu mẫu."),
    ("deal", "deal with misuse long",
     "Động từ kết hợp với “with misuse” trong câu mẫu."),
    ("studying", "find studying at university",
     "Danh động từ làm tân ngữ sau “find”, đi với “at university” trong câu mẫu."),
    ("starting", "for starting a family",
     "Danh động từ sau giới từ “for”, đi với “a family” trong câu mẫu."),
]


def fix_hint(en, cloze, where):
    hint = cloze.get("hintVi") or ""
    if not hint:
        return
    if hint in {new for _, _, new in HINT_HAND}:
        return
    ans = cloze["span"]["text"]
    for answer, frag, new in HINT_HAND:
        if ans.lower() == answer and frag in en and hint != new:
            cloze["hintVi"] = new
            bump("hint_hand_fix", f"{where}: {new[:80]}")
            return
    m = re.search(r"“([^”]+)”", hint)
    if not m:
        return
    quoted = m.group(1).strip()
    words = quoted.split()
    if not words or words[-1].strip(",.;:").lower() not in HINT_FUNC_END:
        return
    # Complete the quoted phrase from the sentence when possible:
    # take words after the span up to a clause boundary, cap 4, and
    # trim trailing function words. Fall back to trimming the quote.
    after = en[cloze["span"]["end"]:]
    after = re.split(r"[,;.]", after)[0]
    cand = re.findall(r"[A-Za-z][A-Za-z'’-]*", after)[:4]
    while len(cand) > 1 and cand[-1].lower() in HINT_FUNC_END:
        cand.pop()
    if cand and cand[-1].lower() not in HINT_FUNC_END:
        phrase = " ".join(cand)
    else:
        trimmed = words[:]
        while len(trimmed) > 1 \
                and trimmed[-1].strip(",.;:").lower() in HINT_FUNC_END:
            trimmed.pop()
        phrase = " ".join(trimmed)
    if phrase and phrase != quoted:
        cloze["hintVi"] = hint.replace(f"“{quoted}”", f"“{phrase}”")
        bump("hint_tail_completed", f"{where}: {cloze['hintVi'][:90]}")


# --------------------------------------------------------------- movable
def fix_movable(stance, where):
    for t3 in stance["tab3_sentence_structure"]:
        asm = t3.get("assembly")
        assemblies = asm if isinstance(asm, list) else [asm] if asm else []
        for a in assemblies:
            chunks = {c["id"]: c for c in a.get("chunks", [])}
            for group in a.get("movable", []):
                for cid in list(group.get("ids", [])):
                    chunk = chunks.get(cid)
                    if not chunk:
                        continue
                    txt = chunk["text"]
                    m = re.match(
                        r"^((?:Although|While|Even though|If|When|"
                        r"Because|Since|Unless)\b[^,]+),\s+"
                        r"((?:I|we|they|he|she|it|this|these|those)\b.*)$",
                        txt)
                    if not m:
                        continue
                    concession = m.group(1) + ","
                    main = m.group(2)
                    # split: concession chunk + main-clause chunk,
                    # renumber following chunks and precedence
                    old_chunks = a["chunks"]
                    idx = old_chunks.index(chunk)
                    new_chunks = []
                    for i, c in enumerate(old_chunks):
                        if i == idx:
                            new_chunks.append(
                                {"id": "", "role": "concession_clause",
                                 "text": concession})
                            new_chunks.append(
                                {"id": "", "role": "main_clause",
                                 "text": main})
                        else:
                            new_chunks.append(dict(c))
                    for i, c in enumerate(new_chunks):
                        c["id"] = f"c{i + 1}"
                    a["chunks"] = new_chunks
                    a["precedence"] = [
                        [new_chunks[i]["id"], new_chunks[i + 1]["id"]]
                        for i in range(len(new_chunks) - 1)
                        if i != idx]
                    # concession (now at idx) may move to the end;
                    # main clause and the rest keep their order
                    conc_id = new_chunks[idx]["id"]
                    group["ids"] = [conc_id]
                    group["variants"] = {conc_id: {
                        "initial": concession,
                        "final": ", " + concession[:-1].lower()
                        if False else ", "
                        + concession[0].lower() + concession[1:-1]}}
                    bump("movable_main_clause_split",
                         f"{where}/{t3['slot']}: {concession}")


# ---------------------------------------------------------------- frames
DE98_FRAMES = {
    "intro1": "Even in an age of [bối cảnh], [chủ thể] are still greatly valued; the question is what [chủ thể] can tell us about [chủ đề] that [đối tượng so sánh] cannot.",
    "intro2": "This essay argues that [chủ thể] reveal [nội dung] in ways that [đối tượng so sánh] alone cannot.",
    "b1s1": "[Chủ thể] + provide + [tân ngữ: unique insights into + danh từ] + that [đối tượng so sánh] cannot replicate.",
    "b1s2": "While [chủ thể] can [động từ], it cannot fully express [danh sách danh từ] or the complexity of [cụm danh từ].",
    "b1s3": "By [V-ing + tân ngữ], [chủ thể] allow [tân ngữ] to [động từ nguyên thể] and [động từ nguyên thể] experiences beyond their own.",
    "b1s4": "[Chủ thể] + [động từ 1], [động từ 2] and [động từ 3] + [tân ngữ/bổ ngữ].",
    "b1s5": "[Chủ thể cụ thể] + convey + [tân ngữ] + in ways [chủ thể so sánh] never could.",
    "b2s1": "[Chủ thể] also convey [tân ngữ] that [đối tượng so sánh] cannot provide on their own.",
    "b2s2": "[Chủ thể] may explain [mệnh đề how], but they cannot tell us [mệnh đề how/what].",
    "b2s3": "By [V-ing + tân ngữ], [chủ thể] help [tân ngữ] reflect on [danh sách danh từ].",
    "b2s4": "[Chủ thể] + gives + [tân ngữ gián tiếp] + [danh sách danh từ] + in ways that [chủ thể so sánh] cannot.",
    "b2s5": "For example, [trường hợp cụ thể] can make [tân ngữ] + [động từ nguyên thể] + rather than merely [V-ing].",
    "conclusion": "[Đối tượng so sánh] can explain [tân ngữ], but [chủ thể] remain uniquely able to communicate [danh sách danh từ].",
}


def fix_frame(rec, where, year=None, pid=None):
    f = rec.get("structure", "")
    if year == 2025 and pid == "de98" and rec.get("slot") in DE98_FRAMES:
        new = DE98_FRAMES[rec["slot"]]
        if f != new:
            rec["structure"] = new
            bump("de98_frame_rewritten", f"{where}: {new[:80]}")
        return
    if "can/may" in f and not re.search(r"\b(can|may|could|might)\b",
                                        rec.get("en", ""), re.I):
        new = f.replace("[chủ thể] can/may [kết quả:",
                        "[chủ thể] + [động từ chính] + [bổ ngữ/kết quả:")
        new = new.replace("+ can/may + [", "+ [động từ chính] + [")
        new = new.replace("can/may [", "[động từ chính] + [")
        new = new.replace("can/may", "[động từ chính]")
        if new != f:
            rec["structure"] = new
            bump("frame_modal_mismatch", f"{where}: {new[:80]}")


# ------------------------------------------------------- position / tab4
POSITION_META = re.compile(
    r"Thân bài \d|mở bài|kết bài|superlative|\bintegrated\b|stronger|"
    r"\bprimary\b|\bdefault\b|\bstance\b|\bslot\b|\broute\b|verdict|"
    r"Position [ABC]|lập trường theo lập trường|nhượng bộ|"
    r"quan điểm [AB] mạnh|B-stronger|A-stronger", re.I)


def fix_position(stance, where):
    pos = (stance.get("position") or "").strip()
    intro2 = next((s for s in stance["slots"] if s["slot"] == "intro2"),
                  None)
    bad = (not pos.endswith((".", "!", "?"))
           or POSITION_META.search(pos)
           or (re.match(r"^(Dù|Mặc dù|Đúng là)\b", pos)
               and not re.search(r"\b(tôi|nhưng)\b", pos, re.I)))
    if bad and intro2 and intro2["vi"].strip() \
            and pos != intro2["vi"].strip():
        stance["position"] = intro2["vi"].strip()
        bump("position_rebuilt", f"{where}: {stance['position'][:90]}")


SECTION_LABEL = {"intro": "Mở bài", "body1": "Thân bài 1",
                 "body2": "Thân bài 2", "conclusion": "Kết bài"}


def tab4_chain(stance):
    by_section, order = {}, []
    for sl in stance["slots"]:
        sec = sl["section"]
        if sec not in by_section:
            by_section[sec] = []
            order.append(sec)
        g = idea_core(sl["idea"]) or gist(sl["vi"])
        if g:
            by_section[sec].append(g[0].lower() + g[1:])
    lines = []
    for sec in order:
        label = SECTION_LABEL.get(sec, sec)
        chain = " → ".join(by_section[sec])
        if sec == "conclusion":
            lines.append(f"{label} khép lại lập trường ở mở bài: {chain}.")
        else:
            lines.append(f"{label}: {chain}.")
    return lines


# ------------------------------------------------------------ named bits
def named_prompt_fixes(p, where):
    year, pid = p["year"], p["id"]
    tab1 = p["tab1_paraphrase"]
    if (year, pid) == (2025, "de10"):
        new = "Đồng ý phần lớn thừa nhận chuyên sâu vẫn thiết yếu nhưng ủng hộ học rộng thêm; không đồng ý phần lớn ưu tiên chuyên sâu; không đồng ý hoàn toàn vẫn cho tự do chọn môn ngoài ngành."
        if tab1["analysis"][2] != new:
            tab1["analysis"][2] = new
            bump("de10_analysis_stance_fixed", new[:90])
    if (year, pid) == (2025, "de58"):
        tab1["analysis"] = [
            "Mệnh đề là đưa thêm nhiều tin tích cực hơn hiện tại (more), không phải chỉ đưa tin tích cực và không phải hạn ngạch tin tích cực.",
            "Giữ chủ thể là truyền thông nói chung: thu hẹp thành phát sóng (broadcast) hoặc tỷ lệ (proportion) làm đổi phạm vi của đề.",
            "Lập trường cần điều kiện tin tích cực đáng tin cậy và vẫn đưa tin xung đột, thất bại, sai phạm chính xác.",
        ]
        tab1["pitfalls"] = [
            "Kết bài lặp nguyên văn câu nêu lập trường mà không tổng hợp lại điều kiện tin cậy.",
            "Thu hẹp truyền thông thành phát sóng hoặc tỷ lệ tin tích cực.",
            "Dựng hạn ngạch tin tích cực để phản bác thay vì mệnh đề đưa thêm tin tích cực (more); lặp lại cùng một câu ở hai đoạn thay vì phát triển ý mới.",
            "Cặp cụm chủ đề: positive news ≠ uplifting reports (uplifting nhấn cảm xúc nâng đỡ).",
        ]
        # (idempotent: values above are the fixed learner text)
    if (year, pid) == (2026, "de153"):
        tp = p.get("topic_pair_correction") or {}
        if tp.get("vi") != "dịch vụ đưa đón học sinh":
            tp["vi"] = "dịch vụ đưa đón học sinh"
            bump("de153_pair_gloss_fixed", "school transport vi")
        for v in p["tab2_vocabulary"]:
            if v["term"] == "school transport" \
                    and v.get("vi") != "dịch vụ đưa đón học sinh":
                v["vi"] = "dịch vụ đưa đón học sinh"
    if (year, pid) == (2026, "de23"):
        # duplicate/inconsistent IPA: tab2 entry must match the verified
        # topic-pair IPA for the same term
        tp = p.get("topic_pair_correction") or {}
        for v in p["tab2_vocabulary"]:
            if v["term"] == tp.get("term") \
                    and v.get("ipa_br") != tp.get("ipa_br"):
                v["ipa_br"] = tp["ipa_br"]
                bump("de23_duplicate_ipa_synced",
                     f"library resources {tp['ipa_br']}")
        # slot order: example (ill1) belongs after s2, before the
        # branch/detail/result chain; branch title Hệ quả -> Cơ chế
        for sk, stance in p["stances"].items():
            for sl in stance["slots"]:
                if sl["slot"].endswith("_six_p_branch") \
                        and sl["title"] == "Hệ quả":
                    sl["title"] = "Cơ chế"
                    bump("de23_branch_title_fixed", f"{sk}/{sl['slot']}")
            for t3 in stance["tab3_sentence_structure"]:
                if t3["slot"].endswith("_six_p_branch") \
                        and t3.get("function") == "Hệ quả":
                    t3["function"] = "Cơ chế"
            for key in ("slots", "tab3_sentence_structure"):
                items = stance[key]
                ill = [x for x in items if "ill1" in x["slot"]]
                if not ill:
                    continue
                rest = [x for x in items if "ill1" not in x["slot"]]
                # insert after the s2 slot of the same section
                sec = ill[0].get("section") or (
                    "body1" if ill[0]["slot"].startswith("b1") else "body2")
                pos = None
                for i, x in enumerate(rest):
                    if x["slot"] in ("b1s2", "b2s2"):
                        pos = i + 1
                if pos is None:
                    continue
                new_items = rest[:pos] + ill + rest[pos:]
                if [x["slot"] for x in new_items] != \
                        [x["slot"] for x in items]:
                    stance[key] = new_items
                    bump("de23_slot_order_fixed", f"{sk}/{key}")
    # topic-pair / tab2 IPA consistency for the duplicated term:
    # the pair IPA is dictionary-verified, tab2 must not show another.
    tp = p.get("topic_pair_correction") or {}
    if tp.get("term") and tp.get("ipa_br"):
        for v in p["tab2_vocabulary"]:
            if v["term"] == tp["term"] and v.get("ipa_br") != tp["ipa_br"]:
                # only sync stress-mark / s-z type duplicates, keep a
                # genuinely different transcription for editorial review
                strip = lambda x: re.sub(r"[ˈˌ]", "", x or "")
                if strip(v.get("ipa_br")) == strip(tp["ipa_br"]) \
                        or (year, pid) == (2026, "de23"):
                    v["ipa_br"] = tp["ipa_br"]
                    bump("pair_tab2_ipa_synced", f"{where}: {v['term']}")


def reorder_year_topic(topic, where):
    """de23 example-slot order in the year file (dict insertion order)."""
    for sk, stance in (topic.get("stances") or {}).items():
        for sec in ("body1", "body2"):
            routes = stance.get(sec) or {}
            for route, records in routes.items():
                if not isinstance(records, dict):
                    continue
                for k, rec in records.items():
                    if k.endswith("_six_p_branch") \
                            and rec.get("title") == "Hệ quả":
                        rec["title"] = "Cơ chế"
                        bump("de23_year_branch_title_fixed",
                             f"{where}/{sk}/{k}")
                ill = [k for k in records if "ill1" in k]
                if not ill:
                    continue
                keys = [k for k in records if "ill1" not in k]
                anchor = "b1s2" if sec == "body1" else "b2s2"
                if anchor not in keys:
                    continue
                pos = keys.index(anchor) + 1
                new_keys = keys[:pos] + ill + keys[pos:]
                if new_keys != list(records):
                    routes[route] = {k: records[k] for k in new_keys}
                    bump("de23_year_slot_order_fixed",
                         f"{where}/{sk}/{sec}")


# ------------------------------------------------------------------ main
def walk_records(obj, where, year=None, pid=None):
    if isinstance(obj, dict):
        if "en" in obj and "idea" in obj and "vi" in obj:
            if obj.get("title"):
                obj["title"] = clean_title(obj["title"], where)
            if obj.get("words"):
                kept = [w for w in obj["words"]
                        if w.lower() in obj["en"].lower()]
                if kept and kept != obj["words"]:
                    bump("cue_words_filtered", f"{where}: {kept}")
                    obj["words"] = kept
            fix_record_idea(obj, where)
            if "structure" in obj:
                fix_frame(obj, where, year, pid)
        for k, v in obj.items():
            walk_records(v, f"{where}/{k}", year, pid)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            walk_records(v, f"{where}[{i}]", year, pid)


def main():
    academic = load("academic-v2.json")
    sources = {2025: load("2025.json"), 2026: load("2026.json")}
    handwriting = load("handwriting.json")

    for p in academic["prompts"]:
        year, pid = p["year"], p["id"]
        where = f"{year}/{pid}"
        fixes = TEXT_FIXES.get((year, pid), [])
        if fixes:
            apply_text_fixes(p, fixes, where)
            if pid in sources[year]:
                apply_text_fixes(sources[year][pid], fixes, where)
        named_prompt_fixes(p, where)

        tab1 = p["tab1_paraphrase"]
        tab1["analysis"] = [clean_meta(t, f"{where}/analysis")
                            for t in tab1.get("analysis", [])]
        pitfalls = []
        for i, t in enumerate(tab1.get("pitfalls", [])):
            if (year, pid, i) in PITFALL_REWRITE:
                new = PITFALL_REWRITE[(year, pid, i)]
                if t != new:
                    bump("pitfall_qa_rewritten", f"{where}[{i}]: {new[:80]}")
                pitfalls.append(new)
            else:
                pitfalls.append(clean_meta(t, f"{where}/pitfalls[{i}]"))
        tab1["pitfalls"] = pitfalls
        for alt in tab1.get("paraphrases", []):
            if alt.get("note"):
                alt["note"] = clean_meta(alt["note"], f"{where}/note")

        for sk, stance in p["stances"].items():
            for sl in stance["slots"]:
                sl["title"] = clean_title(
                    sl["title"], f"{where}/{sk}/{sl['slot']}")
                fix_record_idea(sl, f"{where}/{sk}/{sl['slot']}")
                # frame slot key for de98 hand frames
                if (year, pid) == (2025, "de98"):
                    rec = dict(sl)
                    fix_frame(rec, f"{where}/{sk}/{sl['slot']}",
                              year, pid)
                    sl["structure"] = rec["structure"]
                else:
                    fix_frame(sl, f"{where}/{sk}/{sl['slot']}", year, pid)
            for t3 in stance["tab3_sentence_structure"]:
                if t3.get("function"):
                    t3["function"] = clean_title(
                        t3["function"], f"{where}/{sk}/{t3['slot']}")
            sync_tab3(stance, f"{where}/{sk}")
            fix_movable(stance, f"{where}/{sk}")
            for t3 in stance["tab3_sentence_structure"]:
                if t3.get("cloze"):
                    fix_hint(t3["example_en"], t3["cloze"],
                             f"{where}/{sk}/{t3['slot']}")
            fix_position(stance, f"{where}/{sk}")
            chain = tab4_chain(stance)
            if chain != stance.get("tab4_argument_chain"):
                stance["tab4_argument_chain"] = chain
                bump("tab4_regenerated", f"{where}/{sk}")

    for year, source in sources.items():
        for pid, topic in source.items():
            if (year, pid) == (2026, "de23"):
                reorder_year_topic(topic, f"{year}/{pid}")
            walk_records(topic, f"{year}/{pid}", year, pid)
    walk_records(handwriting, "handwriting", 2026, "de1")

    # de153 gloss also lives in lab-topics.js
    lab_path = ROOT / "lab-topics.js"
    lab = lab_path.read_text(encoding="utf-8")
    old = '"2026-de153": ["school transport", "ˈskuːl ˈtrænspɔːt", "việc đi tới trường"'
    new = '"2026-de153": ["school transport", "ˈskuːl ˈtrænspɔːt", "dịch vụ đưa đón học sinh"'
    if old in lab:
        lab_path.write_text(lab.replace(old, new), encoding="utf-8")
        bump("de153_lab_topics_gloss_fixed", "lab-topics.js 2026-de153")

    save("academic-v2.json", academic)
    save("2025.json", sources[2025])
    save("2026.json", sources[2026])
    save("handwriting.json", handwriting)

    print("round3b_content counts:")
    for k in sorted(counts):
        print(f"  {k}: {counts[k]}")
        if k in examples:
            print(f"    e.g. {examples[k]}")
    print(f"  TOTAL changes: {sum(counts.values())}")


if __name__ == "__main__":
    main()
