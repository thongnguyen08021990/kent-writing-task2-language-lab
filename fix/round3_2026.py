#!/usr/bin/env python3
"""Round-3 blockers, area C (2026 content + guided handwriting).

Transforms academic-v2.json (2026 prompts only), 2026.json and
handwriting.json in place. Idempotent; no commit/push/deploy.

Sampled fixes: de1/guided pen-brush VI + guided meta pitfalls, de6
blanket VI, de16 mental VI, de21 b2s2 VI copy, de51 full-time/at-least
VI, de56 outweigh grammar, de71 emergencies VI, de79 label/meta, de84
screen-time pair, de89 formulas, de94 VI pieces, de99 meta/identity,
de104 conclusion criteria, de109 outweigh VI/most, de114 oversight VI,
de119 paraphrase/megacity, de124/129/134/139 template note + truncated
position + paraphrase, de144 small number, de149 tab4 corrupt, de154
should.

Corpus scans over all 2026 prompts, same patterns fixed everywhere:
verbatim idea=VI, truncated position/gist (incl. tab4 quotes), meta
pitfalls, English topic-pair conditions, pair contradictions (pair term
warned against in tab 1), verbatim paraphrase of the question,
duplicate paraphrases, template paraphrase notes, formula Overall
mismatch, verbatim formula heads, English outweigh in VI, English
stance labels, 'ly doable' corruption.

Run: python3 fix/round3_2026.py && node check.js
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "fix"))
from structure_frames import derive_structure  # noqa: E402

counts = Counter()


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def save(name, obj):
    indent = 1 if name == "academic-v2.json" else 2
    (ROOT / name).write_text(
        json.dumps(obj, ensure_ascii=False, indent=indent) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- gist
_OPENERS = re.compile(
    r"^(Ví dụ|Chẳng hạn|Tuy nhiên|Nhìn chung|Xét tổng thể|Xét chung|Do đó|"
    r"Vì vậy|Hơn nữa|Ngược lại|Trên thực tế|Cụ thể|Đặc biệt|Trong khi đó|"
    r"Thật vậy|Tóm lại|Kết quả là|Phải thừa nhận rằng|Đúng là|"
    r"Xét về tổng thể),\s*")
_TAIL = re.compile(
    r",\s+(vì|dù|mặc dù|khi|trong khi|nhưng|còn|để|vốn|mà|nên|do đó|"
    r"đồng thời|thay vì|chứ không|hơn là)\b")
_FUNC_END = {"và", "hoặc", "từ", "của", "cho", "với", "trong", "khi", "mà",
             "để", "các", "những", "một", "là", "ở", "theo", "về", "như",
             "vì", "đến", "bằng", "không", "thể", "loại", "hơn", "cũng",
             "đã", "sẽ", "đang", "bị", "được", "này", "đó", "ấy"}


def gist(vi, title):
    """Short complete gist: title + main clause of the VI, never the
    full VI verbatim and never a bare truncated prefix of it."""
    core = re.sub(r"\s+", " ", str(vi or "")).strip().rstrip(".")
    # first sentence only when a second sentence follows
    parts = re.split(r"(?<=[.!?])\s+", core)
    if len(parts) > 1 and len(parts[0].split()) >= 6:
        core = parts[0].rstrip(".")
    core = _OPENERS.sub("", core)
    m = re.match(r"^(Những người ủng hộ quan điểm (?:ngược lại|thứ nhất|"
                 r"thứ hai|đối lập|này)|Một số người|Nhiều người) cho rằng\s+(.*)$", core)
    if m:
        core = f"{m.group(1)}: {m.group(2)}"
    # cut subordinate tail at the first tail marker with a long enough head
    for tm in _TAIL.finditer(core):
        head = core[:tm.start()].strip()
        if len(head.split()) >= 7 and head.split()[-1] not in _FUNC_END:
            if " vì " in head and len(head.split(" vì ")[-1].split()) <= 4:
                continue
            core = head
            break
    # still long: cut at a comma/semicolon leaving a complete head
    if len(core.split()) > 18:
        best = None
        for cm in re.finditer(r"[,;]\s+", core):
            head = core[:cm.start()].strip()
            if 8 <= len(head.split()) <= 18 and head.split()[-1] not in _FUNC_END:
                best = head
        if best:
            core = best
    if len(core.split()) > 22:
        # cut at a coordinating conjunction in the second half
        words = core.split()
        for i in range(12, min(len(words), 24)):
            if words[i] in ("và", "hoặc", "nhưng", "còn") and words[i - 1] not in _FUNC_END \
                    and not ("vì" in words[:i] and i - words.index("vì") <= 5):
                core = " ".join(words[:i]).rstrip(",;")
                break
    core = core.strip().rstrip(",;")
    full = re.sub(r"\s+", " ", str(vi or "")).strip().rstrip(".")
    if core == full or core == _OPENERS.sub("", full):
        words = core.split()
        cut = None
        for i in range(len(words) - 1, 6, -1):
            if words[i] in ("và", "hoặc", "nhưng", "còn", "để", "khi", "vì") \
                    and words[i - 1].rstrip(",;") not in _FUNC_END:
                cut = " ".join(words[:i]).rstrip(",;")
                break
        if not cut and len(words) > 12:
            j = 12
            while j > 7 and words[j - 1].rstrip(",;") in _FUNC_END:
                j -= 1
            cut = " ".join(words[:j]).rstrip(",;")
        if cut:
            core = cut
    if core and core[0].islower():
        core = core[0].upper() + core[1:]
    label = re.split(r"\s*\(", str(title or "Ý chính"))[0].strip()
    if core.lower().startswith(label.lower() + ":"):
        return core
    return f"{label}: {core}"


def idea_is_verbatim(idea, vi):
    idea = (idea or "").strip()
    vi = (vi or "").strip().rstrip(".")
    return bool(idea) and (idea == vi or idea.endswith(": " + vi))


# ------------------------------------------------- authored pair conditions
# VI conditions for topic pairs whose exact pair is not in tab2 vocab
# (the other 98 reuse the tab2 VI condition for the identical pair).
PAIR_CONDITIONS_VI = {
    "de22": "Chỉ dùng như cách diễn giải: small households là thuật ngữ nhân khẩu học; households with few members nói rõ tiêu chí ít thành viên nhưng mơ hồ về ngưỡng.",
    "de24": "Chỉ cho sự kiện thi đấu có tổ chức; host sporting events còn gồm lễ khai mạc và trận không tranh giải, host nhấn vai trò đăng cai/cung cấp địa điểm.",
    "de25": "Chỉ khi điểm chính là không có thịt; a vegetarian diet còn loại cá, meat-free vẫn có thể gồm cá.",
    "de26": "Chỉ như cách diễn giải chênh lệch thu nhập; income inequality là khái niệm phân phối đo lường được, the gap gợi chênh lệch đơn giản giữa hai nhóm.",
    "de28": "Chỉ khi nói khả năng làm một công việc cụ thể; career skills gồm kỹ năng phát triển dài hạn, abilities nhấn năng lực hơn kỹ năng đã học.",
    "de30": "Chỉ như cách diễn giải; child development là thuật ngữ lĩnh vực đã chuẩn hóa, growth nói rõ thêm tăng trưởng thể chất.",
    "de31": "Dùng trong văn thường; equal opportunities là thuật ngữ chính sách về tiếp cận công bằng, equal chances nghe như xác suất kết quả bằng nhau.",
    "de33": "Chỉ như cách diễn giải; competitive sport là thi đấu có tổ chức, sport played to win loại trừ cấu trúc thi đấu mà thắng không phải mục đích duy nhất.",
    "de37": "Chỉ khi điểm chính là đa dạng dinh dưỡng; a balanced diet là đúng tỉ lệ các nhóm chất, chế độ đa dạng vẫn có thể sai tỉ lệ.",
    "de38": "Chỉ khi nói tính di động nói chung; handheld chỉ thiết bị cầm tay, portable video games gồm cả laptop và thiết bị di chuyển được khác.",
    "de40": "Chỉ như cách diễn giải; retirement income là thuật ngữ tài chính chỉ lương hưu và thu nhập từ tiết kiệm, income after retirement có thể gồm việc làm bán thời gian.",
    "de44": "Chỉ cho hành vi mua; consumer behaviour còn gồm sử dụng, thải bỏ, thái độ với thương hiệu và quá trình ra quyết định.",
    "de45": "Chỉ như cách diễn giải nhấn quyền tiếp cận; public libraries là thiết chế do ngân sách công tài trợ, thư viện tư cũng có thể mở cửa cho mọi người.",
    "de47": "Chỉ cho việc chú ý trong giờ học; concentration là tập trung tinh thần bền bỉ, attention có thể chỉ thoáng qua.",
    "de49": "Chỉ khi điểm chính là nguy hiểm; high-risk là phân loại mức rủi ro trung tính, dangerous là phán xét mạnh hơn.",
    "de50": "Chỉ cho nguồn gây hại tiềm ẩn; risks là xác suất/mức độ hại, hazards là những thứ có thể gây hại.",
    "de53": "Chỉ như cách diễn giải; expenditure là thuật ngữ kế toán trang trọng, spending thường hơn và nghe kém kiểm soát hơn.",
    "de54": "Chỉ khi cư dân địa phương cùng dùng vườn; community gardens có thể là vườn phân lô hoặc dự án do tổ chức vận hành cho cộng đồng rộng hơn.",
    "de55": "Chỉ cho tham vọng hướng tới thành công; personal ambition có thể hướng tới danh tiếng, giàu có hay mục tiêu cụ thể, drive nhấn động lực hơn bản thân mục tiêu.",
    "de57": "Chỉ như cách diễn giải; role models là người được ngưỡng mộ làm gương, famous figures to emulate nói rõ việc bắt chước và mất nghĩa người nổi tiếng trên truyền thông.",
    "de58": "Chỉ để đối lập với sách điện tử/sách nói; physical books về nguyên tắc có thể gồm sách viết tay hay chữ nổi, printed chỉ rõ phương thức in.",
    "de59": "Chỉ như cách diễn giải; robotic automation là thuật ngữ đã chuẩn hóa, automation using robots nói rõ phương tiện.",
    "de60": "Chỉ như cách diễn giải; extinction là mất vĩnh viễn trên toàn cầu, disappearance có thể chỉ ở một nơi, natural vẫn phải loại trừ nguyên nhân con người.",
    "de64": "Chỉ cho tập luyện có chủ đích; physical activity còn gồm đi bộ, việc nhà và lao động chân tay, bodily exercise kém tự nhiên hơn physical exercise.",
    "de78": "Chỉ khi nói bất kỳ ngôn ngữ bổ sung nào; foreign chỉ ngôn ngữ không phải tiếng mẹ đẻ/chính thức của nước mình, another có thể là ngôn ngữ chính thức thứ hai.",
    "de84": "Không thay cho television viewing time của đề: screen time gồm mọi màn hình (điện thoại, máy tính bảng), đề chỉ hỏi thời gian xem TV; time spent using screens còn gợi dùng chủ động, screen time gồm cả xem thụ động.",
    "de86": "Văn trang trọng; commercial prospects là triển vọng thành công trong tương lai, business opportunities là cơ hội có thể nắm lấy ngay — không thay prospects cho opportunities.",
    "de93": "Chỉ cho thông tin riêng tư; personal data là thuật ngữ pháp lý/kỹ thuật chỉ dữ liệu gắn với người xác định được, dù công khai hay không — không thu hẹp thành private information.",
    "de96": "Chỉ như cách diễn giải; species loss là thuật ngữ bảo tồn chỉ suy giảm số lượng/tuyệt chủng, disappearance có thể chỉ ở một nơi hoặc tạm thời.",
    "de98": "Chỉ khi nói thực phẩm nói chung; cuisine là phong cách/hệ thống nấu ăn, traditional food có thể là từng món riêng lẻ.",
    "de100": "Ngữ cảnh chính sách giao thông (transit chủ yếu Bắc Mỹ); fare-free chỉ rõ không thu vé, free có thể hiểu miễn cả các khoản phí khác.",
    "de101": "Chỉ khi nói các khoản thu nói chung; fares là giá vé, charges có thể gồm tiền phạt và phí đặt chỗ, public chỉ rõ khu vực công cộng.",
    "de103": "Chỉ khi nói hợp tác nói chung; cross-border chỉ các nước/vùng lân cận, international collaboration có thể ở quy mô toàn cầu.",
    "de104": "Chỉ cho cơ sở tập luyện ở địa phương; community sports facilities phục vụ cộng đồng và gồm thể thao có tổ chức, không chỉ tập thể dục — không thu hẹp thành local exercise facilities.",
    "de105": "Văn thường; a younger look là so sánh và thân mật hơn, youthful appearance mô tả vẻ trẻ trung tự thân.",
    "de106": "Văn trang trọng/pháp lý; repatriate chỉ rõ trả về nước xuất xứ, return rộng hơn, objects rộng hơn artefacts.",
    "de108": "Chỉ cho việc ngăn tội phạm bằng sợ hậu quả; prevention còn gồm thiết kế, giáo dục và biện pháp xã hội loại bỏ cơ hội hay nguyên nhân.",
    "de109": "Chỉ khi tổ chức tư nhân tài trợ; privately funded research cũng có thể do cá nhân/công ty tài trợ, financed nghe như vay vốn — và cụm này mất nghĩa doanh nghiệp trực tiếp thực hiện nghiên cứu.",
    "de111": "Chỉ cho khói khí thải; vehicle emissions còn gồm hạt bay hơi và hạt không từ ống xả, fumes nhấn khí nhìn/ngửi thấy — không thay emissions bằng exhaust fumes.",
    "de112": "Chỉ như cách diễn giải; throwaway culture là thuật ngữ phê phán đã chuẩn hóa, discarding goods nói thẳng hành vi.",
    "de114": "Chỉ khi nói xã hội được nêu làm hình mẫu; an ideal society là quan niệm hoàn hảo, có thể không đạt được.",
    "de116": "Chỉ cho hỗ trợ bằng tiền; financial assistance có thể gồm khoản vay, bảo lãnh và tư vấn, aid gợi giúp đỡ người gặp khó khăn.",
    "de117": "Chỉ cho tuổi do luật định; minimum driving age về nguyên tắc có thể do trường, hãng bảo hiểm hay chủ lao động đặt ra chứ không phải luật.",
    "de118": "Chỉ như cách diễn giải; high-rise là thuật ngữ chuẩn với ngưỡng chiều cao ngầm định, multi-storey đơn thuần có thể chỉ vài tầng.",
    "de119": "Chỉ như cách diễn giải; megacities có ngưỡng dân số (thường trên 10 triệu, đề này hơn 20 triệu), very large cities mơ hồ và làm mất ngưỡng của đề.",
    "de120": "Chỉ khi nói phí khóa học nói chung; tuition là tiền trả cho giảng dạy, course fees có thể gồm các khoản khác.",
    "de129": "Chỉ khi nói môi trường xung quanh nói chung; landscapes là cảnh quan/vùng đất, similar-looking chỉ nhấn vẻ ngoài — đề hỏi places (nơi chốn, cửa hàng, sản phẩm) ngày càng giống nhau, không chỉ cảnh quan.",
    "de133": "Chỉ khi nói phim làm trong nước/khu vực; domestic films là phim nước nhà, locally produced thu hẹp quy mô xuống địa phương.",
    "de135": "Chỉ khi nói giáo dục truyền đạt từ xa; distance learning là thuật ngữ chuẩn cho học không cần đến lớp, remote education rộng và mới hơn — không đồng nhất với online courses.",
    "de136": "Chỉ khi khẳng định tác động chứng minh được; influence có thể dần dần và gián tiếp, impact gợi tác động mạnh hơn, the media chỉ rõ các cơ quan truyền thông — không mở rộng news thành media influence.",
    "de137": "Chỉ như cách diễn giải; retail chains là thuật ngữ kinh doanh, chains of stores nói thẳng, stores chủ yếu là tiếng Anh Bắc Mỹ thay cho shops.",
    "de140": "Chỉ khi nói tham vọng; personal goals có thể khiêm tốn và riêng tư, ambitions mạnh hơn và thường gắn với sự nghiệp — không đồng nhất goals với ambitions.",
    "de141": "Chỉ như cách diễn giải; vehicle-free days là chương trình được chỉ định, days without motor traffic có thể xảy ra vì bất kỳ lý do nào và chỉ ngầm loại trừ xe đạp.",
    "de145": "Chỉ cho mở rộng vật lý/dân số của thành phố; urban growth còn gồm tăng trưởng kinh tế, rapid là kết hợp trang trọng chuẩn.",
    "de146": "Chỉ như cách diễn giải; the search for alien life là cụm đã chuẩn hóa, looking for life beyond Earth thường hơn và bỏ alien.",
    "de151": "Chỉ cho hình phạt tòa án áp đặt không giam giữ; alternatives to prison còn gồm chương trình phục hồi hay điều trị không đóng khung là hình phạt.",
    "de155": "Chỉ như cách diễn giải; exhibitions là triển lãm có tổ chức, displays open to the public có thể thường trực hoặc không chính thức — đề hỏi tác phẩm nghệ thuật công cộng lớn như tượng, không phải triển lãm nói chung.",
}

# ------------------------------------------- meta pitfalls -> learner ones
META_PITFALLS = {
    ("de6", 2): "Biến provide free housing thành trợ cấp tiền thuê một phần: yếu hơn cam kết cấp nhà miễn phí của đề.",
    ("de8", 0): "Dùng this view mà chưa gọi tên quan điểm nào: người đọc không biết đang nói phía nào.",
    ("de8", 2): "Dùng sustainable work mơ hồ: phải nói rõ bền vững về môi trường, tài chính hay sức lao động.",
    ("de9", 2): "Ghi công tuổi thọ tăng chỉ cho y học: bỏ qua dinh dưỡng, vệ sinh và điều kiện sống.",
    ("de10", 1): "Bỏ long trong long before and outside school hours: làm nhẹ thời gian ảnh hưởng của gia đình trước và ngoài giờ học.",
    ("de12", 0): "Mở bài đổi mệnh đề của đề: phải giữ đúng money spent on space technology và lý do not justified.",
    ("de12", 1): "Thêm tiến bộ nhân loại nói chung thay cho lợi ích cụ thể của cách chi tiêu khác.",
    ("de15", 2): "Thêm giá trị kinh tế của hàng không khi lập luận đang bàn phát thải và lựa chọn thay thế.",
    ("de19", 1): "Thân bài và kết bài nói hai lập luận khác nhau: kết bài phải khớp quan điểm đã bảo vệ.",
    ("de62", 0): "Dùng supporters of this view mà không gọi tên quan điểm: phải nói rõ phía ủng hộ hay phản đối điều gì.",
    ("de71", 2): "Bỏ especially for emergencies and online purchases: mất hai trường hợp tiện lợi cụ thể nhất của thẻ tín dụng.",
    ("de72", 1): "Lập trường tích hợp nhưng không tổng hợp: phải nói rõ công việc cho cả thu nhập lẫn đời sống xã hội ở mức nào.",
    ("de79", 1): "Không nêu rõ lập trường positive hay negative ngay ở mở bài: người đọc không thấy phán quyết.",
    ("de84", 1): "Thêm phát triển nhận thức/thể chất, vận động, học tập khi cơ chế đang bàn là giấc ngủ và luyện kỹ năng xã hội.",
    ("de84", 2): "Nhãn so sánh cho câu chỉ minh họa một phía: câu so sánh phải đặt hai phía cạnh nhau.",
    ("de91", 2): "Đổi a small number of major cities thành mọi thành phố lớn: mất giới hạn số lượng của đề.",
    ("de92", 2): "Dịch sustained work thành công việc dài hơn: mất nghĩa công việc bền bỉ, thúc đẩy kỹ năng đọc viết.",
    ("de93", 0): "Nói digital storage/control chung chung: phải nói rõ lưu trữ hay kiểm soát dữ liệu cá nhân nào.",
    ("de94", 1): "Thêm quan hệ tương phản (tuy nhiên) khi câu gốc không đối lập: đổi quan hệ lập luận.",
    ("de96", 0): "Dùng supporters of this view mà không gọi tên: phải nói quan điểm thứ nhất/thứ hai theo thứ tự đoạn.",
    ("de98", 1): "Dịch fast food thành thực phẩm chế biến kỹ: đổi phạm vi, mất nhu cầu cơ sở ăn uống địa phương.",
    ("de99", 1): "Kết luận nói về giới thiệu/gợi ý khi đoạn chỉ kể quan sát hành vi mua: hệ quả không nối với ý trước.",
    ("de99", 2): "Nói fashion trends reflect more mà không nói rõ phản ánh điều gì hơn bắt chước đơn thuần.",
    ("de100", 2): "Nói low-demand overnight chung chung: phải nói rõ tuyến/giờ ít khách nào và hệ quả chi phí ra sao.",
    ("de101", 2): "Thêm trợ cấp có mục tiêu/vé liên thông khi câu đang bàn giá vé: thêm chính sách không có trong lập luận.",
    ("de103", 1): "Dùng supporters of this view mà không gọi tên quan điểm môi trường hay kinh doanh.",
    ("de104", 1): "Dùng supporters of this view mà không gọi tên quan điểm elite hay ordinary people.",
    ("de105", 2): "Thêm mạng xã hội/địa vị khi lập luận đang bàn vẻ ngoài trẻ trung và cơ hội việc làm.",
    ("de110", 1): "Viết social networking platforms algorithms: sai ngữ pháp; thuật toán thuộc về nền tảng, phải dùng sở hữu hoặc mệnh đề quan hệ.",
    ("de110", 2): "Thêm chưa từng có: nâng mức khẳng định vượt quá bằng chứng về ảnh hưởng của mạng xã hội.",
    ("de111", 0): "Dùng supporters of this view mà không gọi tên quan điểm chính phủ hay cá nhân.",
    ("de112", 0): "Thêm khai thác tài nguyên/thiết bị điện tử khi lập luận đang bàn văn hóa dùng rồi bỏ nói chung.",
    ("de115", 2): "Thêm đặt phòng trực tuyến/thu nhập/định kiến khi câu đang bàn lý do đi nước ngoài tăng.",
    ("de118", 0): "Thêm quan hệ tương phản vào quan điểm B khi hai quan điểm chỉ đặt cạnh nhau: đổi quan hệ lập luận.",
    ("de132", 0): "Dùng supporters of this view mà không gọi tên quan điểm tăng trưởng hay môi trường.",
    ("de133", 1): "Thêm show many/prioritise vào mở bài: thêm mức độ ưu tiên đề không nói.",
    ("de133", 2): "Dùng supporters of this view mà không nêu quan điểm nhập phim hay sản xuất trong nước.",
    ("de137", 1): "Dùng supporters of this view mà không nêu quan điểm tích cực hay tiêu cực về cửa hàng giống nhau.",
    ("de140", 0): "Dùng supporters of this view mà không nêu quan điểm xã hội hay tham vọng cá nhân.",
    ("de144", 1): "Đổi independent review/progressive taxation thành minh bạch/quy định chung chung: lệch biện pháp đang đề xuất.",
    ("de146", 0): "Nói cảm biến/vật liệu khi lập luận đang bàn câu hỏi kiểm chứng được và phương pháp kỹ thuật: hai luận điểm khác nhau.",
    ("de148", 0): "Đọc increase như danh từ /ˈɪŋkriːs/ trong boost sales: động từ increase đọc /ɪnˈkriːs/.",
    ("de153", 0): "Hiểu school transport là việc đi tới trường: mất nghĩa dịch vụ đưa đón được cung cấp.",
    ("de153", 1): "Thêm củng cố quan hệ/chăm sóc cá nhân khi lập luận đang bàn đáp ứng nhu cầu và điều chỉnh nếp sinh hoạt của trẻ.",
    ("de153", 2): "Viết childrens thiếu dấu sở hữu: phải là children's transport/needs.",
    ("de155", 0): "Bàn triển lãm công cộng nói chung thay cho tác phẩm nghệ thuật công cộng lớn như tượng của đề.",
    ("de155", 1): "Thêm tưởng niệm/hỗ trợ nghệ sĩ/địa danh khi lập luận đang bàn điểm hẹn và câu chuyện địa phương.",
}
META_PITFALL_RE = re.compile(
    r"\bVI\b|\bEN\b|cụm từ then chốt|Default|không nhãn|bản dịch|mẫu chung|"
    r"khung cấu trúc|tiền lệ|không nguyên văn|Gọi ví dụ|"
    r"Supporters of this view không|Cặp cụm|Gloss|gloss")

# ------------------------------- verbatim / duplicate paraphrase rewrites
# (en, vi, note) replacing a paraphrase copied from the question or a
# duplicate of the other paraphrase.
PARAPHRASE_FIXES = {
    ("de12", 0): ("Spending on technology for exploring space cannot be justified when the same money could be used in more beneficial ways.",
                  "Chi tiêu cho công nghệ khám phá vũ trụ không thể biện minh khi cùng số tiền có thể dùng vào việc có ích hơn.",
                  "Giữ not justified và so sánh more beneficial ways; đổi money spent thành spending."),
    ("de19", 0): ("Greater business and cultural contact between countries is welcomed by some for its positive effects, but feared by others as a threat to national identities.",
                  "Tiếp xúc kinh doanh và văn hóa nhiều hơn giữa các nước được một số người hoan nghênh vì tác động tích cực, nhưng bị người khác lo ngại là mối đe dọa bản sắc dân tộc.",
                  "Giữ cả hai phía positive effects / loss of national identities."),
    ("de21", 0): ("Because food is now transported across the world, consumers can choose from a much wider variety of products.",
                  "Vì thực phẩm nay được vận chuyển khắp thế giới, người tiêu dùng có thể chọn từ nhiều sản phẩm đa dạng hơn hẳn.",
                  "Giữ all over the world và wider variety; không thêm cheaper hay fresher."),
    ("de22", 0): ("In large cities in many countries, people increasingly live alone or in small family units instead of extended families.",
                  "Ở các thành phố lớn tại nhiều nước, người dân ngày càng sống một mình hoặc trong hộ gia đình nhỏ thay vì đại gia đình.",
                  "Giữ alone/small family units đối lập extended families."),
    ("de23", 0): ("Libraries are still valued by some as places for information and books, whereas others regard them as a waste of money and resources now that computers are so advanced.",
                  "Thư viện vẫn được một số người coi trọng như nơi chứa thông tin và sách, trong khi người khác xem chúng là lãng phí tiền và nguồn lực khi máy tính đã rất tiên tiến.",
                  "Giữ advanced computers làm lý do phía B."),
    ("de24", 0): ("Hosting international sports events is seen by some as good for a country and by others as harmful.",
                  "Đăng cai sự kiện thể thao quốc tế được một số người xem là tốt cho một nước, người khác xem là có hại.",
                  "Giữ good/bad ở mức tổng thể, không thêm kinh tế hay uy tín."),
    ("de25", 0): ("It is argued that everyone should adopt a vegetarian diet because meat is not necessary for healthy eating.",
                  "Có ý kiến cho rằng mọi người nên ăn chay vì thịt không cần thiết cho chế độ ăn lành mạnh.",
                  "Giữ everyone và lý do do not need meat."),
    ("de26", 0): ("Reducing the income gap between rich and poor is claimed to be the best way to make society happier.",
                  "Thu hẹp khoảng cách thu nhập giữa giàu và nghèo được cho là cách tốt nhất để xã hội hạnh phúc hơn.",
                  "Giữ the best way và happier society."),
    ("de27", 0): ("Large companies, it is argued, should provide sports and social facilities for local communities.",
                  "Có ý kiến cho rằng các công ty lớn nên cung cấp cơ sở thể thao và xã hội cho cộng đồng địa phương.",
                  "Giữ cả sports và social facilities, chủ thể large companies."),
    ("de28", 0): ("Schools, some argue, should prioritise qualifications and employment skills for career success over traditional academic subjects.",
                  "Một số người cho rằng trường học nên ưu tiên bằng cấp và kỹ năng việc làm cho thành công nghề nghiệp hơn các môn học thuật truyền thống.",
                  "Giữ focus more ... rather than: ưu tiên tương đối, không bỏ hẳn môn học thuật."),
    ("de29", 0): ("Sending messages to intelligent life on other planets is favoured by some scientists but considered too dangerous by others.",
                  "Gửi thông điệp tới sự sống thông minh trên hành tinh khác được một số nhà khoa học ủng hộ nhưng bị người khác coi là quá nguy hiểm.",
                  "Giữ too dangerous ở mức quá nguy hiểm."),
    ("de30", 0): ("Although the family has a strong influence on a child, outside influences are said to play a bigger role in development.",
                  "Dù gia đình ảnh hưởng mạnh tới trẻ, các ảnh hưởng bên ngoài được cho là đóng vai trò lớn hơn trong sự phát triển.",
                  "Giữ so sánh bigger role và nhượng bộ although."),
    ("de31", 0): ("Women should, in some people's view, play an equal role to men in the police or military, while others consider them unsuitable for such jobs.",
                  "Theo một số người, phụ nữ nên giữ vai trò bình đẳng với nam giới trong cảnh sát hoặc quân đội, trong khi người khác coi họ không phù hợp với những công việc đó.",
                  "Giữ equal role và unsuitable, cả police lẫn military."),
    ("de32", 0): ("Too few students in many countries choose to study science subjects.",
                  "Quá ít học sinh ở nhiều nước chọn học các môn khoa học.",
                  "Giữ not enough thành too few; chưa thêm nguyên nhân/hệ quả."),
    ("de33", 0): ("While some children take sport seriously, others play it only in their free time.",
                  "Trong khi một số trẻ coi thể thao nghiêm túc, những trẻ khác chỉ chơi vào thời gian rảnh.",
                  "Giữ đối lập seriously / only in free time."),
    ("de34", 0): ("Although many countries still rely on fossil fuels, some are increasingly turning to alternative energy such as solar and wind power.",
                  "Dù nhiều nước vẫn dựa vào nhiên liệu hóa thạch, một số đang ngày càng chuyển sang năng lượng thay thế như điện mặt trời và gió.",
                  "Giữ increasingly và hai ví dụ solar/wind."),
    ("de35", 0): ("Young people should be free to follow any career they wish, some argue, whereas others believe they should be realistic about their future.",
                  "Người trẻ nên tự do theo đuổi bất kỳ nghề nào mình muốn, một số người lập luận, trong khi người khác tin họ nên thực tế về tương lai.",
                  "Giữ free to pursue any career đối lập realistic."),
    ("de36", 0): ("In many countries, growing numbers of young people leave school without being able to find work.",
                  "Ở nhiều nước, ngày càng nhiều người trẻ rời trường mà không tìm được việc.",
                  "Giữ leaving school but unable to find jobs."),
    ("de37", 0): ("Ensuring a healthy diet is the government's duty, some argue, while others see it as each individual's responsibility.",
                  "Bảo đảm chế độ ăn lành mạnh là nhiệm vụ của chính phủ, một số người lập luận, trong khi người khác xem đó là trách nhiệm của từng cá nhân.",
                  "Giữ duty/responsibility đối lập nhau."),
    ("de38", 0): ("Entertainment such as electronic games on handheld devices is said by some to harm both individuals and society.",
                  "Giải trí như trò chơi điện tử trên thiết bị cầm tay được một số người cho là gây hại cho cả cá nhân và xã hội.",
                  "Giữ both individuals and society."),
    ("de39", 0): ("Western-style clothes are increasingly worn instead of traditional clothes.",
                  "Trang phục kiểu phương Tây ngày càng được mặc thay cho trang phục truyền thống.",
                  "Giữ increasingly và rather than thành instead of."),
    ("de40", 0): ("Retired people should be financially supported by governments, some believe, while others think individuals should save for their own retirement.",
                  "Người nghỉ hưu nên được chính phủ hỗ trợ tài chính, một số người tin, trong khi người khác nghĩ cá nhân nên tự tiết kiệm cho tuổi hưu.",
                  "Giữ financially support và save for their own retirement."),
    ("de106", 0): ("Historical objects, it is argued, should be sent back to their country of origin.",
                  "Có ý kiến cho rằng hiện vật lịch sử nên được gửi trả về nước xuất xứ.",
                  "Giữ should và country of origin."),
    ("de115", 0): ("Travel to other countries is becoming more and more common.",
                  "Đi tới các nước khác đang ngày càng phổ biến.",
                  "Giữ more and more thành becoming more common."),
    ("de116", 0): ("The greatest advantage of being rich, it is claimed, is the opportunity it gives a person to help others.",
                  "Lợi thế lớn nhất của sự giàu có, theo ý kiến này, là cơ hội giúp đỡ người khác mà nó mang lại.",
                  "Giữ the most important thing thành the greatest advantage."),
    ("de117", 0): ("Raising the minimum legal age for driving cars or motorbikes is claimed to be the best way to improve road safety.",
                  "Nâng tuổi tối thiểu hợp pháp để lái ô tô hoặc xe máy được cho là cách tốt nhất cải thiện an toàn đường bộ.",
                  "Giữ the best way và cả cars/motorbikes."),
    ("de119", 0): ("More and more people now live in mega-cities of over 20 million inhabitants.",
                  "Ngày càng nhiều người nay sống ở các siêu đô thị trên 20 triệu dân.",
                  "Giữ increasing numbers và ngưỡng hơn 20 triệu dân; mega-cities giữ nguyên thuật ngữ quy mô."),
    ("de132", 1): ("Economic growth is, for some, the only route out of hunger and poverty; for others, it harms the environment and ought to be halted.",
                   "Tăng trưởng kinh tế, với một số người, là con đường duy nhất thoát đói nghèo; với người khác, nó hại môi trường và nên bị dừng lại.",
                   "Giữ only way và should be stopped ở cả hai phía."),
    ("de135", 1): ("Online courses are increasingly taking the place of face-to-face teaching at universities.",
                   "Khóa học trực tuyến ngày càng thay thế giảng dạy trực tiếp tại đại học.",
                   "Giữ increasingly replacing và face-to-face."),
    ("de138", 1): ("Studying international news as a subject at secondary school is favoured by some students' advocates and dismissed by others as a waste of valuable time.",
                   "Học tin tức quốc tế như một môn ở trường trung học được một phía ủng hộ, phía khác bác bỏ là lãng phí thời gian quý giá.",
                   "Giữ as a subject và wastes valuable time."),
    # duplicates: rewrite the second paraphrase
    ("de123", 1): ("Whether the gains in living standards from economic development outweigh the loss of important social values is open to debate.",
                   "Liệu lợi ích mức sống từ phát triển kinh tế có lớn hơn mất mát giá trị xã hội quan trọng hay không vẫn gây tranh luận.",
                   "Paraphrase thứ hai đóng khung câu hỏi outweigh, giữ living standards và social values."),
    ("de127", 1): ("It is argued that university students should not have to pay any course fees because the government should meet the full cost.",
                   "Có ý kiến cho rằng sinh viên đại học không nên phải trả bất kỳ học phí nào vì chính phủ nên chi trả toàn bộ.",
                   "Giữ full cost và should; không thêm điều kiện thu nhập."),
    ("de129", 1): ("This essay will examine why places around the world are becoming more similar and whether the advantages of that similarity outweigh the disadvantages.",
                   "Bài viết sẽ xét vì sao các nơi trên thế giới ngày càng giống nhau và liệu lợi ích của sự tương đồng đó có lớn hơn bất lợi hay không.",
                   "Paraphrase thứ hai nêu cả hai nhiệm vụ: causes và phán quyết outweigh."),
    ("de130", 1): ("This essay will consider what the arts can reveal about life that science and technology cannot.",
                   "Bài viết sẽ xét nghệ thuật có thể hé lộ điều gì về cuộc sống mà khoa học và công nghệ không thể.",
                   "Paraphrase thứ hai giữ câu hỏi what ... that science cannot."),
    ("de136", 1): ("This essay will examine why news is so influential today and whether that influence is a positive or negative development.",
                   "Bài viết sẽ xét vì sao tin tức ảnh hưởng lớn ngày nay và liệu ảnh hưởng đó là diễn biến tích cực hay tiêu cực.",
                   "Paraphrase thứ hai nêu cả nguyên nhân và phán quyết positive/negative."),
}

# template paraphrase notes (de121-de140) -> prompt-specific notes
TEMPLATE_NOTES = {
    "de121": "Giữ stop teaching with books và cả bốn phương tiện thay thế films, TV, video games, computers.",
    "de122": "Giữ may develop ở mức khả năng tương lai, không khẳng định du lịch vũ trụ đã phổ biến.",
    "de123": "Giữ improves living standards đối lập lose social values; chưa phán quyết outweigh.",
    "de124": "Giữ less common là giảm mức sử dụng, không phải biến mất; paraphrase chưa nêu nguyên nhân/giải pháp.",
    "de125": "Giữ entirely bad ở mức tuyệt đối của phía A và better life today than in the past của phía B.",
    "de126": "Giữ can do nothing và only governments and large companies ở mức tuyệt đối của đề.",
    "de127": "Giữ full tuition costs và all students: không thêm điều kiện thu nhập hay thành tích.",
    "de128": "Giữ are expected to fall ở mức dự đoán, không khẳng định tội phạm chắc chắn giảm.",
    "de129": "Giữ increasingly alike là xu hướng ngày càng giống, không nâng thành khác biệt biến mất.",
    "de130": "Giữ highly valued và what the arts reveal about life: nghệ thuật hé lộ, không chỉ giải trí.",
    "de131": "Giữ prioritise ... rather than: ưu tiên tương đối cho phòng bệnh, không bỏ hẳn chữa bệnh.",
    "de132": "Giữ only way to end hunger and poverty đối lập damages the environment and should be stopped.",
    "de133": "Giữ import foreign films/TV đối lập develop their own productions, cả phim và truyền hình.",
    "de134": "Giữ less influence ... than in the past: so sánh với quá khứ, không nói quảng cáo hết ảnh hưởng.",
    "de135": "Giữ increasingly being replaced: xu hướng đang diễn ra, không phải đã thay thế hoàn toàn.",
    "de136": "Giữ crucial role và influences more than in the past: cả vai trò lẫn mức ảnh hưởng tăng.",
    "de137": "Giữ same shops and products và khung good thing để hai phía đánh giá.",
    "de138": "Giữ as a subject và waste valuable time: môn học riêng, không phải đọc tin trong lớp.",
    "de139": "Giữ excessive pressure: đề đã đánh giá áp lực là quá mức, không làm nhẹ thành pressure nói chung.",
    "de140": "Giữ useful to society đối lập achieve personal ambitions, cả hai mục đích của giáo dục.",
}

# ------------------------------------------------------- global replacements
# Applied to every string in academic-v2 (2026), 2026.json, handwriting.json
# so slot EN/VI edits also reach assembly chunks, tab4 quotes and base data.
REPLACEMENTS = [
    ("bút lông/cọ", "bút lông"),                                    # de1/guided brush
    ("cam kết bao trùm cấp nhà miễn phí", "cam kết cấp nhà miễn phí cho mọi trường hợp"),  # de6
    ("không cam kết bao trùm cấp nhà", "không cam kết cấp nhà cho mọi trường hợp"),
    ("làm hại năng lực nhận thức khi", "làm hại năng lực trí tuệ và tâm lý của trẻ khi"),  # de16
    ("gây hại cho năng lực nhận thức của trẻ", "gây hại cho năng lực trí tuệ và tâm lý của trẻ"),
    ("có hại cho năng lực nhận thức của trẻ", "có hại cho năng lực trí tuệ và tâm lý của trẻ"),
    ("mọi thanh thiếu niên phải tiếp tục đi học tới 18 tuổi",
     "mọi thanh thiếu niên phải học toàn thời gian ít nhất đến 18 tuổi"),  # de51
    ("vì giáo dục miễn phí có thể giúp họ lấy được bằng cấp trước khi áp lực tài chính buộc họ đi làm",
     "vì thời gian học thêm có thể giúp họ hoàn thành bằng cấp hữu ích và tránh quyết định bị áp lực tài chính sớm ép buộc"),
    ("skills shortages outweighs", "skills shortages outweigh"),     # de56 grammar
    ("giúp thanh toán thuận tiện. Tuy nhiên",
     "giúp thanh toán thuận tiện, đặc biệt trong tình huống khẩn cấp và mua sắm trực tuyến. Tuy nhiên"),  # de71
    ("và giúp thanh toán thuận tiện.",
     "và giúp thanh toán thuận tiện, đặc biệt trong tình huống khẩn cấp và mua sắm trực tuyến."),
    ("di chuyển mô hình trên bản sao một ga đường sắt đông đúc",
     "di chuyển các quân mô hình trên sa bàn một ga đường sắt đông đúc"),  # de94 pieces
    ("màn hình đa phương tiện", "trưng bày đa phương tiện"),
    ("cho du khách ở mọi lứa tuổi", "cho khách tham quan ở mọi lứa tuổi"),
    ("xây dựng phong cách riêng, chứ không chỉ sao chép người khác",
     "xây dựng bản sắc cá nhân, chứ không chỉ bắt chước người khác"),  # de99 identity
    ("where they meet specialist needs that clubs cannot meet on their own.",
     "where they meet specialist needs that clubs cannot meet on their own, and further spending should go where it removes the most serious remaining barrier."),  # de104 criteria
    ("khi đáp ứng nhu cầu chuyên biệt mà từng câu lạc bộ không tự đáp ứng được.",
     "khi đáp ứng nhu cầu chuyên biệt mà từng câu lạc bộ không tự đáp ứng được; phần ngân sách bổ sung nên đi tới nơi gỡ rào cản nghiêm trọng nhất còn lại."),
    ("lợi thế của nó outweigh các bất lợi đó", "lợi thế của nó lớn hơn các bất lợi đó"),  # de109
    ("lợi thế outweigh bất lợi", "lợi thế lớn hơn bất lợi"),
    ("outweigh các bất lợi đó", "lớn hơn các bất lợi đó"),
    ("Hầu hết nghiên cứu khoa học ngày nay", "Phần lớn nghiên cứu khoa học ngày nay"),  # de109 most
    ("sự giám sát công khai hiệu quả", "sự giám sát chặt chẽ của công chúng"),  # de114 oversight
    ("lợi ích outweigh căng thẳng", "lợi ích lớn hơn căng thẳng"),   # de119 VI
    ("là nơi sống của tỷ trọng dân số ngày càng tăng",
     "là nơi sinh sống của một bộ phận dân số ngày càng lớn"),       # de119 paraphrase VI
    ("of everyone owning a car", "of requiring everyone to own a car"),  # de154 should
    ("khi mọi người đều sở hữu ô tô", "khi buộc mọi người sở hữu ô tô"),
    ("Việc bất lợi xã hội khi mọi người sở hữu ô tô",
     "Việc bất lợi xã hội khi buộc mọi người sở hữu ô tô"),
    ("Universal ownership of a car, a TV and a fridge would bring benefits",
     "Requiring everyone to own a car, a TV and a fridge would bring benefits"),
    ("Sở hữu phổ quát ô tô, tivi và tủ lạnh mang lợi ích",
     "Buộc mọi người sở hữu ô tô, tivi và tủ lạnh mang lại lợi ích"),
    ("a lý doable priority", "a reasonable priority"),               # tab4 corrupt
    ("journey time lý doable", "thời gian di chuyển hợp lý"),
]

# paraphrase defects in sampled de124/129/134/139 + de144 small number
PARAPHRASE_FIXES.update({
    ("de124", 0): ("Cycling has become a less common form of transport, and this essay will examine why and how bicycle use can be encouraged.",
                   "Đi xe đạp đã trở thành phương tiện đi lại ít phổ biến hơn, và bài viết sẽ xét vì sao cùng cách khuyến khích việc đi xe đạp.",
                   "Giữ less common là giảm mức sử dụng; paraphrase nêu cả hai nhiệm vụ why và how encouraged."),
    ("de129", 0): ("Places around the world are becoming increasingly alike, and this essay will examine the causes and whether the advantages of this similarity outweigh the disadvantages.",
                   "Các nơi trên thế giới ngày càng giống nhau, và bài viết sẽ xét nguyên nhân cùng việc lợi ích của sự tương đồng này có lớn hơn bất lợi hay không.",
                   "Giữ increasingly alike; paraphrase nêu cả causes và phán quyết outweigh."),
    ("de134", 0): ("Advertising has less influence on consumers today than it did in the past, and this essay will examine why and whether this is a positive or negative change.",
                   "Quảng cáo ngày nay ít ảnh hưởng đến người tiêu dùng hơn trước, và bài viết sẽ xét vì sao cùng việc đây là thay đổi tích cực hay tiêu cực.",
                   "Giữ less influence ... than in the past; paraphrase nêu cả why và phán quyết."),
    ("de139", 0): ("Many children face excessive pressure from their parents to succeed, and this essay will examine why parents apply such pressure and whether it is a positive or negative development.",
                   "Nhiều trẻ chịu áp lực quá mức từ cha mẹ để thành công, và bài viết sẽ xét vì sao cha mẹ gây áp lực như vậy cùng việc đây là diễn biến tích cực hay tiêu cực.",
                   "Giữ excessive pressure; paraphrase nêu cả nguyên nhân và phán quyết."),
    ("de144", 0): ("People have different views about whether the extremely high salaries earned by a small number of people are justified or whether governments should cap them.",
                   "Mọi người khác quan điểm về việc mức lương cực cao của một số ít người có hợp lý hay chính phủ nên đặt trần cho chúng.",
                   "Giữ a small number of people và extremely; cap là động từ đặt trần."),
})


def apply_replacements(obj):
    if isinstance(obj, str):
        out = obj
        for old, new in REPLACEMENTS:
            if old in out:
                counts[f"repl:{old[:28]}"] += out.count(old)
                out = out.replace(old, new)
        return out
    if isinstance(obj, list):
        return [apply_replacements(v) for v in obj]
    if isinstance(obj, dict):
        return {k: apply_replacements(v) for k, v in obj.items()}
    return obj


def has_diacritics(text):
    return bool(re.search(r"[àáâãèéêìíòóôõùúýăđơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]",
                          text or ""))


def formula_verbatim(formula, example):
    for seg in re.split(r"\[[^\]]*\]", formula or ""):
        seg = seg.strip(" .,;—-")
        if len(seg.split()) > 7 and seg.lower() in (example or "").lower():
            return True
    return False


def fix_formula(structure, en, title, words):
    """Overall mismatch + verbatim formula head. Returns new structure."""
    new = structure or ""
    if re.search(r"(^|\.\s)Overall,", new) and ("Overall" not in (en or "")):
        new = re.sub(r"(^|\.\s)Overall,\s*", r"\1", new)
        if new and new[0].islower():
            new = new[0].upper() + new[1:]
        counts["formula_overall_removed"] += 1
    elif ("Overall" in (en or "")) and ("Overall" not in new) and new:
        if not new.startswith("["):
            new = "Overall, " + new[0].lower() + new[1:]
            counts["formula_overall_added"] += 1
    if formula_verbatim(new, en):
        derived = derive_structure(en, title, words)
        if derived and derived != new:
            new = derived
            counts["formula_verbatim_derived"] += 1
    return new


def gist_core(vi, title):
    g = gist(vi, title)
    label = re.split(r"\s*\(", str(title or ""))[0].strip()
    if g.startswith(label + ": "):
        g = g[len(label) + 2:]
    return g[0].lower() + g[1:] if g else g


def main():
    academic = load("academic-v2.json")
    base2026 = load("2026.json")
    handwriting = load("handwriting.json")

    prompts = [p for p in academic["prompts"] if p["year"] == 2026]
    for p in prompts:
        for key in list(p.keys()):
            p[key] = apply_replacements(p[key])
    base2026 = apply_replacements(base2026)
    handwriting = apply_replacements(handwriting)
    by_id = {p["id"]: p for p in prompts}

    # ---- sampled structural edits -------------------------------------
    # de21 positive b2s2 VI copied from the negative stance
    for s in by_id["de21"]["stances"]["positive"]["slots"]:
        if s["slot"] == "b2s2":
            s["vi"] = ("Các nước có thể nhập khẩu thực phẩm mà khí hậu của họ không sản xuất được "
                       "và bù đắp thiếu hụt địa phương tạm thời bằng nguồn cung từ nơi khác.")
            counts["de21_b2s2_vi"] += 1
    # de79 wrong-topic label + meta analysis/pitfall
    st = by_id["de79"]["stances"]["default"]
    if "thiết bị" in st["label"]:
        st["label"] = "Tích cực: giới hạn giờ làm bảo vệ người lao động"
        counts["de79_label"] += 1
    by_id["de79"]["tab1_paraphrase"]["analysis"][2] = \
        "Lập trường bài mẫu là tích cực: giới hạn pháp lý bảo vệ người lao động, linh hoạt chỉ cho nhu cầu đỉnh thật có ghi nhận giờ."
    by_id["de79"]["tab1_paraphrase"]["pitfalls"][0] = \
        "Lập trường tiêu cực nhưng kết bài lại ủng hộ giới hạn pháp lý an toàn: mâu thuẫn phán quyết."
    # de109 English labels + analysis with English outweigh
    for sk, label in (("advantages_outweigh", "Lợi ích lớn hơn bất lợi"),
                      ("disadvantages_outweigh", "Bất lợi lớn hơn lợi ích")):
        st = by_id["de109"]["stances"][sk]
        if not has_diacritics(st["label"]):
            st["label"] = label
            counts["de109_label_vi"] += 1
    by_id["de109"]["tab1_paraphrase"]["analysis"][0] = (
        "Lợi ích lớn hơn: tốc độ ứng dụng/thử nghiệm thực tế nặng hơn việc bỏ sót công ích. "
        "Bất lợi lớn hơn: méo mó lựa chọn đề tài/công bố nặng hơn tốc độ sản phẩm.")
    # de119 intro1 slot verbatim from the question
    for sk, st in by_id["de119"]["stances"].items():
        for s in st["slots"]:
            if s["slot"] == "intro1" and s["en"].startswith("Increasing numbers of people are living"):
                s["en"] = "More and more people now live in mega-cities of over 20 million inhabitants."
                s["vi"] = "Ngày càng nhiều người nay sống ở các siêu đô thị trên 20 triệu dân."
                counts["de119_intro1_paraphrase"] += 1
                for t in st["tab3_sentence_structure"]:
                    if t["slot"] == "intro1":
                        t["cloze"] = None
                        t["clozeReasonVi"] = "Câu mở bài diễn đạt lại đề; luyện cấu trúc khung câu thay vì điền từ."
                        t["assembly"] = None
                        t["assemblyReasonVi"] = "Câu mở bài diễn đạt lại đề; luyện khung câu thay vì sắp xếp mảnh câu."
    for st in by_id["de119"]["stances"].values():
        for s in st["slots"]:
            if s["slot"] == "intro1":
                s["words"] = ["More and more people", "over 20 million inhabitants"]
    for st in by_id["de154"]["stances"].values():
        for s in st["slots"]:
            s["words"] = ["requiring everyone to own" if w == "everyone owning" else w
                          for w in s["words"]]
    # de89 formulas: derive every frame from its own sentence
    for st in by_id["de89"]["stances"].values():
        for s in st["slots"]:
            derived = derive_structure(s["en"], s["title"], s["words"])
            if derived and derived != s["structure"]:
                s["structure"] = derived
                counts["de89_formula"] += 1
    # de149 tab4 corrupt/mixed-language chain -> clean learner chain
    by_id["de149"]["stances"]["default"]["tab4_argument_chain"] = [
        "Mở bài: phụ thuộc ô tô cho nhu cầu gia đình, xã hội và công việc, nhưng dùng xe không hạn chế gây vấn đề",
        "Thân bài 1 câu 1 → câu 2: mỗi xe thêm làm chậm mạng lưới và tăng phát thải",
        "Minh họa → cụ thể hóa → hệ quả: đường gần quá tải chiếm chỗ xe buýt, gây chậm trễ cho người không lái",
        "Thân bài 2 câu 1 → câu 2: phương án thay thế đáng tin kết hợp biện pháp hạn chế đổi tiện lợi/chi phí tương đối",
        "Minh họa → cụ thể hóa → hệ quả: chuyến ba điểm đi xe buýt được nếu nối tuyến an toàn và thời gian di chuyển hợp lý",
        "Kết bài: dùng xe không hạn chế gây chậm trễ và tốn đất; kết nối tốt hơn + thu phí có mục tiêu nơi đã có phương án thay thế",
    ]
    counts["de149_tab4"] += 1
    # de104 conclusion criterion clause must reach the assembly chunks
    for t in by_id["de104"]["stances"]["integrated"]["tab3_sentence_structure"]:
        if t["slot"] == "conclusion" and isinstance(t.get("assembly"), list):
            chunks = t["assembly"][1]["chunks"]
            if "most serious remaining barrier" not in " ".join(c["text"] for c in chunks):
                chunks[-1]["text"] += (", and further spending should go where it removes "
                                       "the most serious remaining barrier")
                counts["de104_assembly_criteria"] += 1
    for s in by_id["de104"]["stances"]["integrated"]["slots"]:
        if s["idea"] == "Kết tích hợp: cộng đồng đủ dùng, elite dùng chung":
            s["idea"] = ("Kết tích hợp: cộng đồng đủ dùng, elite dùng chung, "
                         "bổ sung theo rào cản nghiêm trọng nhất")
    # de15 tab4 English sentence with corruption -> VI chain line
    for st in by_id["de15"]["stances"].values():
        st["tab4_argument_chain"] = [
            ("Thân bài 1 → Thân bài 2, câu 1: chuyển thân (tương phản/cân trọng lượng theo lập trường) — "
             "hơn nữa, chuyến bay không thiết yếu đường dài có phương án thay thế thực tế là ưu tiên hợp lý "
             "vì tránh chúng giảm phát thải mà không cắt quyền đi lại hằng ngày cần thiết.")
            if "lý doable" in ch or "reasonable priority" in ch else ch
            for ch in st["tab4_argument_chain"]]
    for st in by_id["de47"]["stances"].values():
        for s in st["slots"]:
            if s["slot"] == "intro1" and "Khó tập trung ở trường ảnh hưởng tới nhiều học sinh" in s["idea"]:
                s["idea"] = "Diễn đạt lại đề: nhiều học sinh khó tập trung ở trường"
    # guided handwriting meta pitfalls -> learner pitfalls
    guided = by_id["de1"].get("guided") or {}
    if guided:
        pits = guided["tab1_paraphrase"]["pitfalls"]
        guided["tab1_paraphrase"]["pitfalls"] = [
            ("Thu hẹp pen thành bút mực hoặc brush thành cọ vẽ: đề nói bút và bút lông nói chung."
             if "cụm từ then chốt" in x and "cắt" in x else
             "Chỉ bàn lợi ích cho làm việc nhóm: phán quyết positive phải xét cả học tập, hành chính và hồ sơ."
             if "mẫu chung" in x else x) for x in pits]
        counts["guided_meta_pitfalls"] += 2

    # ---- corpus: paraphrases, notes, pitfalls, pairs ------------------
    for p in prompts:
        pid = p["id"]
        t1 = p["tab1_paraphrase"]
        for i, pp in enumerate(t1["paraphrases"]):
            fix = PARAPHRASE_FIXES.get((pid, i))
            if fix and pp["en"] != fix[0]:
                pp["en"], pp["vi"], pp["note"] = fix
                counts["paraphrase_rewritten"] += 1
            if pp["note"].startswith("Câu diễn đạt lại ở mở bài giữ chủ thể"):
                pp["note"] = TEMPLATE_NOTES.get(
                    pid, "Giữ nguyên chủ thể, lượng từ và phạm vi của đề; không thêm nguyên nhân hay phán quyết vào paraphrase.")
                counts["template_note_replaced"] += 1
        for i, pf in enumerate(t1["pitfalls"]):
            if (pid, i) in META_PITFALLS and pf != META_PITFALLS[(pid, i)]:
                t1["pitfalls"][i] = META_PITFALLS[(pid, i)]
                counts["meta_pitfall_replaced"] += 1
        tp = p.get("topic_pair_correction")
        if tp and not has_diacritics(tp["near_synonym_conditions"]):
            authored = PAIR_CONDITIONS_VI.get(pid)
            if authored:
                tp["near_synonym_conditions"] = authored
                counts["pair_condition_authored_vi"] += 1
            else:
                match = [v for v in p["tab2_vocabulary"]
                         if v["term"].lower() == tp["term"].lower()
                         and v["near_synonym"].lower() == tp["near_synonym"].lower()]
                if match:
                    tp["near_synonym_conditions"] = match[0]["near_synonym_conditions"]
                    counts["pair_condition_reused_vocab_vi"] += 1
        # pair contradiction: tab1 warns against substituting the pair term
        if tp and "Không thay tự do trong đề này" not in tp["near_synonym_conditions"]:
            for pf in t1["pitfalls"]:
                low = pf.lower()
                if (tp["term"].lower() in low or tp["near_synonym"].lower() in low) and \
                        re.search(r"đổi|thay|dùng|thành|đồng nhất|mở rộng|thu hẹp", low):
                    tp["near_synonym_conditions"] += f" Không thay tự do trong đề này: {pf}"
                    counts["pair_contradiction_warning"] += 1
                    break

    # ---- corpus: positions, slots, tab4 -------------------------------
    for p in prompts:
        for sk, st in p["stances"].items():
            slots = {s["slot"]: s for s in st["slots"]}
            pos = st["position"].strip()
            truncated = ("Kết bài khớp mở bài câu lập trường:" in pos
                         or (pos and pos[-1] not in ".!?"
                             and pos.split()[-1] in _FUNC_END))
            if truncated and {"b1s1", "b2s1", "conclusion"} <= set(slots):
                st["position"] = (
                    f"Thân bài 1: {gist_core(slots['b1s1']['vi'], slots['b1s1']['title'])}. "
                    f"Thân bài 2: {gist_core(slots['b2s1']['vi'], slots['b2s1']['title'])}. "
                    f"Kết bài: {gist_core(slots['conclusion']['vi'], slots['conclusion']['title'])}.")
                counts["position_rebuilt"] += 1
            elif truncated and "intro2" in slots:
                st["position"] = slots["intro2"]["vi"].strip()
                counts["position_rebuilt_intro2"] += 1
            for s in st["slots"]:
                if idea_is_verbatim(s["idea"], s["vi"]):
                    s["idea"] = gist(s["vi"], s["title"])
                    counts["idea_gist_academic"] += 1
                s["structure"] = fix_formula(s["structure"], s["en"], s["title"], s["words"])
            # tab4 truncated quotes: complete from the stance's own slots
            texts = []
            for s in st["slots"]:
                texts += [s["vi"].strip(), s["en"].strip()]
            chain = []
            for ch in st["tab4_argument_chain"]:
                done = ch
                if len(ch) > 60 and ch[-1] not in ".…)]":
                    for t in texts:
                        hit = None
                        for length in range(min(len(t), len(ch)), 30, -1):
                            if ch.endswith(t[:length]) and len(t) > length:
                                hit = (length, t)
                                break
                        if hit:
                            done = ch[:len(ch) - hit[0]] + hit[1]
                            counts["tab4_quote_completed"] += 1
                            break
                chain.append(done)
            st["tab4_argument_chain"] = chain
            # sync tab3 with slots
            for t, s in zip(st["tab3_sentence_structure"], st["slots"]):
                if t["formula"] != s["structure"] or t["example_en"] != s["en"]:
                    t["formula"], t["example_en"] = s["structure"], s["en"]
                    counts["tab3_synced"] += 1

    # ---- base 2026.json + handwriting.json ----------------------------
    def fix_base(obj):
        if isinstance(obj, dict):
            if "idea" in obj and "Khó tập trung ở trường ảnh hưởng tới nhiều học sinh" in str(obj["idea"]):
                obj["idea"] = "Diễn đạt lại đề: nhiều học sinh khó tập trung ở trường"
            if isinstance(obj.get("words"), list):
                obj["words"] = ["requiring everyone to own" if w == "everyone owning" else w
                                for w in obj["words"]]
                if obj.get("en", "").startswith("More and more people now live in mega-cities"):
                    obj["words"] = ["More and more people", "over 20 million inhabitants"]
            if "idea" in obj and "vi" in obj and "en" in obj:
                if idea_is_verbatim(obj["idea"], obj["vi"]):
                    obj["idea"] = gist(obj["vi"], obj.get("title"))
                    counts["idea_gist_base"] += 1
                if obj.get("structure"):
                    obj["structure"] = fix_formula(
                        obj["structure"], obj["en"], obj.get("title"), obj.get("words"))
            for v in obj.values():
                fix_base(v)
        elif isinstance(obj, list):
            for v in obj:
                fix_base(v)

    fix_base(base2026)
    fix_base(handwriting)

    save("academic-v2.json", academic)
    save("2026.json", base2026)
    save("handwriting.json", handwriting)
    for key in sorted(counts):
        if not key.startswith("repl:"):
            print(f"{key}: {counts[key]}")
    print("replacements:", sum(v for k, v in counts.items() if k.startswith("repl:")))
    for key in sorted(counts):
        if key.startswith("repl:"):
            print(f"  {key}: {counts[key]}")


if __name__ == "__main__":
    main()
