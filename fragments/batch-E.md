# Language Lab fix batch E — 2025 de61–de75

15 đề, 39 stance, 180 mục tab2 (12/đề), 195 slot patches, phủ 51/51 findings (436–450 topic-pair, 464–499 slot/tab; P0 de64/de69/de71).
Schema pilot: tab1 (2 paraphrase + analysis + pitfalls), tab2 (IPA BrE, POS, VI, near-synonym + điều kiện thay thế, ví dụ song ngữ, in_sentence/expansion, URL Cambridge từng mục; tab2[0] = topic pair đã sửa, kèm topic_pair_patch), stances{label, position, slot_patches, tab4_argument_chain}. Slot patch là field-level (en/vi/idea/words/title/structure) theo stance/section/route/slot + finding_ids + reason; action=insert chỉ de67 integrated synthesis. Không sửa file shared, không merge/deploy.

Similar đã quét và vá: cue words không nguyên văn trong en (lớp lỗi 468) ở mọi route/stance; screen-time/tablet drift de63; calque VI lặp lại (transferable, sustainable hours, retail worker, internalise, dilute, exclusively); therefore→Nhờ đó ở de70/de71/de73; gendered generic de66/de73; most-reliable de66 conclusion. Slot đã vá có idea gist khác vi và words nguyên văn trong en đã vá.
Chưa vá (ngoài finding scope, cần systemic pass riêng): idea=vi ở 1094/1094 slot gốc và words rỗng ở 401 slot alternative-route trong de61–de75; fragment không tự suy diễn gist/cue cho toàn bộ alternative routes.

Validate: `python3` kiểm 15 prompt đúng thứ tự, tab1=2, tab2=12/đề không trùng term, IPA có /.../, source Cambridge, usage_kind khớp example, stance keys khớp 2025.json, tab4 ≥4 mắt xích/stance, mọi patch target tồn tại (insert_after tồn tại), words nguyên văn trong en đã vá, idea≠vi ở slot vá, finding_coverage 51/51 có patch_refs. Kết quả: errors=0.

## de61 — Unemployment vs Unenjoyable Employment
- Task: extent; so sánh thất nghiệp với việc làm không yêu thích, không biến thành khuyên nghỉ việc vô điều kiện
- Findings: 436, 464, 465, 466, 467
- Topic pair: unemployment /ʌnɪmˈplɔɪmənt/ ≠ joblessness — Joblessness chỉ trạng thái/tỷ lệ không có việc; a period of unemployment là một khoảng thời gian cụ thể, không thay bằng joblessness.
- largely_agree: Phần lớn đồng ý: khoảng thất nghiệp có kế hoạch, có điều kiện; patches [b2s4(primary), b1g7_n10_de61_largely_agree_body1_employment_upskill_s3(g7_n10_employment_upskill), b2g7_n10_de61_largely_agree_body2_unemployment_health_s5(g7_n10_unemployment_health), b2g7_n10_de61_largely_agree_body2_unemployment_reskill_s5(g7_n10_unemployment_reskill), b1s3(primary), b2s2(primary), b2s2(g7_n10_unemployment_health), b2s2(g7_n10_unemployment_reskill)]; tab4 4 mắt xích
- largely_disagree: Phần lớn không đồng ý: ở lại làm việc trong lúc tìm lựa chọn khác; patches [b1g7_n10_de61_largely_disagree_body1_unemployment_health_s5(g7_n10_unemployment_health), b1g7_n10_de61_largely_disagree_body1_unemployment_reskill_s5(g7_n10_unemployment_reskill), b1s4(primary), b2g7_n10_de61_largely_disagree_body2_employment_upskill_s3(g7_n10_employment_upskill), b1s2(primary), b1s2(g7_n10_unemployment_health), b1s2(g7_n10_unemployment_reskill), b2s3(primary)]; tab4 4 mắt xích
- completely_disagree: Hoàn toàn không đồng ý: việc an toàn, hợp pháp vẫn hơn thất nghiệp; patches [b1g7_n10_de61_completely_disagree_body1_employment_upskill_s3(g7_n10_employment_upskill), b1s3(primary)]; tab4 4 mắt xích

