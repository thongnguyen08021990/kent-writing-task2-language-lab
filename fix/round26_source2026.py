#!/usr/bin/env python3
"""Round-26 SOURCE-2026 fixes (round20B/E blocking exacts).

Owns ONLY 2026.json + handwriting.json (+ this script).  No overlay
(academic-v2.json), JS, check.js, docs, commit/push/merge/deploy:
the integrator syncs overlay slots from the EN/VI/title/label paths
printed here.  IDs/slot names preserved; EN/VI/idea/titles rewritten
coherently per exact.

Conditional verdicts made unconditional (de93 both outweigh stances,
de132 critics-should-be-stopped in integrated/view_a + view_a
indispensable-not-where + stances distinct, de83 largely_disagree
no balance/automatically, de11 largely_agree schools unnecessary by
the Internet not by recreating school, de33 negative recreational
group in verdict/premise, de113 largely_agree limited concession +
stable body2 degree); strawman/scope (de65 same timetable removed,
de14 fair records-vs-records + learn-how-people-live criterion,
de121 films/TV/games/computers + boredom in body, de69 salary vs
executive pay/bonuses, de7 same strongest criterion both stances);
titles/idea (de129/de30/de93/de134/de33 branch Minh hoa -> Co che
where general/hypothetical, de94 branch examples Co che -> Minh hoa,
de65 Supporters-therefore result -> attributed-claim title
(integrator-resolved to Luan diem chinh (phia duoc neu ten),
matching round26_overlay), de29 branch He qua -> Co che/So
sanh per sentence (integrator-resolved from Doi chieu,
matching round26_overlay), detached ideas de11/de152/de121,
de148 example branch -> Minh hoa); alt reuse (de29 view_b
consultation result, de65 largely_disagree loan/grid alt, de20
distribution+labelling both routes, de76 unequal access developed,
de134 comparison in primary); EN/VI minors (Some -> Mot so de14/de11,
de135 positive conclusion VI conditional + negative intro2 VI,
de155 VI added duoc chon ky, de88 tieu thu tin tuc) and idea
truncations (de69/de11/de33/de136/de132/de7/de4/de113).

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


def idea_replace(de, old, new):
    for path, st, sec, rt, slot, r in records(de):
        if old in r["idea"]:
            _set(path, r, "idea", r["idea"].replace(old, new))


def retitle_by_en(de, en, new_title, old_prefix=None, new_prefix=None):
    for path, st, sec, rt, slot, r in records(de):
        if r["en"] == en and "branch" in slot:
            _set(path, r, "title", new_title)
            if old_prefix and r["idea"].startswith(old_prefix):
                _set(path, r, "idea",
                     new_prefix + r["idea"][len(old_prefix):])


def primary_branches_to_co_che(de):
    for path, st, sec, rt, slot, r in list(records(de)):
        if rt == "primary" and "branch" in slot \
                and r["title"] == "Minh họa":
            _set(path, r, "title", "Cơ chế")
            if r["idea"].startswith("Minh họa:"):
                _set(path, r, "idea", "Cơ chế:" + r["idea"][9:])
            elif r["idea"].startswith("Ví dụ "):
                _set(path, r, "idea", "Cơ chế: " + r["idea"][6:])


# ---------------------------------------------------------------- guards
# (name, de, stance or None, regex over en+vi+idea+title)
GUARDS = [
    ("de93_conditional_when_weak", "de93", None,
     r"outweigh those gains when|greater where|outweigh the "
     r"disadvantages where|advantages are greater where|"
     r"Where records are kept accurate"),
    ("de132_critics_conditional", "de132", None,
     r"should be stopped when|unrestricted growth can damage|"
     r"indispensable for ending hunger and poverty where"),
    ("de83_balance_automatically", "de83", "largely_disagree",
     r"should balance domestic|automatically come first|"
     r"mặc nhiên được ưu tiên"),
    ("de11_recreating_school", "de11", "largely_agree",
     r"structured lessons, feedback and organised peer|"
     r"planned timetable|organised peer activities|"
     r"well-organised home programme"),
    ("de65_same_timetable_agree", "de65", "largely_agree",
     r"same reduction timetable|same date|different implementation "
     r"schedules|cùng một lịch giảm|cùng hạn chót"),
    ("de14_selected_visual", "de14", "largely_agree",
     r"selected visual recordings|ghi hình được chọn lọc"),
    ("de69_executive_bonus_package", "de69", None,
     r"executive rewards are weakly|overall package|bonuses that reward|"
     r"premium includes|A premium can help"),
    ("de29_consultation_view_b", "de29", "view_b_stronger",
     r"consultation must take place before"),
    ("de65_loan_alt_disagree", "de65", "largely_disagree",
     r"international loan could help"),
    ("some_people_nhieu_nguoi", "de14", None, r"Nhiều người lập luận"),
    ("de135_mien_la", "de135", "positive", r"miễn là"),
    ("de155_chon_ky", "de155", None, r"được chọn kỹ"),
    ("de88_tieu_thu_tin", "de88", None, r"tiêu thụ tin tức"),
    ("idea_split_thay_vi", "de69", None, r"thay; vì"),
    ("idea_split_ap_luc", "de33", None, r"áp; lực"),
    ("idea_khong_dong_y_prefix", "de11", None,
     r"Cụ thể hóa: Không đồng ý:"),
    ("de121_idea_khong_dong_y", "de121", None, r"Hệ quả: Không đồng ý:"),
]


def guards():
    g = {}
    for name, de, st, pat in GUARDS:
        n = 0
        for path, s, sec, rt, slot, r in records(de):
            if st and s != st:
                continue
            if re.search(pat, " ".join([r["en"], r["vi"], r["idea"],
                                        r["title"]])):
                n += 1
        g[name] = n
    return g


def exacts():
    # ---------------------------------------------------------- de93
    S("de93", "disadvantages_outweigh", "intro", "intro2",
      en="Keeping personal information digitally can improve "
         "continuity and help resolve errors, but I believe the "
         "disadvantages outweigh those gains because large-scale "
         "retention creates lasting privacy and security risks "
         "that individuals cannot control.",
      vi="Lưu thông tin cá nhân dưới dạng số có thể giúp dịch vụ "
         "liền mạch và xử lý sai sót, nhưng tôi cho rằng bất lợi "
         "lớn hơn những lợi ích đó vì việc lưu giữ trên quy mô "
         "lớn tạo ra rủi ro lâu dài về quyền riêng tư và bảo mật "
         "mà cá nhân không thể kiểm soát.",
      idea="Bất lợi lớn hơn: lưu giữ quy mô lớn, rủi ro lâu dài "
           "không kiểm soát được",
      words=["disadvantages outweigh those gains",
             "lasting privacy and security risks"])
    S("de93", "disadvantages_outweigh", "conclusion", "conclusion",
      en="On balance, I consider the disadvantages greater. The "
         "convenience of continuity does not compensate for the "
         "lasting effects of a copied record or a decision a "
         "person cannot challenge, and those risks arise from "
         "holding large amounts of personal information on "
         "computers in the first place.",
      vi="Xét chung, tôi coi bất lợi lớn hơn. Tiện lợi của việc "
         "nối tiếp dịch vụ không bù hậu quả lâu dài của hồ sơ bị "
         "chép hay quyết định cá nhân không phản biện được, và "
         "những rủi ro đó bắt nguồn ngay từ việc giữ lượng lớn "
         "thông tin cá nhân trên máy tính.",
      idea="Kết bất lợi lớn hơn: tiện lợi không bù hậu quả hồ sơ "
           "bị chép, quyết định không phản biện được",
      words=["disadvantages greater",
             "does not compensate for the lasting effects"])
    S("de93", "advantages_outweigh", "intro", "intro2",
      en="It is true that large databases create privacy, "
         "surveillance and security risks that individuals cannot "
         "easily control. However, I believe the advantages "
         "outweigh the disadvantages because digital storage "
         "makes services faster, easier to verify and better "
         "able to correct errors, even though those risks remain "
         "real.",
      vi="Đúng là cơ sở dữ liệu lớn tạo rủi ro về quyền riêng tư, "
         "giám sát và an ninh mà cá nhân khó kiểm soát. Tuy "
         "nhiên, tôi cho rằng lợi ích lớn hơn bất lợi vì lưu trữ "
         "số giúp dịch vụ nhanh hơn, dễ xác minh hơn và sửa sai "
         "tốt hơn, dù những rủi ro đó vẫn có thật.",
      idea="Lợi ích lớn hơn: dịch vụ nhanh, dễ xác minh, sửa sai "
           "tốt hơn dù rủi ro vẫn có thật",
      words=["advantages outweigh the disadvantages",
             "makes services faster"])
    S("de93", "advantages_outweigh", "conclusion", "conclusion",
      en="On balance, the advantages are greater. Continuity and "
         "a shared record for correcting errors outweigh the "
         "remaining privacy and security risks of holding "
         "personal information on computers.",
      vi="Xét tổng thể, lợi ích lớn hơn. Dịch vụ liền mạch và hồ "
         "sơ chung để sửa sai lớn hơn phần rủi ro còn lại về "
         "quyền riêng tư và bảo mật khi giữ thông tin cá nhân "
         "trên máy tính.",
      idea="Kết lợi ích lớn hơn: liền mạch và hồ sơ chung sửa sai "
           "vượt rủi ro còn lại",
      words=["advantages are greater", "shared record for "
             "correcting errors"])
    S("de93", "advantages_outweigh", "body2", "b2s1",
      en="Digital storage of personal data makes services faster "
         "and easier to verify, and those benefits outweigh the "
         "risks that large databases create.",
      vi="Lưu trữ dữ liệu cá nhân bằng kỹ thuật số giúp dịch vụ "
         "nhanh hơn và dễ xác minh hơn, và những lợi ích đó lớn "
         "hơn rủi ro mà cơ sở dữ liệu lớn tạo ra.",
      idea="Luận điểm chính: lưu trữ số nhanh, dễ xác minh, lợi "
           "ích vượt rủi ro cơ sở dữ liệu lớn",
      words=["makes services faster and easier to verify",
             "benefits outweigh the risks"])
    S("de93", "advantages_outweigh", "body2", "b2s2",
      en="Authorised staff can retrieve an accurate, current "
         "record instantly, so customers are spared repeatedly "
         "providing the same information and errors can be "
         "checked against a shared record; that everyday gain in "
         "continuity and correction is greater than the "
         "remaining risk.",
      vi="Nhân viên được cấp quyền có thể truy xuất ngay hồ sơ "
         "chính xác, cập nhật, nên khách hàng khỏi phải cung cấp "
         "lại cùng thông tin và sai sót có thể được đối chiếu "
         "với hồ sơ chung; lợi ích hằng ngày về tính liền mạch "
         "và khả năng sửa sai đó lớn hơn phần rủi ro còn lại.",
      idea="Lý do trực tiếp: truy xuất ngay hồ sơ chung, liền "
           "mạch và sửa sai vượt rủi ro còn lại",
      words=["retrieve an accurate, current record instantly",
             "checked against a shared record"])
    primary_branches_to_co_che("de93")
    label("de93", "disadvantages_outweigh", "body1", "primary",
          "Chính — cập nhật địa chỉ trong hồ sơ xác minh chung")
    label("de93", "advantages_outweigh", "body2", "primary",
          "Chính — cập nhật địa chỉ trong hồ sơ xác minh chung")

    # ---------------------------------------------------------- de132
    critics = ("Critics of economic growth argue that it damages "
               "the environment and should be stopped, because "
               "pursuing higher output drives fossil-fuel use, "
               "extraction and land conversion.")
    critics_vi = ("Người phê phán tăng trưởng kinh tế cho rằng nó "
                  "gây hại cho môi trường và nên bị dừng lại, vì "
                  "việc theo đuổi sản lượng cao hơn thúc đẩy sử "
                  "dụng nhiên liệu hóa thạch, khai thác tài nguyên "
                  "và chuyển đổi đất.")
    critics_idea = ("Luận điểm chính: người phê phán cho rằng tăng "
                    "trưởng hại môi trường và nên bị dừng lại")
    S("de132", "integrated", "body2", "b2s1", en=critics,
      vi=critics_vi, idea=critics_idea,
      words=["should be stopped", "drives fossil-fuel use"])
    S("de132", "view_a_stronger", "body1", "b1s1", en=critics,
      vi=critics_vi, idea=critics_idea,
      words=["should be stopped", "drives fossil-fuel use"])
    S("de132", "integrated", "intro", "intro2",
      en="Economic growth can help poor societies, but it is "
         "only one way to reduce hunger and poverty. Its gains "
         "should be directed towards unmet needs, and projects "
         "that destroy the resources people live on should be "
         "stopped.",
      vi="Tăng trưởng kinh tế có thể giúp các xã hội nghèo, nhưng "
         "nó chỉ là một cách giảm đói nghèo. Thành quả tăng "
         "trưởng cần hướng đến những nhu cầu chưa được đáp ứng, "
         "và các dự án phá hủy nguồn sống của người dân nên bị "
         "dừng lại.",
      idea="Lập trường của bài: tăng trưởng chỉ là một cách giảm "
           "đói nghèo, dự án phá hủy nguồn sống nên bị dừng",
      words=["only one way to reduce hunger and poverty",
             "directed towards unmet needs"])
    S("de132", "view_a_stronger", "intro", "intro2",
      en="Although economic growth can damage the environment, I "
         "regard it as indispensable for ending hunger and "
         "poverty, because only expanding production creates the "
         "employment, tax revenue and services that poor "
         "societies need at the necessary scale.",
      vi="Dù tăng trưởng kinh tế có thể gây hại cho môi trường, "
         "tôi coi nó là không thể thiếu để chấm dứt đói nghèo, "
         "vì chỉ mở rộng sản xuất mới tạo ra việc làm, nguồn thu "
         "thuế và dịch vụ mà các xã hội nghèo cần ở quy mô cần "
         "thiết.",
      idea="Lập trường của bài: tăng trưởng không thể thiếu để "
           "chấm dứt đói nghèo",
      words=["indispensable for ending hunger and poverty",
             "only expanding production creates"])
    S("de132", "view_a_stronger", "body2", "b2s1",
      en="Economic growth is indispensable for ending hunger and "
         "poverty, because it expands employment, tax revenue "
         "and the resources available for basic services; "
         "redistribution alone cannot create jobs and services "
         "that do not yet exist.",
      vi="Tăng trưởng kinh tế là không thể thiếu để chấm dứt đói "
         "nghèo, vì nó mở rộng việc làm, nguồn thu thuế và nguồn "
         "lực dành cho dịch vụ cơ bản; phân phối lại đơn thuần "
         "không thể tạo ra việc làm và dịch vụ chưa tồn tại.",
      idea="Luận điểm chính: tăng trưởng không thể thiếu để chấm "
           "dứt đói nghèo, phân phối lại đơn thuần không tạo ra "
           "việc làm và dịch vụ chưa tồn tại",
      words=["indispensable for ending hunger and poverty",
             "redistribution alone"])
    S("de132", "view_a_stronger", "conclusion", "conclusion",
      en="I give greater weight to the case for growth. It is "
         "indispensable for ending hunger and poverty because "
         "expanding production creates employment and the revenue "
         "for public services, whereas redistribution alone can "
         "only share resources that already exist. Environmental "
         "damage must be limited, but stopping growth would "
         "remove the means of creating those jobs and services.",
      vi="Tôi coi trọng hơn lập luận ủng hộ tăng trưởng. Nó là "
         "không thể thiếu để chấm dứt đói nghèo vì mở rộng sản "
         "xuất tạo ra việc làm và nguồn thu cho dịch vụ công, "
         "trong khi phân phối lại đơn thuần chỉ có thể chia sẻ "
         "nguồn lực đã tồn tại. Thiệt hại môi trường phải được "
         "hạn chế, nhưng dừng tăng trưởng sẽ loại bỏ phương tiện "
         "tạo ra những việc làm và dịch vụ đó.",
      idea="Khép lập luận: tăng trưởng không thể thiếu để chấm "
           "dứt đói nghèo, phân phối lại chỉ chia nguồn lực đã có",
      words=["indispensable for ending hunger and poverty",
             "redistribution alone can only share"])
    idea_replace("de132",
                 "dừng tăng trưởng hại sinh kế; tăng trưởng",
                 "dừng tăng trưởng hại sinh kế và tăng trưởng")
    idea_replace("de132",
                 "không cần dừng hoàn toàn, nhưng dự án phá hủy "
                 "môi trường nên bị dừng lại",
                 "không cần dừng hoàn toàn nhưng dự án phá hủy "
                 "môi trường nên bị dừng lại")

    # ---------------------------------------------------------- de83
    S("de83", "largely_disagree", "intro", "intro2",
      en="Although national collections deserve protection, I "
         "largely disagree that museums should concentrate on "
         "works showing their own country's history and culture "
         "rather than works from other parts of the world, "
         "because comparison across cultures can deepen "
         "understanding of local heritage.",
      vi="Dù bộ sưu tập quốc gia xứng đáng được bảo vệ, tôi phần "
         "lớn không đồng ý rằng bảo tàng nên tập trung vào tác "
         "phẩm thể hiện lịch sử và văn hóa nước mình thay vì tác "
         "phẩm từ các nơi khác trên thế giới, vì so sánh giữa "
         "các nền văn hóa có thể làm sâu sắc hiểu biết về di sản "
         "địa phương.",
      idea="Không đồng ý: không tập trung trong nước, so sánh làm "
           "sâu hiểu di sản",
      words=["concentrate on works", "comparison across cultures"])
    S("de83", "largely_disagree", "body2", "b2s1",
      en="Museums should not concentrate on works from their own "
         "country rather than works from other parts of the "
         "world, because comparative collections broaden "
         "understanding and place local history in context.",
      vi="Bảo tàng không nên tập trung vào tác phẩm trong nước "
         "thay vì tác phẩm từ các nơi khác trên thế giới, vì bộ "
         "sưu tập so sánh mở rộng hiểu biết và đặt lịch sử địa "
         "phương trong bối cảnh.",
      idea="Không tập trung trong nước: bộ sưu tập so sánh mở "
           "rộng hiểu biết",
      words=["should not concentrate",
             "comparative collections broaden understanding"])
    S("de83", "largely_disagree", "conclusion", "conclusion",
      en="I largely disagree that museums and art galleries "
         "should concentrate on works showing their own "
         "country's history and culture rather than works from "
         "other parts of the world. International works deserve "
         "a substantial place alongside domestic works because "
         "they reveal what makes a domestic object distinctive "
         "and explain how it came to take its present form.",
      vi="Tôi phần lớn không đồng ý rằng bảo tàng và phòng trưng "
         "bày nghệ thuật nên tập trung vào tác phẩm thể hiện "
         "lịch sử và văn hóa nước mình thay vì tác phẩm từ các "
         "nơi khác trên thế giới. Tác phẩm quốc tế xứng đáng có "
         "vị trí đáng kể bên cạnh tác phẩm trong nước vì chúng "
         "chỉ ra nét riêng của một hiện vật trong nước và giải "
         "thích hiện vật đó đã có hình thức hiện nay như thế nào.",
      idea="Kết không đồng ý: không tập trung trong nước, quốc tế "
           "có vị trí đáng kể bên cạnh trong nước",
      words=["should concentrate on works",
             "substantial place alongside domestic works"])

    # ---------------------------------------------------------- de11
    for st in D["de11"]["stances"]:
        S("de11", st, "intro", "intro1",
          vi="Một số người lập luận rằng Internet đã khiến trường "
             "học truyền thống trở nên lỗi thời vì trẻ có thể truy "
             "cập lượng thông tin khổng lồ và học tại nhà hiệu quả "
             "tương đương.",
          idea="Diễn đạt lại đề: một số người cho rằng Internet "
               "khiến trường học lỗi thời, trẻ học tại nhà hiệu "
               "quả tương đương")
    S("de11", "largely_agree", "intro", "intro2",
      en="Although schools can provide direct guidance and social "
         "contact, I largely agree that they are no longer "
         "necessary for most learning because children can access "
         "vast information and explanations on the Internet and "
         "study at home at their own pace.",
      vi="Dù trường học có thể cung cấp hướng dẫn trực tiếp và "
         "tiếp xúc xã hội, tôi phần lớn đồng ý rằng trường học "
         "không còn cần thiết cho phần lớn việc học vì trẻ có "
         "thể truy cập lượng thông tin và bài giải thích khổng "
         "lồ trên Internet và học tại nhà theo nhịp độ riêng.",
      idea="Đồng ý phần lớn: trường không còn cần cho phần lớn "
           "việc học, Internet cho thông tin và giải thích tại nhà",
      words=["no longer necessary for most learning",
             "study at home at their own pace"])
    S("de11", "largely_agree", "conclusion", "conclusion",
      en="I largely agree that schools are no longer necessary "
         "for most learning: the Internet gives children "
         "information, explanations and practice they can revisit "
         "at their own pace at home. Direct guidance and social "
         "contact remain benefits of schools, but they do not "
         "make a physical school necessary for children to learn "
         "effectively.",
      vi="Tôi phần lớn đồng ý rằng trường học không còn cần "
         "thiết cho phần lớn việc học: Internet cho trẻ thông "
         "tin, bài giải thích và bài luyện tập mà các em có thể "
         "xem lại theo nhịp độ riêng tại nhà. Hướng dẫn trực "
         "tiếp và tiếp xúc xã hội vẫn là lợi ích của trường học, "
         "nhưng chúng không khiến trường học trực tiếp trở nên "
         "cần thiết để trẻ học hiệu quả.",
      idea="Kết đồng ý phần lớn: trường không còn cần cho phần "
           "lớn việc học nhờ Internet tại nhà",
      words=["no longer necessary for most learning",
             "revisit at their own pace"])
    S("de11", "largely_agree", "body2", "b2s1",
      en="The Internet makes schools unnecessary for most "
         "learning because it puts information, explanations and "
         "practice within reach at home, rather than confining "
         "them to a classroom timetable.",
      vi="Internet khiến trường học không cần thiết cho phần lớn "
         "việc học vì nó đưa thông tin, bài giải thích và bài "
         "luyện tập đến tận nhà, thay vì giới hạn chúng trong "
         "thời khóa biểu của lớp học.",
      idea="Luận điểm chính: Internet đưa thông tin, giải thích "
           "và luyện tập đến tận nhà",
      words=["makes schools unnecessary for most learning",
             "within reach at home"])
    S("de11", "largely_agree", "body2", "b2s2",
      en="Children can search for an explanation, replay a "
         "demonstration, attempt interactive exercises and check "
         "answers immediately, then move on or revisit difficult "
         "material without waiting for a whole class.",
      vi="Trẻ có thể tìm bài giải thích, xem lại bài hướng dẫn, "
         "làm bài tập tương tác và kiểm tra đáp án ngay, rồi học "
         "tiếp hoặc xem lại phần khó mà không phải chờ cả lớp.",
      idea="Lý do trực tiếp: tìm giải thích, xem lại hướng dẫn, "
           "làm bài tương tác và kiểm tra đáp án ngay tại nhà",
      words=["search for an explanation",
             "check answers immediately"])
    S("de11", "largely_agree", "body2", "b2_six_p_detail",
      en="Interactive exercises can show immediately whether the "
         "answer is correct and let the child try a similar "
         "problem straight away.",
      vi="Bài tập tương tác có thể cho biết ngay đáp án có đúng "
         "hay không và cho trẻ thử ngay một bài tương tự.",
      idea="Cụ thể hóa: bài tập tương tác báo đúng sai ngay, thử "
           "lại bài tương tự",
      words=["show immediately whether the answer is correct"],
      routes=["primary"])
    S("de11", "largely_agree", "body2", "b2_six_p_result",
      en="The child can then repeat the type of problem until "
         "the method is secure before moving on to new material.",
      vi="Sau đó trẻ có thể lặp lại dạng bài cho đến khi nắm "
         "chắc phương pháp trước khi chuyển sang nội dung mới.",
      idea="Hệ quả: lặp lại dạng bài đến khi nắm chắc phương pháp",
      words=["repeat the type of problem",
             "until the method is secure"],
      routes=["primary"])
    S("de11", "largely_agree", "body2", "b2_six_a_branch",
      en="A child interested in a topic can also follow links "
         "from an introductory page to maps, recordings and more "
         "advanced explanations that a single classroom textbook "
         "would not contain.",
      vi="Trẻ quan tâm đến một chủ đề cũng có thể theo các liên "
         "kết từ trang giới thiệu đến bản đồ, bản ghi và bài "
         "giải thích nâng cao mà một cuốn sách giáo khoa trong "
         "lớp không chứa hết.",
      idea="Lý do bổ sung: theo liên kết đến bản đồ, bản ghi và "
           "giải thích nâng cao ngoài sách giáo khoa",
      words=["follow links from an introductory page",
             "more advanced explanations"],
      routes=["alternative"])
    S("de11", "largely_agree", "body2", "b2_six_a_detail",
      en="For example, after reading about volcanoes, the child "
         "can watch an eruption, compare diagrams and test "
         "understanding with a quiz in the same session.",
      vi="Chẳng hạn, sau khi đọc về núi lửa, trẻ có thể xem một "
         "vụ phun trào, so sánh sơ đồ và kiểm tra mức độ hiểu "
         "bằng bài trắc nghiệm trong cùng một buổi học.",
      idea="Cụ thể hóa: đọc về núi lửa, xem phun trào, so sơ đồ "
           "và làm trắc nghiệm trong cùng buổi",
      words=["watch an eruption", "test understanding with a quiz"],
      routes=["alternative"])
    S("de11", "largely_agree", "body2", "b2_six_a_result",
      en="That range and immediacy let home study match classroom "
         "learning for most subjects without recreating a school "
         "timetable at home.",
      vi="Phạm vi rộng và tính tức thời đó giúp học tại nhà "
         "ngang với học trong lớp ở phần lớn môn học mà không "
         "cần tái tạo thời khóa biểu của trường tại nhà.",
      idea="Hệ quả: học tại nhà ngang học trong lớp ở phần lớn "
           "môn, không tái tạo thời khóa biểu trường",
      words=["range and immediacy",
             "match classroom learning for most subjects"],
      routes=["alternative"])
    label("de11", "largely_agree", "body2", "alternative",
          "Thay thế — trẻ theo liên kết từ trang giới thiệu đến "
          "bản đồ, bản ghi và giải thích nâng cao")
    # detached / mis-prefixed ideas
    S("de11", "largely_agree", "body1", "b1_six_a_detail",
      idea="Cụ thể hóa: giáo viên giúp học sinh giải thích điều "
           "mình ưu tiên và chia việc công bằng",
      routes=["alternative"])
    S("de11", "largely_disagree", "body2", "b2_six_a_detail",
      idea="Cụ thể hóa: giáo viên giúp học sinh giải thích điều "
           "mình ưu tiên và chia việc công bằng",
      routes=["alternative"])
    S("de11", "completely_disagree", "body2", "b2_six_a_detail",
      idea="Cụ thể hóa: điểm danh, chuyển tiết và hạn chung luyện "
           "sắp xếp thời gian quanh người khác",
      routes=["alternative"])
    S("de11", "completely_disagree", "body2", "b2_six_p_result",
      idea="Hệ quả: bảo vệ, xã hội hóa và nếp giám sát phát "
           "triển trẻ theo cách học tại nhà không bảo đảm tái "
           "tạo cho mọi trẻ",
      routes=["primary"])

    # ---------------------------------------------------------- de33
    S("de33", "negative", "intro", "intro2",
      en="Although structured training can develop discipline "
         "and fitness, I consider the split mainly negative "
         "because children who train seriously face adult-level "
         "pressure, while those who play only for recreation are "
         "treated as less committed and receive less support.",
      vi="Dù tập luyện có tổ chức có thể giúp trẻ rèn kỷ luật và "
         "thể lực, tôi coi sự phân chia này chủ yếu là tiêu cực "
         "vì trẻ tập nghiêm túc chịu áp lực ở mức người lớn, "
         "trong khi trẻ chỉ chơi để giải trí bị coi là kém cam "
         "kết và nhận được ít hỗ trợ hơn.",
      idea="Lập trường của bài: phân chia chủ yếu tiêu cực, nhóm "
           "nghiêm túc chịu áp lực, nhóm giải trí ít hỗ trợ",
      words=["split mainly negative",
             "play only for recreation"])
    S("de33", "negative", "body2", "b2s1",
      en="Serious training can create adult-level pressure, "
         "injury risk and a loss of enjoyment, while recreational "
         "players can be marginalised when status, coaching and "
         "facilities go mainly to selected squads.",
      vi="Tập luyện nghiêm túc có thể tạo áp lực ở mức người "
         "lớn, nguy cơ chấn thương và mất hứng thú, trong khi "
         "người chơi giải trí có thể bị gạt ra ngoài khi vị thế, "
         "huấn luyện và cơ sở vật chất chủ yếu dành cho đội "
         "tuyển chọn.",
      idea="Luận điểm chính: nhóm nghiêm túc chịu áp lực, nhóm "
           "giải trí bị gạt khỏi huấn luyện và cơ sở vật chất",
      words=["adult-level pressure",
             "recreational players can be marginalised"])
    S("de33", "negative", "body2", "b2s2",
      en="Children who specialise too early may train through "
         "pain or feel that self-worth depends on results, and "
         "children who simply want to play may lose regular "
         "opportunities as competitive pathways absorb time and "
         "resources.",
      vi="Trẻ chuyên môn hóa quá sớm có thể tập bất chấp đau "
         "đớn hoặc cảm thấy giá trị bản thân phụ thuộc thành "
         "tích, còn trẻ chỉ muốn chơi có thể mất cơ hội thường "
         "xuyên khi lộ trình thi đấu chiếm hết thời gian và "
         "nguồn lực.",
      idea="Lý do trực tiếp: chuyên môn hóa sớm gây áp lực thành "
           "tích, trẻ chơi giải trí mất cơ hội thường xuyên",
      words=["specialise too early",
             "simply want to play may lose regular opportunities"])
    S("de33", "negative", "body2", "b2_six_a_branch",
      en="A rigid training schedule can also take up pitches, "
         "coaching time and after-school hours that recreational "
         "groups would otherwise use.",
      vi="Lịch tập cứng nhắc cũng có thể chiếm sân, thời gian "
         "huấn luyện và giờ sau học mà các nhóm giải trí lẽ ra "
         "sẽ dùng.",
      idea="Cơ chế: lịch tập cứng chiếm sân, huấn luyện và giờ "
           "của nhóm giải trí",
      words=["take up pitches, coaching time",
             "recreational groups would otherwise use"],
      routes=["editorial_2026_alternative"])
    S("de33", "negative", "body2", "b2_six_a_detail",
      en="Children who want an informal game may then find "
         "facilities booked for selected teams and fewer sessions "
         "open to beginners.",
      vi="Trẻ muốn chơi một trận tự do khi đó có thể thấy cơ sở "
         "đã được đặt cho đội tuyển chọn và ít buổi mở cho người "
         "mới hơn.",
      idea="Cụ thể hóa: sân dành cho đội tuyển chọn, ít buổi cho "
           "người mới và chơi tự do",
      words=["facilities booked for selected teams",
             "fewer sessions open to beginners"],
      routes=["editorial_2026_alternative"])
    S("de33", "negative", "body2", "b2_six_a_result",
      en="The recreational group is therefore squeezed out at "
         "the same time as serious players are pressed to "
         "perform, which makes the overall split harmful to "
         "both groups.",
      vi="Nhóm giải trí vì vậy bị đẩy ra ngoài cùng lúc người "
         "chơi nghiêm túc bị ép phải thể hiện, khiến sự phân "
         "chia tổng thể gây hại cho cả hai nhóm.",
      idea="Hệ quả: nhóm giải trí bị đẩy ra, nhóm nghiêm túc bị "
           "ép thể hiện, cả hai đều hại",
      words=["recreational group is therefore squeezed out",
             "harmful to both groups"],
      routes=["editorial_2026_alternative"])
    label("de33", "negative", "body2", "editorial_2026_alternative",
          "Thay thế — lịch tập cứng chiếm sân, huấn luyện và giờ "
          "của nhóm giải trí")
    S("de33", "negative", "conclusion", "conclusion",
      en="I regard the split as mainly negative because it "
         "harms both groups: serious players face adult-level "
         "pressure and may feel unable to step back, while "
         "recreational players lose status, facilities and "
         "regular opportunities to play. Structured practice can "
         "develop skill, but that benefit does not justify a "
         "division that squeezes out informal play.",
      vi="Tôi coi sự phân chia chủ yếu là tiêu cực vì nó gây "
         "hại cho cả hai nhóm: người chơi nghiêm túc chịu áp "
         "lực ở mức người lớn và có thể thấy khó giảm mức tham "
         "gia, trong khi người chơi giải trí mất vị thế, cơ sở "
         "vật chất và cơ hội chơi thường xuyên. Tập có tổ chức "
         "phát triển kỹ năng, nhưng lợi ích đó không biện minh "
         "cho sự phân chia đẩy lùi chơi tự do.",
      idea="Kết tiêu cực: cả nhóm nghiêm túc lẫn nhóm giải trí "
           "đều bị hại",
      words=["harms both groups",
             "recreational players lose status"])
    primary_branches_to_co_che("de33")
    idea_replace("de33", "áp; lực", "áp lực")

    # ---------------------------------------------------------- de113
    S("de113", "largely_agree", "body1", "b1s1",
      en="Admittedly, relocating large employers would strain "
         "rural housing, services and transport links, and some "
         "firms depend on urban labour pools and suppliers.",
      vi="Phải thừa nhận rằng di dời các doanh nghiệp lớn sẽ gây "
         "áp lực lên nhà ở, dịch vụ và kết nối giao thông ở nông "
         "thôn, và một số công ty phụ thuộc vào nguồn lao động "
         "và nhà cung cấp ở thành phố.",
      idea="Nhượng bộ: di dời gây áp lực hạ tầng nông thôn, một "
           "số công ty phụ thuộc lao động và nhà cung cấp đô thị",
      words=["would strain rural housing",
             "depend on urban labour pools"])
    S("de113", "largely_agree", "body2", "b2s1",
      en="Relocating large companies, factories and their "
         "employees to the countryside can solve much of the "
         "traffic and housing pressure on major cities by "
         "distributing jobs and housing demand more widely.",
      vi="Di dời các công ty lớn, nhà máy và nhân viên của "
         "chúng về nông thôn có thể giải quyết phần lớn áp lực "
         "giao thông và nhà ở lên các thành phố lớn bằng cách "
         "phân bố việc làm và nhu cầu nhà ở rộng hơn.",
      idea="Di dời lớn giải quyết phần lớn áp lực giao thông và "
           "nhà ở ở thành phố lớn",
      words=["solve much of the traffic and housing pressure",
             "distributing jobs and housing demand"])
    S("de113", "largely_agree", "body2", "b2s2",
      en="When employees move with their jobs to regional towns, "
         "fewer workers need to commute into one congested centre "
         "and housing demand shifts with them, so much of the "
         "city's traffic and housing pressure is removed rather "
         "than merely rearranged.",
      vi="Khi nhân viên chuyển theo việc làm tới các thị trấn "
         "vùng, ít lao động phải đi vào một trung tâm ùn tắc và "
         "nhu cầu nhà ở cũng dịch chuyển theo họ, nên phần lớn "
         "áp lực giao thông và nhà ở của thành phố được loại bỏ "
         "thay vì chỉ sắp xếp lại.",
      idea="Nhân viên chuyển theo việc vùng, phần lớn áp lực "
           "giao thông và nhà ở thành phố được loại bỏ",
      words=["move with their jobs to regional towns",
             "traffic and housing pressure is removed"])
    idea_replace("de113", "Việc vùng tăng giảm đi vào trung tâm",
                 "Việc làm ở thị trấn vùng tăng, ít lao động phải "
                 "đi vào trung tâm ùn tắc")
    idea_replace("de113", "Bỏ chuyến dài khỏi hành lang cao điểm",
                 "Mỗi lần chuyển việc loại bỏ một chuyến dài khỏi "
                 "hành lang cao điểm")
    idea_replace("de113", "Đến trước mở rộng gây tranh nguồn cung",
                 "Đến trước khi nhà ở và dịch vụ mở rộng gây "
                 "tranh nguồn cung hạn chế")
    idea_replace("de113", "Làng ít nhà, trường/phòng khám nhỏ",
                 "Làng nhận nhà máy lớn có ít nhà trống và chỉ một "
                 "trường cùng phòng khám nhỏ")
    idea_replace("de113", "Thuê/dịch vụ nơi nhận tăng",
                 "Tiền thuê và nhu cầu dịch vụ ở nơi nhận tăng")

    # ---------------------------------------------------------- de65
    S("de65", "largely_agree", "intro", "intro2",
      en="Although reducing fossil-fuel use will be costly and "
         "difficult for countries with limited grids and capital, "
         "I largely agree that the international community must "
         "act immediately to ensure all nations reduce "
         "consumption of fossil fuels such as gas and oil.",
      vi="Mặc dù giảm sử dụng nhiên liệu hóa thạch sẽ tốn kém và "
         "khó khăn đối với các nước có lưới điện và vốn hạn chế, "
         "tôi phần lớn đồng ý cộng đồng quốc tế phải hành động "
         "ngay để bảo đảm mọi quốc gia giảm tiêu thụ nhiên liệu "
         "hóa thạch như khí đốt và dầu.",
      idea="Đồng ý phần lớn: hành động quốc tế ngay để mọi quốc "
           "gia giảm nhiên liệu hóa thạch, dù tốn kém và khó khăn",
      words=["must act immediately",
             "ensure all nations reduce consumption"])
    S("de65", "largely_agree", "body1", "b1s1",
      en="Admittedly, reducing fossil-fuel consumption will be "
         "costly and difficult where grids and capital are "
         "limited, because energy systems and development needs "
         "differ.",
      vi="Phải thừa nhận rằng giảm tiêu thụ nhiên liệu hóa "
         "thạch sẽ tốn kém và khó khăn ở nơi lưới điện và vốn "
         "hạn chế, vì hệ thống năng lượng và nhu cầu phát triển "
         "khác nhau.",
      idea="Nhượng bộ: giảm nhiên liệu hóa thạch tốn kém, khó "
           "khăn nơi lưới điện và vốn hạn chế",
      words=["costly and difficult",
             "grids and capital are limited"])
    S("de65", "largely_agree", "body1", "b1_six_p_branch",
      en="Closing a coal plant before replacement capacity is "
         "ready can leave a country with an overstretched grid "
         "short of power.",
      vi="Đóng một nhà máy than trước khi công suất thay thế sẵn "
         "sàng có thể khiến một nước có lưới điện quá tải bị "
         "thiếu điện.",
      idea="Cơ chế: đóng nhà máy than trước khi có công suất "
           "thay thế gây thiếu điện",
      title="Cơ chế",
      words=["before replacement capacity is ready",
             "overstretched grid short of power"],
      routes=["primary"])
    S("de65", "largely_agree", "body1", "b1_six_p_detail",
      en="A country with spare low-carbon capacity can replace "
         "much of the lost power quickly, whereas one without it "
         "may have no reliable substitute until new lines and "
         "generators are connected.",
      vi="Một nước có công suất điện ít phát thải dự phòng có "
         "thể nhanh chóng thay phần lớn điện thiếu hụt, còn một "
         "nước không có dự phòng có thể chưa có nguồn thay thế "
         "ổn định trước khi đấu nối đường dây và máy phát mới.",
      idea="Cụ thể hóa: có dự phòng ít phát thải thay điện "
           "nhanh, không dự phòng chưa có nguồn thay thế ổn định",
      words=["spare low-carbon capacity",
             "no reliable substitute"],
      routes=["primary"])
    S("de65", "largely_agree", "body1", "b1_six_p_result",
      en="An abrupt closure without replacement capacity could "
         "interrupt power to hospitals and businesses that depend "
         "on a continuous supply.",
      vi="Đóng cửa đột ngột mà không có công suất thay thế có "
         "thể làm gián đoạn điện cho bệnh viện và doanh nghiệp "
         "cần nguồn liên tục.",
      idea="Hệ quả: đóng đột ngột không công suất thay thế làm "
           "gián đoạn điện bệnh viện và doanh nghiệp",
      words=["without replacement capacity", "interrupt power"],
      routes=["primary"])
    label("de65", "largely_agree", "body1", "primary",
          "Chính — đóng nhà máy than trước khi công suất thay "
          "thế sẵn sàng khiến lưới điện quá tải thiếu điện")
    S("de65", "largely_agree", "conclusion", "conclusion",
      en="I largely agree that the international community must "
         "take immediate action to ensure all nations reduce "
         "consumption of fossil fuels such as gas and oil. "
         "Common expectations can limit delay and the relocation "
         "of fossil-intensive production, while international "
         "funding can help countries with limited grids and "
         "capital meet them.",
      vi="Tôi phần lớn đồng ý rằng cộng đồng quốc tế phải hành "
         "động ngay lập tức để bảo đảm mọi quốc gia giảm tiêu "
         "thụ nhiên liệu hóa thạch như khí đốt và dầu. Yêu cầu "
         "chung có thể hạn chế trì hoãn và việc chuyển hoạt động "
         "sản xuất dùng nhiều nhiên liệu hóa thạch sang nước "
         "khác, còn tài trợ quốc tế có thể giúp các nước có lưới "
         "điện và vốn hạn chế đáp ứng những yêu cầu đó.",
      idea="Kết đồng ý phần lớn: hành động quốc tế ngay, yêu cầu "
           "chung chống trì hoãn, tài trợ cho nước hạn chế lưới "
           "và vốn",
      words=["must take immediate action",
             "Common expectations can limit delay"])
    # attributed-claim result title (largely_disagree concession);
    # integrator-resolved wording matches round26_overlay so a
    # source rerun does not revert the propagated title
    S("de65", "largely_disagree", "body1", "b1_six_p_result",
      title="Luận điểm chính (phía được nêu tên)",
      idea="Luận điểm chính (phía được nêu tên): chỉ cam kết "
           "chung mới hạn chế rò rỉ này và làm mức giảm có ý "
           "nghĩa",
      routes=["primary"])
    # alt loan/grid supported the opposite stance: rewrite against
    # an immediate universal requirement
    S("de65", "largely_disagree", "body2", "b2_six_a_branch",
      en="An immediate universal requirement can force a "
         "lower-income country to cut fossil-fuel generation "
         "before its grid can connect renewable generators to "
         "towns and factories.",
      vi="Một yêu cầu phổ quát ngay lập tức có thể buộc một "
         "nước thu nhập thấp cắt giảm điện hóa thạch trước khi "
         "lưới điện của nước đó nối được nguồn tái tạo với đô "
         "thị và nhà máy.",
      idea="Cơ chế: yêu cầu phổ quát ngay buộc cắt điện hóa "
           "thạch trước khi lưới nối được nguồn tái tạo",
      words=["immediate universal requirement",
             "before its grid can connect"],
      routes=["editorial_2026_alternative"])
    S("de65", "largely_disagree", "body2", "b2_six_a_detail",
      en="Without that connection, new wind or solar projects "
         "cannot deliver enough power to replace the generation "
         "being cut, however willing the country is to reduce "
         "fossil-fuel use.",
      vi="Thiếu kết nối đó, các dự án gió hoặc mặt trời mới "
         "không thể cung cấp đủ điện để thay nguồn đang bị cắt, "
         "dù nước đó sẵn lòng giảm sử dụng nhiên liệu hóa thạch "
         "đến đâu.",
      idea="Cụ thể hóa: thiếu kết nối lưới, gió và mặt trời "
           "không thay đủ điện hóa thạch bị cắt",
      words=["cannot deliver enough power",
             "replace the generation being cut"],
      routes=["editorial_2026_alternative"])
    S("de65", "largely_disagree", "body2", "b2_six_a_result",
      en="The requirement would then create shortages first and "
         "reductions only later, which is why the pace of "
         "reduction should be set nationally according to "
         "capacity rather than imposed immediately on all "
         "nations.",
      vi="Yêu cầu đó khi ấy sẽ tạo thiếu hụt trước và giảm phát "
         "thải chỉ đến sau, vì vậy tốc độ giảm nên do từng nước "
         "đặt theo năng lực thay vì áp đặt ngay lập tức lên mọi "
         "quốc gia.",
      idea="Hệ quả: yêu cầu ngay tạo thiếu hụt trước, tốc độ "
           "giảm nên đặt theo năng lực từng nước",
      words=["create shortages first",
             "pace of reduction should be set nationally"],
      routes=["editorial_2026_alternative"])
    label("de65", "largely_disagree", "body2",
          "editorial_2026_alternative",
          "Thay thế — yêu cầu phổ quát ngay buộc nước thu nhập "
          "thấp cắt điện hóa thạch trước khi lưới nối nguồn tái tạo")

    # ---------------------------------------------------------- de14
    for st in D["de14"]["stances"]:
        S("de14", st, "intro", "intro1",
          vi="Một số người lập luận rằng tư liệu phim và video là "
             "cách tốt hơn tài liệu viết để tìm hiểu cách mọi "
             "người khắp thế giới sinh sống.",
          idea="Đề: một số người cho rằng phim và video tốt hơn "
               "tài liệu viết để hiểu đời sống")
    S("de14", "largely_agree", "intro", "intro2",
      en="Although written documents can provide deeper context "
         "and a wider range of perspectives, I largely agree "
         "that film and video records are the better way to learn "
         "how people around the world live, because they show "
         "everyday routines and interaction directly rather than "
         "leaving readers to reconstruct them from description.",
      vi="Dù tài liệu viết có thể cung cấp bối cảnh sâu hơn và "
         "phạm vi góc nhìn rộng hơn, tôi phần lớn đồng ý rằng tư "
         "liệu phim và video là cách tốt hơn để tìm hiểu cách "
         "mọi người khắp thế giới sinh sống, vì chúng cho thấy "
         "trực tiếp sinh hoạt hằng ngày và tương tác thay vì để "
         "người đọc hình dung lại từ mô tả.",
      idea="Đồng ý phần lớn: phim và video tốt hơn để học cách "
           "mọi người sinh sống, thấy trực tiếp sinh hoạt và "
           "tương tác",
      words=["better way to learn how people",
             "show everyday routines and interaction directly"])
    S("de14", "largely_agree", "body1", "b1s1",
      en="Admittedly, written records can provide deeper context "
         "and a wider range of perspectives on the societies "
         "they describe.",
      vi="Phải thừa nhận rằng tư liệu viết có thể cung cấp bối "
         "cảnh sâu hơn và phạm vi góc nhìn rộng hơn về các xã "
         "hội mà chúng mô tả.",
      idea="Nhượng bộ: tư liệu viết sâu hơn và rộng góc nhìn hơn",
      words=["deeper context",
             "wider range of perspectives"])
    S("de14", "largely_agree", "body2", "b2s1",
      en="For learning how people live, film and video records "
         "have the decisive advantage of showing behaviour, "
         "surroundings, speech and non-verbal interaction at the "
         "same time.",
      vi="Để tìm hiểu cách mọi người sinh sống, tư liệu phim và "
         "video có lợi thế quyết định là cho thấy đồng thời hành "
         "vi, môi trường, lời nói và tương tác phi ngôn ngữ.",
      idea="Thân chính: để học cách mọi người sống, phim và video "
           "cho thấy đồng thời hành vi, môi trường, lời nói, "
           "tương tác",
      words=["For learning how people live",
             "decisive advantage of showing behaviour"])
    S("de14", "largely_agree", "conclusion", "conclusion",
      en="On balance, I largely agree that film and video "
         "records are the better way to learn how people around "
         "the world live. Written documents can explain the "
         "background, but recordings show ordinary routines and "
         "interaction directly, which is what learning how "
         "people live chiefly requires.",
      vi="Xét chung, tôi phần lớn đồng ý rằng tư liệu phim và "
         "video là cách tốt hơn để tìm hiểu cách mọi người khắp "
         "thế giới sinh sống. Tài liệu viết có thể giải thích "
         "bối cảnh, nhưng tư liệu ghi hình cho thấy trực tiếp "
         "sinh hoạt thường ngày và tương tác, đúng điều mà việc "
         "tìm hiểu cách mọi người sinh sống chủ yếu đòi hỏi.",
      idea="Kết đồng ý phần lớn: phim và video tốt hơn để học "
           "cách mọi người khắp thế giới sinh sống",
      words=["better way to learn how people around the world "
             "live", "show ordinary routines and interaction "
             "directly"])

    # ---------------------------------------------------------- de121
    S("de121", "largely_disagree", "intro", "intro2",
      en="Although films, television, video games and computers "
         "can make some material more engaging, I largely "
         "disagree that schools should stop teaching with books. "
         "Students may find some books boring, but boredom is a "
         "reason to choose and teach texts better, not to abandon "
         "sustained reading.",
      vi="Dù phim, truyền hình, trò chơi điện tử và máy tính có "
         "thể làm một số nội dung hấp dẫn hơn, tôi phần lớn "
         "không đồng ý rằng trường học nên ngừng dạy bằng sách. "
         "Học sinh có thể thấy một số sách nhàm chán, nhưng sự "
         "nhàm chán là lý do để chọn và dạy văn bản tốt hơn, "
         "không phải để bỏ đọc kéo dài.",
      idea="Không đồng ý phần lớn: phim, truyền hình, trò chơi "
           "và máy tính hấp dẫn hơn, nhưng sách nhàm chán thì "
           "chọn và dạy tốt hơn",
      words=["films, television, video games and computers",
             "boredom is a reason to choose"])
    S("de121", "largely_disagree", "body1", "b1s1",
      en="Admittedly, films, television, video games and "
         "computers can improve learning when they visualise "
         "processes, provide simulation and allow interactive "
         "practice, and they can engage students who find a "
         "textbook chapter boring.",
      vi="Phải thừa nhận rằng phim, truyền hình, trò chơi điện "
         "tử và máy tính có thể cải thiện học tập khi minh họa "
         "quá trình, cung cấp mô phỏng và cho phép luyện tập "
         "tương tác, đồng thời thu hút học sinh thấy chương "
         "sách giáo khoa nhàm chán.",
      idea="Nhượng bộ: phim, truyền hình, trò chơi và máy tính "
           "minh họa, mô phỏng, tương tác, thu hút học sinh chán "
           "sách",
      words=["films, television, video games and computers",
             "engage students who find a textbook chapter boring"])
    S("de121", "largely_disagree", "body1", "b1s2",
      en="Animations, television demonstrations, educational "
         "games and computer software can make abstract material "
         "more concrete and give immediate feedback.",
      vi="Hoạt hình, chương trình truyền hình minh họa, trò "
         "chơi giáo dục và phần mềm máy tính có thể làm nội dung "
         "trừu tượng cụ thể hơn và cung cấp phản hồi ngay.",
      idea="Lý do trực tiếp: hoạt hình, truyền hình, trò chơi "
           "giáo dục và phần mềm làm nội dung cụ thể, phản hồi ngay",
      words=["television demonstrations, educational games",
             "give immediate feedback"])
    S("de121", "largely_disagree", "body2", "b2s2",
      en="Books allow learners to control pace, annotate and "
         "revisit detailed material; where students find a set "
         "text boring, a clear question, a better-chosen extract "
         "or a shorter passage can restore purpose without "
         "giving up reading altogether.",
      vi="Sách cho phép người học kiểm soát tốc độ, ghi chú và "
         "xem lại nội dung chi tiết; khi học sinh thấy văn bản "
         "được giao nhàm chán, một câu hỏi rõ ràng, đoạn trích "
         "được chọn tốt hơn hoặc đoạn ngắn hơn có thể khôi phục "
         "mục đích mà không bỏ đọc hoàn toàn.",
      idea="Lý do trực tiếp: sách cho kiểm soát nhịp và ghi chú, "
           "sách nhàm chán thì đổi câu hỏi hoặc đoạn trích",
      words=["control pace, annotate",
             "find a set text boring"])
    S("de121", "largely_disagree", "conclusion", "conclusion",
      en="I largely disagree that schools should stop teaching "
         "with books. Films, television, video games and "
         "computers can clarify processes and make practice more "
         "interactive, and boring set texts should be replaced "
         "or taught with a clearer purpose; purposeful reading "
         "still gives pupils repeated experience in locating "
         "evidence and following an argument at their own pace.",
      vi="Tôi phần lớn không đồng ý rằng trường học nên ngừng "
         "dạy bằng sách. Phim, truyền hình, trò chơi điện tử và "
         "máy tính có thể làm rõ quá trình và tăng tương tác khi "
         "luyện tập, còn văn bản được giao nhàm chán nên được "
         "thay hoặc dạy với mục đích rõ hơn; đọc có mục đích vẫn "
         "cho học sinh luyện tìm chứng cứ và theo lập luận theo "
         "nhịp riêng.",
      idea="Kết không đồng ý phần lớn: giữ sách, dùng phim, "
           "truyền hình, trò chơi và máy tính bổ trợ, thay văn "
           "bản nhàm chán",
      words=["stop teaching with books",
             "boring set texts should be replaced"])
    idea_replace("de121", "Hệ quả: Không đồng ý: câu hỏi",
                 "Hệ quả: câu hỏi")

    # ---------------------------------------------------------- de69
    # salary itself, not bonuses / total executive pay
    S("de69", "largely_agree", "intro", "intro2",
      en="Although excessive salary gaps can damage trust, I "
         "largely agree that senior managers should have much "
         "higher salaries than other workers, because their "
         "decisions carry unusually large responsibilities and "
         "suitable candidates are scarce. This is a case about "
         "salary itself, not about bonuses or total executive "
         "pay.",
      vi="Dù chênh lệch lương quá mức có thể làm giảm niềm tin, "
         "tôi phần lớn đồng ý rằng quản lý cấp cao nên có lương "
         "cao hơn nhiều so với người lao động khác, vì quyết "
         "định của họ mang trách nhiệm đặc biệt lớn và ứng viên "
         "phù hợp khan hiếm. Đây là lập luận về chính tiền "
         "lương, không phải về tiền thưởng hay tổng đãi ngộ điều "
         "hành.",
      idea="Đồng ý phần lớn: lương quản lý cấp cao cao hơn nhiều "
           "vì trách nhiệm lớn và ứng viên khan hiếm, không phải "
           "thưởng hay tổng đãi ngộ",
      words=["much higher salaries than other workers",
             "salary itself, not about bonuses"])
    S("de69", "largely_agree", "conclusion", "conclusion",
      en="I largely agree that senior managers should have much "
         "higher salaries than other workers when the scale of "
         "their responsibilities and the scarcity of suitable "
         "candidates are clear. Bonuses and other executive "
         "rewards are separate questions and do not by themselves "
         "justify the salary gap.",
      vi="Tôi phần lớn đồng ý rằng quản lý cấp cao nên có lương "
         "cao hơn nhiều so với người lao động khác khi quy mô "
         "trách nhiệm và sự khan hiếm ứng viên phù hợp rõ ràng. "
         "Tiền thưởng và các khoản đãi ngộ điều hành khác là vấn "
         "đề riêng và tự chúng không biện minh cho chênh lệch "
         "lương.",
      idea="Kết đồng ý phần lớn: lương cao hơn nhiều vì trách "
           "nhiệm và khan hiếm, thưởng là vấn đề riêng",
      words=["much higher salaries than other workers",
             "Bonuses and other executive rewards are separate"])
    S("de69", "largely_disagree", "intro", "intro2",
      en="Although a higher salary for senior managers can "
         "reflect greater responsibility, I largely disagree that "
         "a very large salary gap is generally desirable, because "
         "it can weaken staff cooperation and pay for rank rather "
         "than for the responsibility actually carried. Bonuses "
         "and total executive pay are separate questions from "
         "the salary gap itself.",
      vi="Dù lương cao hơn cho quản lý cấp cao có thể phản ánh "
         "trách nhiệm lớn hơn, tôi phần lớn không đồng ý rằng "
         "chênh lệch lương rất lớn nhìn chung là điều tốt, vì nó "
         "có thể làm giảm sự hợp tác của nhân viên và trả cho cấp "
         "bậc thay vì trách nhiệm thực tế đảm nhận. Tiền thưởng "
         "và tổng đãi ngộ điều hành là vấn đề riêng với chính "
         "chênh lệch lương.",
      idea="Không đồng ý phần lớn: chênh lệch lương rất lớn trả "
           "cho cấp bậc, thưởng và tổng đãi ngộ là vấn đề riêng",
      words=["very large salary gap",
             "pay for rank rather than for the responsibility "
             "actually carried"])
    S("de69", "largely_disagree", "conclusion", "conclusion",
      en="I largely disagree that a very large salary gap is "
         "generally desirable. A higher salary can help recruit "
         "people for demanding roles, but a gap of that size "
         "weakens other workers' confidence that pay reflects "
         "responsibility rather than rank; bonuses and total "
         "executive pay do not settle the salary question either "
         "way.",
      vi="Tôi phần lớn không đồng ý rằng chênh lệch lương rất "
         "lớn nhìn chung là điều tốt. Lương cao hơn có thể giúp "
         "tuyển người cho vai trò khó, nhưng khoảng cách lớn như "
         "vậy làm giảm niềm tin của người lao động khác rằng "
         "lương phản ánh trách nhiệm thay vì cấp bậc; tiền "
         "thưởng và tổng đãi ngộ điều hành không quyết định vấn "
         "đề lương theo hướng nào.",
      idea="Kết không đồng ý phần lớn: chênh lệch lương rất lớn "
           "phản ánh cấp bậc hơn trách nhiệm, thưởng không quyết "
           "định vấn đề lương",
      words=["very large salary gap",
             "pay reflects responsibility rather than rank"])
    for st, sec in (("largely_agree", "body1"),
                    ("largely_disagree", "body2")):
        S("de69", st, sec, "b1s1" if sec == "body1" else "b2s1",
          en="Admittedly, very large salary gaps can be harmful "
             "when a senior manager's salary bears little relation "
             "to the responsibility carried or when ordinary "
             "workers share in productivity gains only minimally."
             if st == "largely_agree" else
             "Very large salary gaps can be harmful when a senior "
             "manager's salary bears little relation to the "
             "responsibility carried or when ordinary workers "
             "share in productivity gains only minimally.",
          vi=("Phải thừa nhận rằng chênh lệch lương rất lớn có "
              "thể gây hại khi lương của quản lý cấp cao ít liên "
              "quan đến trách nhiệm đảm nhận hoặc khi người lao "
              "động thường chỉ chia sẻ tối thiểu thành quả năng "
              "suất." if st == "largely_agree" else
              "Chênh lệch lương rất lớn có thể gây hại khi lương "
              "của quản lý cấp cao ít liên quan đến trách nhiệm "
              "đảm nhận hoặc khi người lao động thường chỉ chia "
              "sẻ tối thiểu thành quả năng suất."),
          idea="Chênh lệch lương rất lớn gây hại khi lương ít "
               "liên quan trách nhiệm, người lao động ít chia sẻ "
               "thành quả",
          words=["very large salary gaps",
                 "bears little relation to the responsibility"])
        S("de69", st, sec, "b1s2" if sec == "body1" else "b2s2",
          en="A large salary gap can weaken morale, and paying a "
             "much higher fixed salary regardless of results can "
             "reward failure rather than decisions that protect "
             "the business over time.",
          vi="Chênh lệch lương lớn có thể làm giảm tinh thần làm "
             "việc, và trả lương cố định cao hơn nhiều bất kể kết "
             "quả có thể thưởng cho thất bại thay vì những quyết "
             "định bảo vệ doanh nghiệp về lâu dài.",
          idea="Lý do trực tiếp: chênh lệch lương lớn giảm tinh "
               "thần, lương cố định cao bất kể kết quả thưởng cho "
               "thất bại",
          words=["large salary gap can weaken morale",
                 "much higher fixed salary regardless of results"])
        pfx = "b1" if sec == "body1" else "b2"
        S("de69", st, sec, f"{pfx}_six_p_branch",
          en="Staff may be asked to improve output by taking on "
             "extra work while the resulting gains go mainly into "
             "senior managers' salaries.",
          vi="Nhân viên có thể được yêu cầu tăng sản lượng bằng "
             "cách làm thêm việc trong khi thành quả chủ yếu đi "
             "vào lương của quản lý cấp cao.",
          idea="Minh họa: nhân viên làm thêm, thành quả chủ yếu "
               "vào lương quản lý cấp cao",
          words=["taking on extra work",
                 "gains go mainly into senior managers' salaries"],
          routes=["primary"])
        S("de69", st, sec, f"{pfx}_six_p_result",
          en="Management can then lose the cooperation it needs "
             "to sustain the very improvements used to justify "
             "higher salaries at the top.",
          vi="Ban quản lý khi đó có thể mất sự hợp tác cần thiết "
             "để duy trì chính những cải thiện được dùng để biện "
             "minh cho lương cao ở cấp trên.",
          idea="Hệ quả: mất hợp tác cần để duy trì cải thiện biện "
               "minh lương cao cấp trên",
          words=["lose the cooperation it needs",
                 "justify higher salaries at the top"],
          routes=["primary"])
        S("de69", st, sec, f"{pfx}_six_a_branch",
          en="Paying managers a much higher salary can be "
             "especially difficult to justify when it is "
             "guaranteed in advance and does not depend on the "
             "responsibilities actually carried.",
          vi="Trả cho quản lý lương cao hơn nhiều đặc biệt khó "
             "thuyết phục khi khoản lương đó được bảo đảm trước "
             "và không phụ thuộc vào trách nhiệm thực tế đảm "
             "nhận.",
          idea="Cơ chế: lương cao hơn nhiều được bảo đảm trước, "
               "không phụ thuộc trách nhiệm thực tế",
          words=["much higher salary",
                 "guaranteed in advance"],
          routes=["editorial_2026_alternative"])
        S("de69", st, sec, f"{pfx}_six_a_detail",
          en="A manager could receive the same high salary in a "
             "year when poor decisions damage the company, while "
             "other workers face a pay freeze.",
          vi="Một quản lý có thể nhận cùng mức lương cao trong "
             "năm mà các quyết định kém gây hại cho công ty, trong "
             "khi người lao động khác bị đóng băng lương.",
          idea="Cụ thể hóa: quản lý vẫn lương cao khi quyết định "
               "kém gây hại, người khác bị đóng băng lương",
          words=["same high salary", "other workers face a pay "
                 "freeze"],
          routes=["editorial_2026_alternative"])
        S("de69", st, sec, f"{pfx}_six_a_result",
          en="Workers may then see the salary gap as a privilege "
             "of rank rather than payment for greater "
             "responsibility.",
          vi="Người lao động khi đó có thể coi chênh lệch lương "
             "là đặc quyền của cấp bậc thay vì khoản trả cho trách "
             "nhiệm lớn hơn.",
          idea="Hệ quả: chênh lệch lương bị coi là đặc quyền cấp "
               "bậc, không phải trả cho trách nhiệm",
          words=["salary gap as a privilege of rank",
                 "payment for greater responsibility"],
          routes=["editorial_2026_alternative"])
        label("de69", st, sec, "primary",
              "Chính — nhân viên làm thêm việc trong khi thành "
              "quả chủ yếu đi vào lương quản lý cấp cao")
        label("de69", st, sec, "editorial_2026_alternative",
              "Thay thế — lương cao hơn nhiều được bảo đảm trước, "
              "không phụ thuộc trách nhiệm thực tế")
    for st, sec, slot in (("largely_agree", "body2", "b2s2"),
                          ("largely_disagree", "body1", "b1s2")):
        S("de69", st, sec, slot,
          en="A substantially higher salary can attract candidates "
             "with scarce leadership experience and compensate for "
             "high responsibility and career risk.",
          vi="Lương cao hơn đáng kể có thể thu hút ứng viên có "
             "kinh nghiệm lãnh đạo khan hiếm và bù đắp cho trách "
             "nhiệm cao cùng rủi ro nghề nghiệp.",
          idea="Lý do trực tiếp: lương cao hơn đáng kể thu hút "
               "kinh nghiệm lãnh đạo khan hiếm",
          words=["substantially higher salary can attract",
                 "scarce leadership experience"])

    # ---------------------------------------------------------- de7
    crit = "what people buy, how often they shop and where they shop"
    crit_vi = "họ mua gì, mua sắm thường xuyên đến đâu và mua ở đâu"
    S("de7", "largely_disagree", "intro", "intro2",
      en=f"Although age group can strongly influence shopping "
         f"habits, I largely disagree because, on the same "
         f"measures of {crit}, income and household circumstances "
         f"usually predict recurring habits more reliably than "
         f"age group.",
      vi=f"Dù nhóm tuổi có thể ảnh hưởng mạnh đến thói quen mua "
         f"sắm, tôi phần lớn không đồng ý vì, trên cùng các thước "
         f"đo {crit_vi}, thu nhập và hoàn cảnh hộ gia đình thường "
         f"dự đoán thói quen lặp lại đáng tin cậy hơn nhóm tuổi.",
      idea="Không đồng ý phần lớn: trên cùng thước đo mua gì, tần "
           "suất và nơi mua, thu nhập và hoàn cảnh dự đoán tốt "
           "hơn nhóm tuổi",
      words=["on the same measures of what people buy",
             "predict recurring habits more reliably"])
    S("de7", "largely_disagree", "body2", "b2s1",
      en=f"On the same measures of {crit}, income and household "
         f"circumstances usually predict recurring habits more "
         f"reliably than age group.",
      vi=f"Trên cùng các thước đo {crit_vi}, thu nhập và hoàn "
         f"cảnh hộ gia đình thường dự đoán thói quen lặp lại đáng "
         f"tin cậy hơn nhóm tuổi.",
      idea="Thân chính: trên cùng thước đo mua gì, tần suất và "
           "nơi mua, thu nhập và hoàn cảnh dự đoán tốt hơn nhóm "
           "tuổi",
      words=["on the same measures of what people buy",
             "more reliably than age group"])
    S("de7", "largely_disagree", "conclusion", "conclusion",
      en=f"I largely disagree that age group is the strongest "
         f"influence on shopping habits. Judged by {crit}, "
         f"household obligations and purchasing power predict "
         f"recurring habits more reliably than age group does.",
      vi=f"Tôi phần lớn không đồng ý rằng nhóm tuổi là yếu tố "
         f"ảnh hưởng mạnh nhất đến thói quen mua sắm. Xét theo "
         f"{crit_vi}, nghĩa vụ hộ gia đình và sức mua dự đoán "
         f"thói quen lặp lại đáng tin cậy hơn nhóm tuổi.",
      idea="Kết không đồng ý phần lớn: xét mua gì, tần suất và "
           "nơi mua, nghĩa vụ hộ và sức mua dự đoán tốt hơn nhóm "
           "tuổi",
      words=["strongest influence on shopping habits",
             "predict recurring habits more reliably"])
    S("de7", "largely_agree", "intro", "intro2",
      en=f"Although income limits what people can afford, I "
         f"largely agree that age group is often the strongest "
         f"influence on shopping habits because, judged by "
         f"{crit}, life stages shape recurring needs, priorities "
         f"and preferred shopping channels together.",
      vi=f"Dù thu nhập giới hạn khả năng chi trả, tôi phần lớn "
         f"đồng ý rằng nhóm tuổi thường là yếu tố ảnh hưởng mạnh "
         f"nhất đến thói quen mua sắm vì, xét theo {crit_vi}, các "
         f"giai đoạn cuộc đời cùng định hình nhu cầu lặp lại, ưu "
         f"tiên và kênh mua sắm ưa thích.",
      idea="Đồng ý phần lớn: xét mua gì, tần suất và nơi mua, "
           "nhóm tuổi là yếu tố mạnh nhất",
      words=["strongest influence on shopping habits",
             "judged by what people buy"])
    S("de7", "largely_agree", "body2", "b2s1",
      en=f"On the same measures of {crit}, age group usually "
         f"predicts recurring habits more reliably than income "
         f"alone, because life stages set needs, routines and "
         f"preferred channels together.",
      vi=f"Trên cùng các thước đo {crit_vi}, nhóm tuổi thường dự "
         f"đoán thói quen lặp lại đáng tin cậy hơn thu nhập đơn "
         f"thuần, vì các giai đoạn cuộc đời cùng đặt ra nhu cầu, "
         f"nếp sinh hoạt và kênh ưa thích.",
      idea="Thân chính: trên cùng thước đo mua gì, tần suất và "
           "nơi mua, nhóm tuổi dự đoán tốt hơn thu nhập đơn thuần",
      words=["on the same measures of what people buy",
             "more reliably than income alone"])
    S("de7", "largely_agree", "conclusion", "conclusion",
      en=f"Age group is not the only influence, but I largely "
         f"agree that it is often the strongest influence on "
         f"shopping habits: judged by {crit}, it predicts "
         f"recurring habits more reliably than income alone "
         f"because it shapes needs and preferred channels across "
         f"life stages.",
      vi=f"Nhóm tuổi không phải yếu tố duy nhất, nhưng tôi phần "
         f"lớn đồng ý rằng nó thường là yếu tố ảnh hưởng mạnh "
         f"nhất đến thói quen mua sắm: xét theo {crit_vi}, nó dự "
         f"đoán thói quen lặp lại đáng tin cậy hơn thu nhập đơn "
         f"thuần vì nó định hình nhu cầu và kênh ưa thích qua các "
         f"giai đoạn cuộc đời.",
      idea="Kết đồng ý phần lớn: xét mua gì, tần suất và nơi "
           "mua, nhóm tuổi mạnh nhất và dự đoán tốt hơn thu nhập",
      words=["strongest influence on shopping habits",
             "predicts recurring habits more reliably"])
    idea_replace("de7", "Nhượng bộ: nhóm tuổi ảnh hưởng qua vòng đời",
                 "Nhượng bộ: nhóm tuổi ảnh hưởng mạnh vì nhu cầu "
                 "và lối sống thay đổi qua vòng đời")
    idea_replace("de7", "Đề: nhóm tuổi ảnh hưởng mạnh nhất",
                 "Đề: nhóm tuổi ảnh hưởng đến thói quen mua sắm "
                 "mạnh hơn bất kỳ yếu tố nào khác")

    # ------------------------------------------------ titles / idea
    # de129 general branch specifies the concentrated
    # disadvantage (integrator-resolved to Cụ thể hóa, matching
    # round26_overlay; not an example, not a mechanism)
    S("de129", "advantages_outweigh", "body2", "b2_six_p_branch",
      title="Cụ thể hóa",
      idea="Cụ thể hóa: bất lợi tập trung vào cửa hàng độc lập, "
           "nhà sản xuất địa phương và nét riêng của thị trấn",
      routes=["primary"])
    primary_branches_to_co_che("de30")   # general mechanism branches
    primary_branches_to_co_che("de134")  # hypothetical branches
    # de94 primary branches are examples, not mechanisms
    for path, st, sec, rt, slot, r in list(records("de94")):
        if rt == "primary" and "branch" in slot:
            _set(path, r, "title", "Minh họa")
            if r["idea"].startswith("Ví dụ "):
                _set(path, r, "idea", "Minh họa: " + r["idea"][6:])
    # de29 primary branches are not results: transmitting is a
    # mechanism, listening-vs-transmitted is a comparison
    # (integrator-resolved per sentence from Đối chiếu, matching
    # round26_overlay, so a source rerun is a no-op)
    for path, st, sec, rt, slot, r in list(records("de29")):
        if rt == "primary" and "branch" in slot:
            title = "Cơ chế" if r["en"].startswith(
                "Actually transmitting") else "So sánh"
            _set(path, r, "title", title)
            for old_prefix in ("Hệ quả:", "Đối chiếu:"):
                if r["idea"].startswith(old_prefix):
                    _set(path, r, "idea",
                         title + ":" + r["idea"][len(old_prefix):])
    # de148 campaign branch is an example wherever it is reused
    retitle_by_en(
        "de148",
        "A campaign may show a group of admired people all "
        "wearing the same expensive trainers at a social event.",
        "Minh họa", "Lý do bổ sung:", "Minh họa:")
    # de152 alt b2s1 idea detached from its EN/VI
    S("de152", "default", "body2", "b2s1",
      idea="Nối chuẩn bị trước thả với hỗ trợ cộng đồng và đường "
           "vào việc làm hợp pháp thực tế",
      routes=["alternative"])

    # ---------------------------------------------------- alt reuse
    # de29 view_b: consultation-before-decision implied sending
    # could be legitimised, contradicting oppose-even-after-agreement
    S("de29", "view_b_stronger", "body2", "b2_six_e_result",
      en="Consultation cannot remove that exposure: even a "
         "widely agreed decision to transmit would still impose "
         "an irreversible risk on communities that cannot opt "
         "out, so deliberate messaging should not proceed.",
      vi="Tham vấn không thể loại bỏ sự phơi bày đó: ngay cả "
         "quyết định phát tín hiệu được đồng thuận rộng rãi vẫn "
         "áp đặt rủi ro không thể đảo ngược lên các cộng đồng "
         "không thể đứng ngoài, vì vậy việc gửi thông điệp có "
         "chủ đích không nên tiến hành.",
      idea="Hệ quả: tham vấn không loại bỏ rủi ro không thể đảo "
           "ngược, không nên gửi thông điệp",
      words=["Consultation cannot remove that exposure",
             "deliberate messaging should not proceed"],
      routes=["illustrate_and_evaluate"])
    # de20 both distribution and labelling developed in each route
    S("de20", "default", "body2", "b2_six_p_result",
      en="Pooling deliveries gives the retailer a more "
         "predictable supply, reduces the cost of collecting "
         "small consignments separately, and lets clear origin "
         "labels show shoppers that the pooled produce is local.",
      vi="Gom hàng giúp bên bán lẻ có nguồn cung dễ dự đoán hơn, "
         "giảm chi phí thu gom riêng từng lô nhỏ, và giúp nhãn "
         "xuất xứ rõ ràng cho người mua thấy sản phẩm gom chung "
         "là hàng địa phương.",
      idea="Hệ quả: gom phân phối giảm chi phí, nhãn xuất xứ rõ "
           "cho thấy hàng địa phương",
      words=["Pooling deliveries", "clear origin labels show"],
      routes=["primary"])
    S("de20", "default", "body2", "b2_six_a_result",
      en="A consistent label removes that extra search and "
         "allows someone who prefers local goods to act on that "
         "preference quickly, especially when better local "
         "distribution keeps those goods in stock at a "
         "competitive price.",
      vi="Nhãn thống nhất loại bớt bước tìm kiếm đó và giúp "
         "người thích hàng địa phương nhanh chóng mua theo ưu "
         "tiên của mình, nhất là khi phân phối địa phương tốt "
         "hơn giữ những hàng đó luôn có sẵn với giá cạnh tranh.",
      idea="Hệ quả: nhãn rõ giúp chọn hàng địa phương nhanh, "
           "phân phối tốt giữ hàng sẵn và giá cạnh tranh",
      words=["consistent label removes that extra search",
             "better local distribution keeps those goods"],
      routes=["editorial_2026_alternative"])
    # de76 unequal access developed in largely_disagree body2
    S("de76", "largely_disagree", "body2", "b2s1",
      en="The spread of English can disadvantage smaller "
         "languages and people with unequal access to English, "
         "because education, employment and media give English "
         "greater rewards than local languages receive.",
      vi="Sự lan rộng của tiếng Anh có thể gây bất lợi cho các "
         "ngôn ngữ ít người nói và những người có khả năng tiếp "
         "cận tiếng Anh không đồng đều, vì giáo dục, việc làm "
         "và truyền thông dành cho tiếng Anh phần thưởng lớn hơn "
         "ngôn ngữ địa phương.",
      idea="Luận điểm chính: tiếng Anh gây bất lợi cho ngôn ngữ "
           "nhỏ và người tiếp cận tiếng Anh không đồng đều",
      words=["unequal access to English",
             "greater rewards than local languages"])
    S("de76", "largely_disagree", "body2", "b2s2",
      en="Families may stop using minority languages to improve "
         "economic prospects, while children without good English "
         "teaching are locked out of opportunities that fluent "
         "speakers can take, so cultural expression weakens and "
         "existing advantages are reinforced.",
      vi="Gia đình có thể ngừng dùng ngôn ngữ thiểu số để cải "
         "thiện triển vọng kinh tế, trong khi trẻ không được học "
         "tiếng Anh tốt bị khóa ngoài những cơ hội mà người nói "
         "thành thạo có thể nắm lấy, nên biểu đạt văn hóa yếu đi "
         "và lợi thế sẵn có được củng cố.",
      idea="Lý do trực tiếp: bỏ ngôn ngữ thiểu số, trẻ thiếu "
           "dạy tiếng Anh tốt bị khóa ngoài cơ hội",
      words=["stop using minority languages",
             "without good English teaching are locked out"])
    S("de76", "largely_disagree", "body2", "b2_six_p_result",
      en="When those children become parents, they may lack the "
         "confidence to pass the language on to another "
         "generation, while families that could afford strong "
         "English teaching keep passing its advantages to their "
         "children.",
      vi="Khi những đứa trẻ đó làm cha mẹ, các em có thể thiếu "
         "tự tin để truyền ngôn ngữ ấy cho thế hệ tiếp theo, "
         "trong khi các gia đình có khả năng chi trả cho việc "
         "dạy tiếng Anh tốt vẫn tiếp tục truyền lợi thế của nó "
         "cho con cái.",
      idea="Hệ quả: ngôn ngữ thiểu số khó truyền lại, gia đình "
           "có điều kiện học tiếng Anh tốt giữ lợi thế",
      words=["pass the language on to another generation",
             "afford strong English teaching"],
      routes=["primary"])
    S("de76", "largely_disagree", "body2", "b2_six_a_result",
      en="That imbalance can weaken cultural expression and "
         "favour pupils whose families or schools already give "
         "them strong English, leaving others to compete for "
         "English-only opportunities from behind.",
      vi="Sự mất cân bằng đó có thể làm yếu biểu đạt văn hóa và "
         "ưu ái học sinh mà gia đình hoặc trường học đã cho các "
         "em nền tiếng Anh tốt, để những em khác phải cạnh tranh "
         "từ phía sau cho các cơ hội chỉ dùng tiếng Anh.",
      idea="Hệ quả: mất cân bằng yếu biểu đạt văn hóa, ưu ái "
           "học sinh đã có tiếng Anh tốt",
      words=["weaken cultural expression",
             "already give them strong English"],
      routes=["editorial_2026_alternative"])
    # de134 comparison developed in the primary route
    S("de134", "default", "body1", "b1_six_p_detail",
      en="After repeated exposure, they may learn where such "
         "messages usually appear and move past them without "
         "reading the claim, checking prices, reviews and product "
         "details independently instead.",
      vi="Sau khi thấy nhiều lần, họ có thể nhận ra quảng cáo "
         "thường ở đâu và lướt qua mà không đọc thông điệp, thay "
         "vào đó tự kiểm tra giá, nhận xét và chi tiết sản phẩm.",
      idea="Cụ thể hóa: lướt qua quảng cáo lặp lại, tự kiểm tra "
           "giá, nhận xét và chi tiết sản phẩm",
      words=["After repeated exposure",
             "checking prices, reviews and product details"],
      routes=["primary"])
    S("de134", "default", "body1", "b1_six_p_result",
      en="Further impressions can then add little attention, and "
         "independent comparison gives the reader another basis "
         "for deciding even if the advertiser reaches them more "
         "often.",
      vi="Các lượt hiển thị thêm khi đó có thể thu được ít chú "
         "ý, và việc so sánh độc lập cho người đọc một cơ sở "
         "khác để quyết định dù nhà quảng cáo tiếp cận họ thường "
         "xuyên hơn.",
      idea="Hệ quả: hiển thị thêm ít chú ý, so sánh độc lập cho "
           "cơ sở quyết định khác",
      words=["add little attention",
             "independent comparison gives the reader"],
      routes=["primary"])
    S("de134", "default", "body1", "b1_six_a_detail",
      en="Those sources may reveal a recurring fault or a higher "
         "total cost that the advertisement did not mention, "
         "among the many competing messages the customer has "
         "learned to tune out.",
      vi="Nguồn đó có thể làm lộ lỗi lặp lại hoặc tổng chi phí "
         "cao hơn mà quảng cáo không nêu, giữa nhiều thông điệp "
         "cạnh tranh mà khách hàng đã học cách bỏ qua.",
      idea="Cụ thể hóa: nguồn so sánh lộ lỗi và tổng chi phí, "
           "giữa nhiều thông điệp cạnh tranh bị bỏ qua",
      words=["reveal a recurring fault",
             "many competing messages"],
      routes=["editorial_2026_alternative"])

    # ------------------------------------------------------ minors
    S("de135", "positive", "conclusion", "conclusion",
      vi="Tôi coi chuyển dịch này chủ yếu tích cực vì học trực "
         "tuyến giúp người ta nhập học hay học theo nhịp vừa "
         "sức, dù khóa học trực tuyến vẫn cần gồm thảo luận, "
         "phản hồi và thực hành có giám sát mà từng khóa đòi hỏi.",
      idea="Kết chủ yếu tích cực: mở rộng nhập học và nhịp học "
           "vừa sức, dù vẫn cần thảo luận và thực hành giám sát")
    S("de135", "negative", "intro", "intro2",
      vi="Dù khóa học trực tuyến linh hoạt, tôi xem sự chuyển "
         "dịch này là chủ yếu tiêu cực vì việc thay thế giảng "
         "dạy trực tiếp loại bỏ các cơ hội thảo luận và thực "
         "hành mà sinh viên cần để trình bày cách lập luận hoặc "
         "thể hiện năng lực.",
      idea="Lập trường của bài: chủ yếu tiêu cực vì thay giảng "
           "dạy trực tiếp loại bỏ thảo luận và thực hành cần thiết")
    for path, st, sec, rt, slot, r in list(records("de155")):
        if "được chọn kỹ" in r["vi"]:
            _set(path, r, "vi",
                 r["vi"].replace("Một tác phẩm được chọn kỹ",
                                 "Một tác phẩm lớn"))
            _set(path, r, "idea",
                 r["idea"].replace("Tác phẩm tốt:",
                                   "Tác phẩm lớn:"))
    for path, st, sec, rt, slot, r in list(records("de88")):
        if "tiêu thụ tin tức" in r["vi"]:
            _set(path, r, "vi",
                 r["vi"].replace("một phần việc tiêu thụ tin tức",
                                 "một phần việc đọc và xem tin tức"))

    # ---------------------------------------------- idea truncations
    idea_replace("de69", "thay; vì", "thay vì")
    idea_replace("de11", "thay; vì", "thay vì")
    S("de136", "default", "intro", "intro2",
      idea="Lập trường của bài: cập nhật số liên tục khiến tin "
           "tức có ảnh hưởng hơn, nhưng thay đổi chủ yếu tiêu "
           "cực vì lựa chọn bằng thuật toán và tiếp xúc không "
           "ngừng khiến thông tin sai cùng lo âu lan nhanh hơn "
           "hiểu biết đáng tin cậy")
    idea_replace("de136",
                 "khiến tin ảnh hưởng hơn; ảnh hưởng đó",
                 "khiến tin ảnh hưởng hơn và ảnh hưởng đó")
    idea_replace("de4",
                 "chứng chỉ chứng nhận kiến thức + điều kiện "
                 "hành nghề",
                 "chứng chỉ chứng nhận kiến thức thiết yếu và đủ "
                 "điều kiện pháp lý để hành nghề")
    idea_replace("de4",
                 "Ví dụ bàn giao ca: máy đã chạy lại, còn kiểm "
                 "tra an toàn",
                 "Ví dụ bàn giao ca: máy đã khởi động lại nhưng "
                 "còn một bước kiểm tra an toàn chưa hoàn tất")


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
    by_field = collections.Counter(f for _, f in changes)
    print(f"slots changed: {len(changes)} {dict(by_field)}")
    print("handwriting.json changes: 0 (no listed exacts there)")
    for path, field in changes:
        print(f"  {field}: {path}")
    for w in warnings:
        print("WARNING:", w)


if __name__ == "__main__":
    main()
