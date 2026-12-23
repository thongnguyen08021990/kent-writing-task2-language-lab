#!/usr/bin/env python3
"""Round-28 SOURCE-2026 fixes.

Owns ONLY 2026.json + handwriting.json (+ this script).  No overlay
(academic-v2.json), JS, check.js, docs, commit/push/merge/deploy:
the integrator syncs overlay slots from the EN/VI/idea/title/label/
words/structure/order paths printed here.  IDs/slot names preserved.

Fixes: de144 integrated body2 alternative (view-B head) rewritten
from anti-cap progressive-tax argument to a pro-cap view-B argument
whose cap covers total remuneration (salary scope: salary + bonuses
+ shares, not stated salary alone), incl. route label + illustration;
de118 integrated idea truncated intro2/conclusion (+splice) rewritten
complete, corpus idea scan: spurious mid-phrase ';' splices removed
(joined text verbatim in VI) and truncated/gapped ideas completed
(de21, de72, de84, de130); de120 alternative detail/result restate
full repayment (not mere contribution); de69 position heads restate
much higher SALARIES (not generic/substantially higher pay); de93
route labels + conditional position aligned in intro/conclusion
(advantages outweigh only with authorised access to accurate,
current records; disadvantages outweigh under large-scale retention
with copied records / unchallengeable decisions); corpus: alt S1
title qualifier dropped restored where alt EN is the same sentence
as primary (111 routes; audit sample named 21); corpus: extra
'Minh hoa' illustration after 'He qua' moved before the result
(52 routes; audit sample named 10); prompt titles de52 (drop
'first child'), de84 (screen time -> TV time), de133 (include TV);
handwriting negative intro2 idea synced with round-27 VI fix.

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


# ---------------------------------------------------------------- guards
def _qualifier_dropped():
    n = 0
    for dv in D.values():
        for sv in dv["stances"].values():
            for sec in ("body1", "body2"):
                routes = sv.get(sec, {})
                s1 = "b1s1" if sec == "body1" else "b2s1"
                prim = routes.get("primary", {}).get(s1)
                if not prim or "(" not in prim["title"]:
                    continue
                for rt, slots in routes.items():
                    if rt == "primary" or s1 not in slots:
                        continue
                    r = slots[s1]
                    if r["en"] == prim["en"] and "(" not in r["title"]:
                        n += 1
    return n


def _ill_after_result():
    n = 0
    for dv in D.values():
        for sv in dv["stances"].values():
            for sec in ("body1", "body2"):
                for slots in sv.get(sec, {}).values():
                    keys = list(slots)
                    for i, k in enumerate(keys):
                        if (slots[k].get("title") == "Minh họa"
                                and i > 0 and slots[keys[i - 1]].get(
                                    "title") == "Hệ quả"):
                            n += 1
    return n


def _spurious_splice():
    n = 0
    for _, _, _, _, _, r in records():
        if "; " not in r["idea"]:
            continue
        body = r["idea"].replace("; ", " ")
        body = body.split(": ", 1)[1] if ": " in body else body
        body = body.replace(" (ý chính)", "").strip().rstrip(".")
        if body and body in r["vi"].rstrip("."):
            n += 1
    return n


def guards():
    g = {
        "alt_s1_qualifier_dropped": _qualifier_dropped(),
        "minh_hoa_after_he_qua": _ill_after_result(),
        "idea_spurious_splice": _spurious_splice(),
    }
    pats = [
        ("de144_alt_anti_cap", "de144", "integrated",
         r"progressive tax, rather than a rigid cap|"
         r"higher rate of tax on the top part"),
        ("de118_idea_truncated", "de118", "integrated",
         r"không cần di$|dịch vụ địa$"),
        ("de120_alt_contribution_only", "de120", None,
         r"A contribution that begins|can then contribute sooner"),
        ("de69_generic_pay_head", "de69", None,
         r"Substantially higher pay for senior managers|"
         r"Admittedly, higher pay for senior managers"),
        ("de93_unconditional_advantages", "de93",
         "advantages_outweigh",
         r"the advantages outweigh the disadvantages because "
         r"digital storage makes services faster"),
        ("idea_truncated_named", None, None,
         r"thị trường địa phương mà người ta$|"
         r"độc lập với quyết định nơi$|"
         r"nghệ thuật vẫn quan trọng; giá trị"),
    ]
    for name, de, st, pat in pats:
        n = 0
        for _, s, _, _, _, r in records(de):
            if st and s != st:
                continue
            if re.search(pat, " ".join([r["en"], r["vi"], r["idea"]])):
                n += 1
        g[name] = n
    g["titles_named"] = sum(
        D[de]["title"] == old for de, old in (
            ("de52", "Choosing to Have First Child Later in Life"),
            ("de84", "Children's Behaviour: TV Content or "
                     "Screen Time?"),
            ("de133", "Foreign Films versus Locally Produced Films")))
    return g


def exacts():
    # --------------------------------------------------------- de144
    # integrated body2 alternative: view-B head, so branch/detail/
    # result/illustration must argue FOR the cap (not progressive
    # tax instead of a cap); cap scope = total remuneration.
    alt = ["editorial_2026_alternative"]
    S("de144", "integrated", "body2", "b2_six_a_branch",
      en="A cap can cover total remuneration, including salary, "
         "bonuses and shares, so that the limit applies to the "
         "whole reward rather than to the stated salary alone.",
      vi="Mức trần có thể bao gồm tổng thù lao, gồm lương, thưởng "
         "và cổ phần, để giới hạn áp dụng cho toàn bộ khoản đãi "
         "ngộ thay vì chỉ lương công bố.",
      idea="Cơ chế: trần bao gồm tổng thù lao gồm lương, thưởng và "
           "cổ phần, không chỉ lương công bố",
      words=["cover total remuneration",
             "rather than to the stated salary alone"], routes=alt)
    S("de144", "integrated", "body2", "b2_six_a_detail",
      en="An employer could not then evade the ceiling simply by "
         "replacing part of a salary with an equally large bonus "
         "or share award.",
      vi="Người sử dụng lao động khi đó không thể né trần chỉ bằng "
         "cách thay một phần lương bằng khoản thưởng hoặc cổ phần "
         "lớn tương đương.",
      idea="Cụ thể hóa: không thể né trần bằng cách thay lương "
           "bằng thưởng hoặc cổ phần tương đương",
      words=["evade the ceiling", "an equally large bonus"],
      routes=alt)
    S("de144", "integrated", "body2", "b2_six_a_result",
      en="The widest gaps would therefore narrow in practice, "
         "which is what supporters of a cap intend when they "
         "argue that extreme rewards damage fairness and social "
         "cohesion.",
      vi="Chênh lệch lớn nhất vì vậy sẽ thu hẹp trong thực tế, "
         "đúng điều người ủng hộ trần hướng tới khi cho rằng đãi "
         "ngộ cực cao làm hại công bằng và gắn kết xã hội.",
      idea="Hệ quả: chênh lệch lớn nhất thu hẹp trong thực tế, "
           "bảo vệ công bằng và gắn kết xã hội",
      words=["widest gaps would therefore narrow",
             "damage fairness and social cohesion"], routes=alt)
    ill = ("b2partialfix_de144_integrated_body2_"
           "editorial_2026_alternative_ill1")
    S("de144", "integrated", "body2", ill,
      en="For instance, a chief executive whose salary, annual "
         "bonus and shares together exceeded the ceiling would "
         "have the total package reduced to the limit, instead of "
         "keeping the same reward under a different label.",
      vi="Ví dụ, một giám đốc điều hành có lương, thưởng hằng năm "
         "và cổ phần cộng lại vượt trần sẽ bị giảm tổng gói đãi "
         "ngộ xuống mức giới hạn, thay vì giữ nguyên khoản đãi ngộ "
         "dưới tên gọi khác.",
      idea="Minh họa: tổng lương, thưởng và cổ phần vượt trần bị "
           "giảm xuống giới hạn, không đổi tên để giữ nguyên",
      words=["together exceeded the ceiling",
             "total package reduced to the limit"], routes=alt)
    label("de144", "integrated", "body2",
          "editorial_2026_alternative",
          "Thay thế — trần áp dụng cho tổng thù lao gồm lương, "
          "thưởng và cổ phần, không chỉ lương công bố")

    # --------------------------------------------------------- de118
    S("de118", "integrated", "intro", "intro2",
      idea="Lập trường tích hợp: mật độ cao quanh đầu mối giao "
           "thông và việc làm; khu thấp tầng và không gian mở nơi "
           "đất dồi dào và dịch vụ hiện có hỗ trợ nhà ở phân tán "
           "mà không cần di chuyển ô tô dài")
    S("de118", "integrated", "conclusion", "conclusion",
      idea="Kết tích hợp: hình thái hỗn hợp thực tế nhất — mật độ "
           "quanh giao thông và việc làm, khu thấp tầng nơi đất "
           "dồi dào và dịch vụ hiện có hỗ trợ nhà ở phân tán")

    # ------------------------------------------- idea corpus scan
    # spurious mid-phrase ';' splice: joined text verbatim in VI
    for path, st, sec, rt, slot, r in list(records()):
        if "; " not in r["idea"]:
            continue
        body = r["idea"].replace("; ", " ")
        body = body.split(": ", 1)[1] if ": " in body else body
        body = body.replace(" (ý chính)", "").strip().rstrip(".")
        if body and body in r["vi"].rstrip("."):
            _set(path, r, "idea", r["idea"].replace("; ", " "))
    # truncated / gapped ideas the splice scan exposed
    S("de21", "negative", "intro", "intro2",
      idea="Lập trường của bài: thương mại thực phẩm quốc tế mở "
           "rộng lựa chọn và giúp khi thiếu hụt, nhưng chủ yếu "
           "tiêu cực vì chuỗi cung ứng rất dài gây chi phí môi "
           "trường và cho thị trường địa phương thường bị bỏ qua")
    S("de72", "integrated", "intro", "intro2",
      idea="Lập trường tích hợp: quan hệ nơi làm việc cho tiếp xúc "
           "hằng ngày và niềm tin qua hợp tác, còn tình bạn ngoài "
           "công việc cho độc lập và gắn kết bền vững khi đổi việc; "
           "hai nguồn bổ sung nhau")
    S("de84", "integrated", "intro", "intro2",
      idea="Lập trường của bài: cả nội dung lẫn thời lượng xem "
           "đều ảnh hưởng hành vi trẻ, nhưng nội dung quan trọng "
           "hơn ở cùng thời lượng: thời lượng quyết định mức tiếp "
           "xúc và lấn át giấc ngủ hay luyện kỹ năng xã hội, còn "
           "nội dung quyết định hành vi trẻ học để bắt chước")
    S("de130", "default", "intro", "intro2",
      idea="Lập trường của bài: khoa học và công nghệ giải thích "
           "thế giới vật chất, nhưng nghệ thuật vẫn quan trọng vì "
           "truyền đạt cảm xúc, giá trị và ý nghĩa văn hóa theo "
           "những cách khác")

    # --------------------------------------------------------- de120
    # alternative detail/result: restate FULL repayment, in both
    # stances that carry this alternative route.
    for st, sec, slot in (("largely_agree", "body2",
                           "b2_six_a_detail"),
                          ("largely_disagree", "body1",
                           "b1_six_a_detail")):
        S("de120", st, sec, slot,
          en="Repayment of the full amount that begins only above "
             "a specified income gives each graduate time to "
             "establish what they can realistically afford before "
             "repaying the whole cost.",
          vi="Việc trả đủ toàn bộ số tiền chỉ bắt đầu trên mức thu "
             "nhập quy định giúp mỗi người tốt nghiệp có thời gian "
             "xác định khả năng chi trả thực tế trước khi trả toàn "
             "bộ chi phí.",
          idea="Cụ thể hóa: trả đủ toàn bộ chỉ bắt đầu trên mức "
               "thu nhập quy định, sau khi xác định khả năng chi "
               "trả thực tế",
          words=["Repayment of the full amount",
                 "repaying the whole cost"], routes=alt)
    for st, sec, slot in (("largely_agree", "body2",
                           "b2_six_a_result"),
                          ("largely_disagree", "body1",
                           "b1_six_a_result")):
        S("de120", st, sec, slot,
          en="Graduates with higher earnings can then repay the "
             "full amount sooner, while those on lower pay still "
             "repay the full amount but face less immediate "
             "pressure.",
          vi="Người tốt nghiệp có thu nhập cao hơn khi đó có thể "
             "trả đủ toàn bộ sớm hơn, còn người lương thấp vẫn trả "
             "đủ toàn bộ nhưng ít chịu áp lực trước mắt hơn.",
          idea="Hệ quả: thu nhập cao trả đủ toàn bộ sớm hơn; lương "
               "thấp vẫn trả đủ toàn bộ, ít áp lực trước mắt",
          words=["repay the full amount sooner",
                 "still repay the full amount"], routes=alt)

    # ---------------------------------------------------------- de69
    # position heads: much higher SALARIES, not generic pay.
    S("de69", "largely_agree", "body2", "b2s1",
      en="Much higher salaries for senior managers than for other "
         "workers can be justified because their decisions may "
         "affect large budgets, many employees and the survival "
         "of an organisation.",
      vi="Lương của quản lý cấp cao cao hơn nhiều so với người lao "
         "động khác có thể chính đáng vì quyết định của họ ảnh "
         "hưởng ngân sách lớn, nhiều nhân viên và sự tồn tại của "
         "tổ chức.",
      idea="Luận điểm chính: lương quản lý cấp cao cao hơn nhiều "
           "có thể chính đáng vì quyết định ảnh hưởng ngân sách "
           "lớn, nhiều nhân viên và sự tồn tại của tổ chức",
      words=["Much higher salaries for senior managers",
             "affect large budgets"])
    S("de69", "largely_disagree", "body1", "b1s1",
      en="Admittedly, much higher salaries for senior managers "
         "than for other workers can be justified because their "
         "decisions may affect large budgets, many employees and "
         "the survival of an organisation.",
      vi="Phải thừa nhận rằng lương của quản lý cấp cao cao hơn "
         "nhiều so với người lao động khác có thể được biện minh "
         "vì quyết định của họ có thể ảnh hưởng ngân sách lớn, "
         "nhiều nhân viên và sự tồn tại của tổ chức.",
      idea="Luận điểm chính (nhượng bộ): lương quản lý cấp cao cao "
           "hơn nhiều có thể chính đáng vì quyết định ảnh hưởng "
           "ngân sách lớn, nhiều nhân viên và sự tồn tại của tổ "
           "chức",
      words=["much higher salaries for senior managers",
             "affect large budgets"])

    # ---------------------------------------------------------- de93
    # conditional position aligned intro/conclusion + labels that
    # state the condition/mechanism, not a neutral act.
    S("de93", "advantages_outweigh", "intro", "intro2",
      en="It is true that large databases create privacy, "
         "surveillance and security risks that individuals cannot "
         "easily control. However, I believe the advantages "
         "outweigh the disadvantages when access is restricted to "
         "authorised staff and records are kept accurate and "
         "current, because digital storage then makes services "
         "faster, easier to verify and better able to correct "
         "errors.",
      vi="Đúng là cơ sở dữ liệu lớn tạo rủi ro về quyền riêng tư, "
         "giám sát và an ninh mà cá nhân khó kiểm soát. Tuy nhiên, "
         "tôi cho rằng lợi ích lớn hơn bất lợi khi quyền truy cập "
         "chỉ dành cho nhân viên được cấp quyền và hồ sơ được giữ "
         "chính xác, cập nhật, vì lưu trữ số khi đó giúp dịch vụ "
         "nhanh hơn, dễ xác minh hơn và sửa sai tốt hơn.",
      idea="Lợi ích lớn hơn có điều kiện: chỉ nhân viên cấp quyền "
           "truy cập, hồ sơ chính xác và cập nhật thì dịch vụ "
           "nhanh, dễ xác minh, sửa sai tốt hơn",
      # Integrator round 28: cues run through the condition clause,
      # not severed at "when" (truncated-cue detector).
      words=["advantages outweigh the disadvantages when access is "
             "restricted to authorised staff",
             "records are kept accurate and current"])
    S("de93", "advantages_outweigh", "conclusion", "conclusion",
      en="On balance, the advantages are greater under those "
         "conditions. Continuity and a shared record for "
         "correcting errors outweigh the remaining privacy and "
         "security risks of holding personal information on "
         "computers, provided access stays authorised and the "
         "record stays accurate and current.",
      vi="Xét tổng thể, lợi ích lớn hơn trong những điều kiện đó. "
         "Dịch vụ liền mạch và hồ sơ chung để sửa sai lớn hơn phần "
         "rủi ro còn lại về quyền riêng tư và bảo mật khi giữ "
         "thông tin cá nhân trên máy tính, với điều kiện quyền "
         "truy cập vẫn chỉ dành cho người được cấp quyền và hồ sơ "
         "vẫn chính xác, cập nhật.",
      idea="Kết lợi ích lớn hơn có điều kiện: liền mạch và hồ sơ "
           "chung sửa sai vượt rủi ro còn lại khi truy cập được "
           "cấp quyền, hồ sơ chính xác và cập nhật",
      words=["advantages are greater under those conditions",
             "provided access stays authorised"])
    S("de93", "disadvantages_outweigh", "intro", "intro2",
      en="Keeping personal information digitally can improve "
         "continuity and help resolve errors, but I believe the "
         "disadvantages outweigh those gains when information is "
         "retained on a large scale, because copied records and "
         "decisions a person cannot challenge create lasting "
         "privacy and security risks that individuals cannot "
         "control.",
      vi="Lưu thông tin cá nhân dưới dạng số có thể giúp dịch vụ "
         "liền mạch và xử lý sai sót, nhưng tôi cho rằng bất lợi "
         "lớn hơn những lợi ích đó khi thông tin được lưu giữ trên "
         "quy mô lớn, vì hồ sơ bị chép và quyết định cá nhân "
         "không phản biện được tạo rủi ro lâu dài về quyền riêng "
         "tư và bảo mật mà cá nhân không thể kiểm soát.",
      idea="Bất lợi lớn hơn có điều kiện: lưu giữ quy mô lớn tạo "
           "hồ sơ bị chép, quyết định không phản biện được, rủi ro "
           "lâu dài không kiểm soát được",
      words=["disadvantages outweigh those gains when information "
             "is retained on a large scale",
             "decisions a person cannot challenge"])
    S("de93", "disadvantages_outweigh", "conclusion", "conclusion",
      en="On balance, I consider the disadvantages greater under "
         "large-scale retention. The convenience of continuity "
         "does not compensate for the lasting effects of a copied "
         "record or a decision a person cannot challenge, and "
         "those risks arise from holding large amounts of "
         "personal information on computers in the first place.",
      vi="Xét chung, tôi coi bất lợi lớn hơn khi lưu giữ trên quy "
         "mô lớn. Tiện lợi của việc nối tiếp dịch vụ không bù hậu "
         "quả lâu dài của hồ sơ bị chép hay quyết định cá nhân "
         "không phản biện được, và những rủi ro đó bắt nguồn ngay "
         "từ việc giữ lượng lớn thông tin cá nhân trên máy tính.",
      idea="Kết bất lợi lớn hơn có điều kiện: lưu giữ quy mô lớn, "
           "tiện lợi không bù hậu quả hồ sơ bị chép, quyết định "
           "không phản biện được",
      words=["disadvantages greater under large-scale retention",
             "does not compensate for the lasting effects"])
    for st, sec in (("disadvantages_outweigh", "body2"),
                    ("advantages_outweigh", "body1")):
        label("de93", st, sec, "editorial_2026_alternative",
              "Thay thế — địa chỉ giao hàng bị dùng lại để phân "
              "nhóm khách phục vụ tiếp thị")
    for st, sec in (("disadvantages_outweigh", "body1"),
                    ("advantages_outweigh", "body2")):
        label("de93", st, sec, "editorial_2026_alternative",
              "Thay thế — đối chiếu lịch sử giao dịch với biên lai "
              "để tìm và sửa lỗi tính tiền")

    # -------------------------------------------------------- titles
    for de, new in (
            ("de52", "Having Children Later in Life"),
            ("de84", "Children's Behaviour: TV Content or TV Time?"),
            ("de133", "Foreign Films and TV Programmes versus "
                      "Locally Produced Ones")):
        if D[de]["title"] != new:
            D[de]["title"] = new
            changes.append((f"2026.json/{de}/title", "prompt_title"))
            counts["changed_prompt_title"] += 1

    # --------------------------- corpus: alt S1 qualifier restore
    for de, dv in D.items():
        for st, sv in dv["stances"].items():
            for sec in ("body1", "body2"):
                routes = sv.get(sec, {})
                s1 = "b1s1" if sec == "body1" else "b2s1"
                prim = routes.get("primary", {}).get(s1)
                if not prim or "(" not in prim["title"]:
                    continue
                for rt, slots in routes.items():
                    if rt == "primary" or s1 not in slots:
                        continue
                    r = slots[s1]
                    if (r["en"] == prim["en"]
                            and "(" not in r["title"]):
                        _set(f"2026.json/{de}/stances/{st}/{sec}/"
                             f"{rt}/{s1}", r, "title", prim["title"])
                        counts["qualifier_restored"] += 1

    # ---------------- corpus: extra Minh hoa before He qua result
    for de, dv in D.items():
        for st, sv in dv["stances"].items():
            for sec in ("body1", "body2"):
                for rt, slots in sv.get(sec, {}).items():
                    keys = list(slots)
                    for i, k in enumerate(keys):
                        if (slots[k].get("title") == "Minh họa"
                                and i > 0 and slots[keys[i - 1]].get(
                                    "title") == "Hệ quả"):
                            new_keys = (keys[:i - 1] + [k,
                                        keys[i - 1]] + keys[i + 1:])
                            reordered = {kk: slots[kk]
                                         for kk in new_keys}
                            slots.clear()
                            slots.update(reordered)
                            changes.append((
                                f"2026.json/{de}/stances/{st}/{sec}/"
                                f"{rt}", "order:" + ",".join(new_keys)))
                            counts["ill_reordered"] += 1
                            break

    # --------------------------------------------------- handwriting
    neg = H["negative"]
    _set("handwriting.json/negative/intro2", neg["intro2"], "idea",
         neg["intro2"]["idea"].replace(
             "luyện tập quý giá trong tạo hình chữ",
             "luyện tập quý giá trong việc tạo hình chữ"))


def main():
    before = guards()
    exacts()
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
    by_field = collections.Counter(
        f.split(":")[0] for _, f in changes)
    print(f"slots changed: {len(changes)} {dict(by_field)}")
    for path, field in changes:
        print(f"  {field}: {path}")
    for w in warnings:
        print("WARNING:", w)


if __name__ == "__main__":
    main()