## de62 — Inventing a New International Language
- Task: advantages outweigh disadvantages; phải cân lợi ích giao tiếp với chi phí phổ cập
- Findings: 437, 468, 469
- Topic pair: communication /kəˌmjuːnɪˈkeɪʃn/ ≠ exchange of information — Exchange of information nhấn trao đổi hai chiều; communication rộng hơn, gồm biểu đạt và hiểu.
- default: Bất lợi nặng hơn lợi ích; patches [intro2(-), conclusion(-), b2s1(primary), b2s2(primary), b2s3(primary), b2s4(primary), b2s5(primary), b2s1(g7_n25_de62_default_body2_alternative), b2s2(g7_n25_de62_default_body2_alternative), b1s2(primary)]; tab4 4 mắt xích

## de63 — Children's Behaviour: TV Content or Screen Time?
- Task: discuss both views + opinion; so sánh nội dung truyền hình với thời lượng xem truyền hình
- Findings: 438, 470, 471, 472, 473
- Topic pair: television viewing time /ˈtelɪvɪʒn ˈvjuːɪŋ taɪm/ ≠ time spent watching television — Hai cụm thay nhau được trong ngữ cảnh này; screen time rộng hơn gồm điện thoại/máy tính bảng, không thay.
- view_a_stronger: Nội dung mạnh hơn; patches [intro1(-), b1s1(primary), b1s1(g7_n26_de63_view_a_stronger_body1_alternative), b1s5(primary), conclusion(-), b2s4(primary), b2s3(primary), b2s1(primary), b2s1(g7_n26_de63_view_a_stronger_body2_alternative)]; tab4 4 mắt xích
- view_b_stronger: Thời lượng mạnh hơn; patches [intro1(-), b2s5(primary), b1s4(primary), b1s3(primary)]; tab4 4 mắt xích
- integrated: Tích hợp có phán đoán: nội dung mạnh hơn ở cùng thời lượng, thời lượng đặt mức tiếp xúc; patches [intro1(-), b2s1(primary), b2s1(g7_n30_de63_integrated_body2_alternative), b2s5(primary), intro2(-), conclusion(-), b1s4(primary), b1s3(primary), b1s1(primary), b1s1(g7_n30_de63_integrated_body1_alternative)]; tab4 4 mắt xích

## de64 — Charity Should Help Own Country or Anywhere?
- Task: discuss both views + opinion; view A là only own country, không phải ưu tiên
- Findings: 439, 474, 475, 476
- Topic pair: charitable aid /ˈtʃærɪtəbəl eɪd/ ≠ aid from charities — Aid from charities giữ nguồn từ thiện; assistance for those in need mất nguồn đó.
- view_a_stronger: View A mạnh hơn: chỉ giúp trong nước; patches [intro2(-), b2s1(primary), b2s1(g7_n26_de64_view_a_stronger_body2_alternative), conclusion(-), intro1(-), b1s2(primary), b1s2(g7_n26_de64_view_a_stronger_body1_alternative), b2s2(primary), b2s4(primary), b2s2(g7_n26_de64_view_a_stronger_body2_alternative)]; tab4 4 mắt xích
- view_b_stronger: View B mạnh hơn: giúp theo nhu cầu bất kể nơi sống; patches [intro2(-), intro1(-), b1s2(primary), b1s4(primary), b1s2(g7_n26_de64_view_b_stronger_body1_alternative), b2s2(primary), b2s2(g7_n26_de64_view_b_stronger_body2_alternative)]; tab4 4 mắt xích
- integrated: Tích hợp: dành một phần cho nhu cầu khẩn trong nước, phần còn lại theo mức nghiêm trọng; patches [intro1(-), b1s1(primary), b1s2(primary), b1s4(primary), b1s1(g7_n30_de64_integrated_body1_alternative), b1s2(g7_n30_de64_integrated_body1_alternative), b2s2(primary), b2s2(g7_n30_de64_integrated_body2_alternative)]; tab4 4 mắt xích

