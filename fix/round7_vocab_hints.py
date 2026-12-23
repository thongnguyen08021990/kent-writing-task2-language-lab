#!/usr/bin/env python3
"""Round-7 vocab + tab3 hint fixes for academic-v2.json.

Scope (parent task, 2026-12-21):
  vocab: 2026 de128 decrease noun IPA, de38 screen time example,
  de80 work motivation example, 2025 de87 remote work gloss, and every
  fragment/imperative vocab example in the corpus (52) rewritten as a
  full declarative sentence;
  tab3: cloze hints regenerated where the quoted phrase was not
  verbatim (105), passive reporting "It is argued that…" participle
  hints, while-conjunction/gerund hints; movable if/even-if chunks
  nested after a because-clause de-movabled (6 records, 3 sentences).
Broader/narrower + substitutable derivation live in language-lab.js.
Idempotent. Run: python3 fix/round7_vocab_hints.py && node check.js
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "fix"))
import round3_exercises as r3  # noqa: E402

# (year, de, vocab index) -> (example_en, example_vi)
FRAGMENTS = {
    (2025, "de40", 11): (
        "A one-size-fits-all model cannot suit every town.",
        "Một mô hình một cỡ cho mọi nơi không thể hợp với mọi thị trấn."),
    (2026, "de26", 0): (
        "Policy should reduce the income gap between rich and poor.",
        "Chính sách nên giảm khoảng cách thu nhập giữa người giàu và người nghèo."),
    (2026, "de28", 8): (
        "Schools should give greater priority to career preparation.",
        "Trường học nên ưu tiên chuẩn bị nghề nghiệp hơn."),
    (2026, "de31", 2): (
        "All candidates must meet the same job-specific standards.",
        "Mọi ứng viên phải đáp ứng cùng tiêu chuẩn của từng nhiệm vụ."),
    (2026, "de35", 8): (
        "Advisers should test realistic employment pathways with each learner.",
        "Cố vấn nên kiểm chứng lộ trình việc làm thực tế cùng từng người học."),
    (2026, "de35", 9): (
        "Each learner should identify a feasible first step.",
        "Mỗi người học nên xác định một bước đầu khả thi."),
    (2026, "de36", 11): (
        "Education should match labour demand in the local economy.",
        "Giáo dục nên khớp với nhu cầu lao động trong nền kinh tế địa phương."),
    (2026, "de37", 5): (
        "Public health needs protection through regulation and policy.",
        "Sức khỏe cộng đồng cần được bảo vệ qua quy định và chính sách."),
    (2026, "de37", 6): (
        "Policy should reduce income and environmental barriers to healthy food.",
        "Chính sách nên giảm rào cản thu nhập và môi trường đối với thực phẩm lành mạnh."),
    (2026, "de39", 11): (
        "An informal meeting afterwards can help neighbours get to know each other.",
        "Một cuộc gặp không trang trọng sau đó có thể giúp hàng xóm làm quen với nhau."),
    (2026, "de40", 8): (
        "Retirees want to maintain their preferred standard of living.",
        "Người nghỉ hưu muốn duy trì mức sống mong muốn của mình."),
    (2026, "de88", 10): (
        "Passengers should check the replacement bus stops before leaving.",
        "Hành khách nên kiểm tra điểm dừng xe buýt thay thế trước khi đi."),
    (2026, "de106", 1): (
        "Museums should return them to their country of origin.",
        "Bảo tàng nên trả chúng cho quốc gia xuất xứ."),
    (2026, "de107", 0): (
        "Remote workers can live without face-to-face contact for long periods.",
        "Người làm việc từ xa có thể sống không có tiếp xúc trực tiếp trong thời gian dài."),
    (2026, "de107", 6): (
        "Workers avoid committing to a long commute when they can work from home.",
        "Người lao động tránh chấp nhận quãng đi làm xa khi có thể làm việc tại nhà."),
    (2026, "de107", 9): (
        "Colleagues may meet only during scheduled calls.",
        "Đồng nghiệp có thể chỉ gặp nhau trong các cuộc gọi đã hẹn."),
    (2026, "de108", 7): (
        "Some teenagers leave school without usable qualifications.",
        "Một số thanh thiếu niên rời trường mà không có chứng chỉ dùng được."),
    (2026, "de108", 8): (
        "Schools should teach a marketable skill alongside academic subjects.",
        "Trường học nên dạy một kỹ năng có nhu cầu thị trường bên cạnh các môn học thuật."),
    (2026, "de108", 9): (
        "Graduates often apply for an entry-level position first.",
        "Sinh viên mới tốt nghiệp thường ứng tuyển vị trí khởi đầu trước."),
    (2026, "de109", 8): (
        "Firms should link research to production trials before investing heavily.",
        "Doanh nghiệp nên gắn nghiên cứu với thử nghiệm sản xuất trước khi đầu tư lớn."),
    (2026, "de109", 9): (
        "Engineers install a prototype on a production line to test it.",
        "Kỹ sư lắp một nguyên mẫu lên dây chuyền sản xuất để kiểm tra."),
    (2026, "de110", 5): (
        "Readers can access breaking news at any time.",
        "Độc giả có thể truy cập tin nóng bất cứ lúc nào."),
    (2026, "de110", 7): (
        "Journalists check reports against original sources before publishing.",
        "Nhà báo đối chiếu bài đưa tin với nguồn gốc trước khi xuất bản."),
    (2026, "de110", 11): (
        "Some listeners wait for a scheduled bulletin instead of checking constantly.",
        "Một số thính giả chờ bản tin định kỳ thay vì kiểm tra liên tục."),
    (2026, "de111", 9): (
        "Shoppers should buy fewer urgently shipped products.",
        "Người mua sắm nên mua ít sản phẩm giao gấp hơn."),
    (2026, "de111", 11): (
        "Better planning can reduce avoidable journeys.",
        "Lập kế hoạch tốt hơn có thể giảm các chuyến đi có thể tránh."),
    (2026, "de112", 7): (
        "Repairers should not discard usable components.",
        "Thợ sửa chữa không nên loại bỏ linh kiện còn dùng được."),
    (2026, "de112", 11): (
        "Technicians preserve the useful assembly for another product.",
        "Kỹ thuật viên giữ cụm lắp ráp còn hữu ích cho một sản phẩm khác."),
    (2026, "de114", 3): (
        "The state should distribute public resources by need.",
        "Nhà nước nên phân bổ nguồn lực công theo nhu cầu."),
    (2026, "de114", 7): (
        "A free press can challenge abuses of power.",
        "Báo chí tự do có thể thách thức các hành vi lạm quyền."),
    (2026, "de114", 9): (
        "Appointments should be less dependent on personal connections.",
        "Việc bổ nhiệm nên ít phụ thuộc vào quan hệ cá nhân hơn."),
    (2026, "de114", 11): (
        "Lawmakers must make that principle enforceable.",
        "Nhà lập pháp phải làm nguyên tắc đó có thể thực thi được."),
    (2026, "de115", 3): (
        "Travellers can arrange a feasible trip independently.",
        "Du khách có thể tự thu xếp một chuyến đi khả thi."),
    (2026, "de115", 6): (
        "Hotels buy goods from nearby suppliers where possible.",
        "Khách sạn mua hàng từ nhà cung cấp gần đó khi có thể."),
    (2026, "de115", 7): (
        "Tourism policy should avoid excessive pressure on destinations.",
        "Chính sách du lịch nên tránh áp lực quá mức lên các điểm đến."),
    (2026, "de115", 9): (
        "Families often plan a first trip abroad together.",
        "Các gia đình thường cùng lên kế hoạch cho chuyến nước ngoài đầu tiên."),
    (2026, "de116", 3): (
        "Many workers support dependants for many years.",
        "Nhiều người lao động hỗ trợ người phụ thuộc trong nhiều năm."),
    (2026, "de116", 6): (
        "Investors can support social enterprises at scale.",
        "Nhà đầu tư có thể hỗ trợ doanh nghiệp xã hội ở quy mô lớn."),
    (2026, "de116", 7): (
        "Charities help at a scale unavailable to most individuals.",
        "Tổ chức từ thiện giúp đỡ ở quy mô mà phần lớn cá nhân không thể đạt được."),
    (2026, "de116", 9): (
        "Employers struggle to retain trained staff between terms.",
        "Người sử dụng lao động gặp khó khăn trong việc giữ nhân sự đã đào tạo giữa các học kỳ."),
    (2026, "de116", 10): (
        "Governments should prioritise needs before large-scale philanthropy.",
        "Chính phủ nên ưu tiên các nhu cầu thiết yếu trước thiện nguyện quy mô lớn."),
    (2026, "de117", 0): (
        "Some people want to increase the minimum legal age for driving.",
        "Một số người muốn tăng độ tuổi tối thiểu hợp pháp để lái xe."),
    (2026, "de117", 1): (
        "Stricter tests could improve road safety for all users.",
        "Bài kiểm tra nghiêm hơn có thể cải thiện an toàn đường bộ cho mọi người dùng."),
    (2026, "de117", 2): (
        "Raising the age would delay independent driving for teenagers.",
        "Nâng độ tuổi sẽ trì hoãn việc lái xe độc lập ở thanh thiếu niên."),
    (2026, "de117", 5): (
        "New drivers must learn to judge safe gaps in traffic.",
        "Người mới lái phải học cách ước lượng khoảng trống an toàn trong giao thông."),
    (2026, "de117", 10): (
        "Officials check eligibility before issuing a licence.",
        "Cán bộ kiểm tra điều kiện đủ tư cách trước khi cấp bằng lái."),
    (2026, "de117", 11): (
        "Officials check an applicant's date of birth at the test centre.",
        "Cán bộ kiểm tra ngày sinh của người nộp đơn tại trung tâm sát hạch."),
    (2026, "de118", 0): (
        "Many families prefer to live in a horizontal city.",
        "Nhiều gia đình thích sống ở một thành phố trải ngang."),
    (2026, "de118", 1): (
        "Some residents prefer a vertical city with homes above shops.",
        "Một số cư dân thích thành phố dọc với nhà ở phía trên cửa hàng."),
    (2026, "de118", 4): (
        "Building upwards can reduce urban sprawl.",
        "Xây dựng theo chiều cao có thể giảm lan tỏa đô thị."),
    (2026, "de118", 9): (
        "Residents step into a shared garden behind the flats.",
        "Cư dân bước vào khu vườn chung phía sau các căn hộ."),
    (2026, "de119", 7): (
        "Poor families are pushed into overcrowded housing.",
        "Các gia đình nghèo bị đẩy vào nhà ở chật chội quá tải."),
    (2026, "de119", 9): (
        "Commuters depend on overloaded routes every morning.",
        "Người đi làm phụ thuộc vào các tuyến quá tải mỗi buổi sáng."),
}


def main():
    path = ROOT / "academic-v2.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    prompts = {(p["year"], p["id"]): p for p in data["prompts"]}
    stats = {"vocab_exact": 0, "fragments": 0, "hints": 0,
             "de_movable": 0}

    def vocab(year, de, idx):
        return prompts[(year, de)]["tab2_vocabulary"][idx]

    # --- exact vocab fixes -------------------------------------------
    v = vocab(2026, "de128", 1)
    assert v["term"] == "a decrease in crime", v
    if v["ipa_br"] != "/ə ˈdiːkriːs ɪn kraɪm/":
        v["ipa_br"] = "/ə ˈdiːkriːs ɪn kraɪm/"  # noun stress, not verb
        stats["vocab_exact"] += 1
    v = vocab(2026, "de38", 7)
    assert v["term"] == "screen time", v
    new = ("Excessive screen time can displace sleep and physical "
           "activity.",
           "Thời gian trước màn hình quá mức có thể chiếm chỗ của "
           "giấc ngủ và vận động thể chất.")
    if (v["example_en"], v["example_vi"]) != new:
        v["example_en"], v["example_vi"] = new
        stats["vocab_exact"] += 1
    v = vocab(2026, "de80", 3)
    assert v["term"] == "work motivation", v
    new = ("Pay can strengthen work motivation, especially when basic "
           "expenses are hard to meet.",
           "Lương có thể tăng động lực làm việc, nhất là khi chi phí "
           "thiết yếu khó trang trải.")
    if (v["example_en"], v["example_vi"]) != new:
        v["example_en"], v["example_vi"] = new
        stats["vocab_exact"] += 1
    v = vocab(2025, "de87", 0)
    assert v["term"] == "remote work", v
    if v["vi"] != "làm việc từ xa":
        v["vi"] = "làm việc từ xa"  # not only at home (see condition)
        stats["vocab_exact"] += 1

    v = vocab(2025, "de109", 0)
    assert v["term"] == "elderly care", v
    # Condition says the NP is substitutable; the old example
    # ("systems for elderly care") made the test produce the awkward
    # "systems for care for older people", downgrading the label
    # against its own condition.
    new = ("Elderly care should be funded as an essential public "
           "service.",
           "Chăm sóc người cao tuổi nên được cấp kinh phí như một "
           "dịch vụ công thiết yếu.")
    if (v["example_en"], v["example_vi"]) != new:
        v["example_en"], v["example_vi"] = new
        stats["vocab_exact"] += 1

    # --- fragment examples -> full declarative sentences -------------
    for (year, de, idx), (en, vi) in FRAGMENTS.items():
        v = vocab(year, de, idx)
        if (v["example_en"], v["example_vi"]) != (en, vi):
            v["example_en"], v["example_vi"] = en, vi
            stats["fragments"] += 1

    # --- tab3 hints + movable ----------------------------------------
    for p in data["prompts"]:
        for stance in p["stances"].values():
            for entry in stance.get("tab3_sentence_structure", []):
                cloze = entry.get("cloze")
                if cloze:
                    # Same span/answer repairs as round3, so a content
                    # edit after that pass cannot leave an unsafe or
                    # phrase-cutting span / forbidden variant behind.
                    repaired = r3.repair_cloze_span(
                        entry["example_en"], cloze,
                        p.get("tab2_vocabulary") or ())
                    answers = r3.fix_answers(entry["example_en"], cloze)
                    if answers != cloze.get("answers"):
                        cloze["answers"] = answers
                        repaired = True
                    hint = r3.make_hint(entry["example_en"], cloze)
                    if hint and hint != cloze.get("hintVi"):
                        cloze["hintVi"] = hint
                        repaired = True
                    if repaired:
                        stats["hints"] += 1
                assembly = entry.get("assembly")
                parts = assembly if isinstance(assembly, list) \
                    else [assembly] if assembly else []
                for part in parts:
                    if not isinstance(part, dict):
                        continue
                    chunks = part.get("chunks") or []
                    by_id = {c["id"]: c for c in chunks}
                    kept = []
                    for group in part.get("movable", []):
                        ids = group.get("ids", [])
                        text = " ".join(by_id[i]["text"] for i in ids
                                        if i in by_id)
                        idxs = [chunks.index(by_id[i]) for i in ids
                                if i in by_id]
                        before = " ".join(
                            c["text"] for c in chunks[:min(idxs)]) \
                            if idxs else ""
                        if re.match(r"\s*(even\s+)?if\b", text, re.I) \
                                and re.search(r"\bbecause\b", before,
                                              re.I):
                            # De-movable: fronting the nested
                            # condition alone reattaches it to the
                            # main claim. Pin its order instead.
                            stats["de_movable"] += 1
                            precedence = part.setdefault(
                                "precedence", [])
                            for cid in ids:
                                pos = chunks.index(by_id[cid])
                                if pos > 0:
                                    pair = [chunks[pos - 1]["id"], cid]
                                    if pair not in precedence:
                                        precedence.append(pair)
                                if pos + 1 < len(chunks):
                                    pair = [cid,
                                            chunks[pos + 1]["id"]]
                                    if pair not in precedence:
                                        precedence.append(pair)
                            continue
                        kept.append(group)
                    if "movable" in part:
                        part["movable"] = kept

    path.write_text(json.dumps(data, ensure_ascii=False, indent=1)
                    + "\n", encoding="utf-8")
    print(stats)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