## de65 — Is Work the Most Important Element in Life?
- Task: extent; hai mệnh đề: work most important và without satisfying career life meaningless
- Findings: 440, 477
- Topic pair: a satisfying career /ə ˈsætɪsfaɪɪŋ kəˈrɪə/ ≠ a fulfilling career — Fulfilling nhấn cảm giác ý nghĩa/phát triển; satisfying nhấn hài lòng với công việc. Cả hai thay được khi nói cảm nhận cá nhân.
- largely_agree: Phần lớn đồng ý có tách mệnh đề; patches [b2s3(primary), b1s4(primary), b2s5(primary)]; tab4 4 mắt xích
- largely_disagree: Phần lớn không đồng ý; patches [b1s3(primary), conclusion(-), b1s1(primary), b1s5(primary), b1s1(g7_11_alt), b2s1(primary), b2s4(primary), b2s1(g7_11_alt)]; tab4 4 mắt xích
- completely_disagree: Hoàn toàn không đồng ý; patches [b1s1(primary), b1s1(g7_n29_de65_completely_disagree_body1_alternative), b2s3(g7_n29_de65_completely_disagree_body2_primary)]; tab4 4 mắt xích

## de66 — University Education as the Best Path to Success
- Task: discuss both views + opinion; best way to become successful vs no longer true
- Findings: 441, 478, 479, 480
- Topic pair: a university degree /ə ˌjuːnɪˈvɜːsəti dɪˈɡriː/ ≠ an academic qualification — Academic qualification rộng hơn, gồm diploma/certificate dưới bậc degree; chỉ thay khi không cần đúng bậc đại học.
- view_a_stronger: View A mạnh hơn: đại học là đường tốt nhất cho nhiều nghề; patches [intro1(-), conclusion(-), b1s2(primary), b1s2(g7_n27_de66_view_a_stronger_body1_alternative), b1s3(primary), b2s5(primary)]; tab4 4 mắt xích
- view_b_stronger: View B mạnh hơn: không còn là đường tốt nhất cho mọi người; patches [intro1(-), b2s2(primary), b2s2(g7_n27_de66_view_b_stronger_body2_alternative), b2s3(primary), b1s5(primary)]; tab4 4 mắt xích
- integrated: Tích hợp theo yêu cầu nghề; patches [intro1(-), b2s2(primary), b2s2(g7_n30_de66_integrated_body2_alternative), b2s3(primary), b1s5(primary)]; tab4 4 mắt xích

## de67 — Should All Wild Animals Be Protected?
- Task: discuss both views + opinion; all wild animals vs only certain species
- Findings: 442, 481, 482
- Topic pair: wildlife conservation /ˈwaɪldlaɪf ˌkɒnsəˈveɪʃn/ ≠ protection of wild animals — Protection of wild animals hẹp ở động vật; wildlife conservation gồm cả thực vật và sinh cảnh, và là cụm danh từ.
- view_a_stronger: View A mạnh hơn: bảo vệ cơ bản mọi loài; patches [b1s2(primary), b1s2(g7_n27_de67_view_a_stronger_body1_alternative)]; tab4 4 mắt xích
- view_b_stronger: View B mạnh hơn: tập trung loài nguy cơ cao nhất; patches [b2s2(primary), b2s2(g7_n27_de67_view_b_stronger_body2_alternative)]; tab4 4 mắt xích
- integrated: Tích hợp: bảo vệ cơ bản cho mọi loài, tập trung nguồn lực theo mức tổn thương; patches [b2s2(primary), b2s2(g7_n30_de67_integrated_body2_alternative), b2_synthesis_c(primary), b2_synthesis_c(g7_n30_de67_integrated_body2_alternative)]; tab4 4 mắt xích

## de68 — Why Criminals Reoffend After Release
- Task: cause + solution; majority reoffend after release
- Findings: 443, 483, 484, 485
- Topic pair: repeat offending /rɪˈpiːt əˈfendɪŋ/ ≠ returning to crime — Returning to crime nhấn quay lại phạm tội sau thời gian không phạm; repeat offending là phạm lại nói chung.
- default: Nguyên nhân kép, giải pháp tương ứng; patches [intro2(-), b2s5(primary), b1s2(primary), b1s2(g7_13_main), b1s2(g7_13_alt), b1s4(primary)]; tab4 5 mắt xích

## de69 — Should Parents Be Punished for Their Children's Crimes?
- Task: extent; phân biệt phạt cha mẹ vì tội của con với phạt lỗi riêng của cha mẹ
- Findings: 444, 486, 487
- Topic pair: parental responsibility /pəˈrentl rɪˌspɒnsəˈbɪləti/ ≠ the duties of parents — The duties of parents là nghĩa vụ cụ thể, lỏng hơn; parental responsibility có nghĩa pháp lý riêng cần lưu ý.
- largely_agree: Phần lớn đồng ý: phạt gắn với tái phạm của con trong trường hợp xác định; patches [intro2(-), b1s4(primary), b2s1(primary), conclusion(-), b2s3(primary)]; tab4 4 mắt xích
- largely_disagree: Phần lớn không đồng ý: chỉ phạt lỗi riêng đã chứng minh; patches [intro2(-), conclusion(-), b1s1(primary), b1s3(primary), b1s1(g7_n17_parent_duty_1), b1s1(g7_n17_parent_duty_2)]; tab4 4 mắt xích
- completely_disagree: Hoàn toàn không đồng ý: không phạt cha mẹ, chỉ hỗ trợ; patches [intro2(-), conclusion(-)]; tab4 4 mắt xích

## de70 — Government Should Provide Free Housing
- Task: extent; free housing for everyone who cannot afford it
- Findings: 445, 488, 489, 490
- Topic pair: free housing /friː ˈhaʊzɪŋ/ ≠ rent-free accommodation — Rent-free chỉ miễn tiền thuê, vẫn có thể trả tiện ích/dịch vụ; free housing trong đề là cung cấp không thu tiền nhà ở.
- largely_agree: Phần lớn đồng ý: nhà cơ bản miễn phí, rà soát điều kiện; patches [b1s3(primary), b1s6_de70_largely_agree_body1_primary_cons1(primary), b1s4(primary), b2s2(primary), b2s2(g7_n11_health), b2s2(g7_n11_family_safety)]; tab4 4 mắt xích
- largely_disagree: Phần lớn không đồng ý: hỗ trợ theo nhu cầu thay cam kết miễn phí vĩnh viễn; patches [intro2(-), b2s6_de70_largely_disagree_body2_primary_cons1(primary), b1s2(primary), b1s2(g7_n11_health), b1s2(g7_n11_family_safety)]; tab4 4 mắt xích
- completely_agree: Hoàn toàn đồng ý; patches [b1s2(primary), b1s2(g7_n11_health), b1s2(g7_n11_family_safety)]; tab4 4 mắt xích
- completely_disagree: Hoàn toàn không đồng ý với cung cấp nhà miễn phí; patches [intro2(-), conclusion(-)]; tab4 4 mắt xích

## de71 — Should We Discourage Non-Essential Flights?
- Task: extent; non-essential air travel discouraged rather than restricting car use, tiền đề long-distance flights
- Findings: 446, 491, 492, 493
- Topic pair: non-essential flights /ˌnɒn ɪˈsenʃl flaɪts/ ≠ unnecessary flights — Unnecessary flights đếm được và thay được trong nhiều ngữ cảnh; avoidable air travel không đếm được và rộng hơn.
- largely_agree: Phần lớn đồng ý ưu tiên giảm chuyến bay không thiết yếu; patches [b2s5(primary), b1s3(primary)]; tab4 4 mắt xích
- largely_disagree: Phần lớn không đồng ý thay hạn chế ô tô bằng hạn chế chuyến bay; patches [intro2(-), conclusion(-), b1s5(primary), b2s3(primary)]; tab4 4 mắt xích
- completely_agree: Hoàn toàn đồng ý ưu tiên chuyến bay hơn hạn chế ô tô; patches [b1s5(primary), intro2(-), b2s1(rail_demand_illustration_2025), b2s1(g7_n11_rail_investment), b2s1(g7_n11_price), b2s4(rail_demand_illustration_2025), b1s6_de71_completely_agree_body1_primary_cons1(primary)]; tab4 4 mắt xích
- completely_disagree: Hoàn toàn không đồng ý hạn chế chuyến bay thay ô tô; patches [conclusion(-), b1s3(primary)]; tab4 4 mắt xích

## de72 — Young People Admiring Media and Sports Stars
- Task: positive or negative development; admire media personalities/sports stars despite poor example
- Findings: 447, 494, 495
- Topic pair: celebrity /səˈlebrəti/ ≠ famous person — Famous person rõ chỉ người; celebrity cũng có thể là trạng thái nổi tiếng.
- default: Phần lớn tích cực có điều kiện; patches [intro1(-), b2s3(primary)]; tab4 4 mắt xích

## de73 — Human Tendency to Copy One Another
- Task: extent; tendency to copy shown in popularity of fashion/consumer goods
- Findings: 448, 496, 497
- Topic pair: imitate others /ˈɪmɪteɪt ˈʌðəz/ ≠ copy other people — Copy other people thông dụng; imitate others trang trọng/học thuật hơn. Copy /ˈkɒpi/.
- largely_disagree: Phần lớn không đồng ý với cách suy luận từ popularity; patches [b1s3(primary), b1s1(primary), b1s1(g7_n19_73_peers), b1s1(g7_n19_73_visibility), b2s6_de73_largely_disagree_body2_primary_cons1(primary)]; tab4 4 mắt xích
- largely_agree: Phần lớn đồng ý; patches [b2s3(primary), b2s1(primary), b2s1(g7_n19_73_peers), b2s1(g7_n19_73_visibility), b1s6_de73_largely_agree_body1_primary_cons1(primary)]; tab4 4 mắt xích
- completely_agree: Hoàn toàn đồng ý; patches [b1s3(primary), b1s1(primary), b1s1(g7_full_development), b1s1(g7_full_social_proof), b1s1(g7_full_avoid_exclusion), b2p2_de73_completely_agree_body2_primary_ill1(primary)]; tab4 4 mắt xích

## de74 — Is Having Ambition a Good Quality?
- Task: two questions: importance of ambition + positive/negative characteristic
- Findings: 449, 498
- Topic pair: ambition /æmˈbɪʃn/ ≠ drive to succeed — Drive to succeed nhấn động lực thành công; ambition gồm mục tiêu địa vị/quyền lực/ảnh hưởng và có thể đếm được một tham vọng cụ thể.
- default: Quan trọng và phần lớn tích cực khi có giới hạn đạo đức; patches [intro2(-), conclusion(-), b2s1(primary), b2s1(g7_n20_de74_ethical_limits), b2s1(g7_n20_de74_shared_success)]; tab4 4 mắt xích

## de75 — Small Classes for Language Learning
- Task: discuss both views + opinion; small classes more beneficial vs class size little difference
- Findings: 450, 499
- Topic pair: small classes /smɔːl ˈklɑːsɪz/ ≠ small teaching groups — Small teaching groups có thể là nhóm nhỏ trong lớp lớn; small classes là toàn lớp ít học viên. Classes BrE /ˈklɑːsɪz/.
- view_a_stronger: View A mạnh hơn: lớp nhỏ có lợi hơn; patches [intro1(-), intro2(-)]; tab4 4 mắt xích
- view_b_stronger: View B mạnh hơn: sĩ số ít khác biệt; patches [intro1(-), b2s2(primary), b2s2(g7_n27_de75_view_b_stronger_body2_alternative)]; tab4 4 mắt xích
- integrated: Tích hợp theo loại hoạt động; patches [intro1(-), b2s2(primary), b2s2(g7_n30_de75_integrated_body2_alternative)]; tab4 4 mắt xích
