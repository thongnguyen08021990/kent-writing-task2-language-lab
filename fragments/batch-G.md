# Language Lab fix — batch G: 2025 de91–de105

Schema pilot (`pilot/pilot-data.json`): mỗi đề tab1 (2 paraphrase + analysis + pitfalls), tab2 12 mục vocab IPA BrE + POS + nghĩa Việt + gần nghĩa kèm điều kiện + ví dụ song ngữ + `in_sentence`/`expansion` + URL Cambridge, mỗi stance primary route đầy đủ slot `en/vi/idea/words/title/structure`, tab3 theo slot, tab4 chuỗi lập luận. Chỉ ghi `fragments/batch-G.json` + file này; không sửa file shared, không merge/deploy.

## Phạm vi và số đếm

- 15 đề (de91–de105), 35 stance, 467 slot primary route, 180 mục vocab (12/đề), 30 paraphrase (2/đề).
- 63/63 finding trong `fix/resolution-draft.csv` thuộc phạm vi được ghi `finding_resolutions` từng đề (15 topic-card vocab + 48 finding slot/tab).
- Alternative routes không viết lại toàn bộ theo pilot; chỉ 2 finding chỉ đích danh alternative route được patch trong `alternative_route_patches`: 573 (de93 space_precision s3–s5), 603 (de103 alt_s3).
- Mẫu tương tự áp xuyên stance: intro1 dùng chung bị sai phạm vi thì thay ở mọi stance; firmly/strongly trong stance largely bị hạ đúng mức; cue cắt cụt/không nguyên văn, idea trùng vi và structure nhãn chung được chuẩn hóa ở mọi slot primary, không chỉ slot có finding.

## Sửa chính theo đề

### de91 — Should City Centres Be Car-Free? (findings 539, 564, 565, 566, 567, 568)

Intro1 cũ đổi largely car-free thành restricting cars và mất hai mục đích (giảm ô nhiễm, nâng chất lượng sống) + thêm increasingly discussed — thay ở mọi stance. largely_agree intro2 firmly→largely agree; completely_agree b2s5 “minh họa” cũ là câu khái quát, words rỗng → ví dụ cụ thể xe buýt/làn xe đạp; completely_disagree conclusion bỏ On balance làm yếu mức hoàn toàn. Words cắt cụt (car-free city centre, pedestrian zone, support local) bị loại/thay cue nguyên văn có biên từ.

### de92 — Online Shopping and the Decline of Local Shops (findings 540, 569, 570, 571)

Intro1 rapid growth/transformed tăng mức độ và hạ closing thành pressure — khôi phục increasingly popular + many local shops are closing. b1s3 cue access to a wider bị cắt → wider product range/competitive prices. Hai slot cùng tên Hệ quả (b2s3/b2s4) tách thành hệ quả trực tiếp/dài hạn trong tab4.

### de93 — Should Money Be Spent on Space Exploration? (findings 541, 572, 573, 574, 575)

Intro1 funding space exploration/more pressing issues đổi đối tượng và tiêu chí — khôi phục money spent on developing the technology + more beneficial ways. largely_disagree intro2 firmly→largely disagree đúng mệnh đề. largely_agree b2s4 lặp b2s2 → câu cân trọng lượng thời gian/chắc chắn. Finding 573 (alternative route space_precision s3–s5) patch riêng trong alternative_route_patches, nối cơ chế→minh họa→hệ quả vượt ngoài sứ mệnh. Cue engineering space bị loại.

### de94 — Should Money Go to Elite Sports or Children's Sports? (findings 542, 576, 577, 578, 579)

Intro1 widely argued dịch Đôi khi, thêm governments redirect, bỏ large amounts/Olympic/World Cup — khôi phục đủ. largely_agree intro2 firmly/invest more → largely agree + would be better spent encouraging children...from an early age, VI khớp EN. completely_disagree b1s1 hết quy luận điểm của chính mình cho Supporters; intro2 nêu đúng mệnh đề bị phản đối. Cue public value không có trong câu bị loại.

### de95 — Are Diet and Exercise Necessary for a Long Life? (findings 543, 580, 581, 582, 583, 641)

Intro1 often argued/unnecessary mạnh hơn some people believe/not essential — khôi phục, phân biệt không thiết yếu ≠ vô ích. largely_disagree b2s1 strongly→largely disagree (hết trùng completely_disagree); body1 hai stance disagree hết Supporters of this view, thành nhượng bộ có giới hạn. Chuỗi largely_agree body2 giữ slot hệ quả bổ sung nhưng tab4 nối luận điểm→cơ chế→cân trọng lượng→minh họa, minh họa ghi rõ không bác bỏ lợi ích vận động.

### de96 — Artificial Intelligence and Human Jobs (findings 544, 584, 585)

Intro2 cũ phán quyết có điều kiện (negative if...) — nay negative overall với lý do displacement nhanh hơn retrain; b2s1 bỏ when-hedge tương tự. Hai Hệ quả tách hệ quả trực tiếp/phân phối; words rỗng ở b2s3/b2s4 được điền cue nguyên văn.

### de97 — Should Everyone Stay at School Until 18? (findings 545, 586, 587, 588, 589)

Intro1 Some people argue/all young people thu hẹp everyone — khôi phục mệnh đề trần. largely_disagree intro2/conclusion firmly + lặp nguyên văn → largely disagree/oppose, conclusion thêm lý do không ép cùng lộ trình. completely_agree bỏ free education không có trong đề. largely_agree b1s1 nhượng bộ đổi thành single academic route để khớp điều kiện practical options ở conclusion, không tự bác bỏ stay at school.

### de98 — What Can the Arts Tell Us That Science Cannot? (findings 546, 590, 591)

Intro1 central place/subject of reflection mơ hồ, mất greatly value + musicians/painters/writers — khôi phục. Intro2 hết lặp nguyên văn hai topic sentence, thành luận đề chung; b2s5 ví dụ Shakespeare/Beethoven không cơ chế → ví dụ tiểu thuyết chiến tranh chỉ rõ hiểu biết đạo đức từ bên trong lựa chọn nhân vật. Cue cultural values centuries after bị cắt → cue nguyên văn.

### de99 — University Students Living Away from Home (findings 547, 592, 593)

Intro1 bỏ in some countries/commonly, thêm independently — khôi phục phạm vi. b1s3 household responsibilities dịch sai trách nhiệm gia đình → trách nhiệm sinh hoạt; cue demanding academic bị cắt → demanding academic work.

### de100 — Declining Quality of Life in Large Cities (findings 548, 594, 595)

Intro2 lặp nguyên văn b1s1 và chỉ một nguyên nhân — nay several pressures + hai nhiệm vụ causes/measures, gồm development beyond largest cities để khớp b2s2. b2s2 megacities thu hẹp large cities → the largest cities. Tab4 nối nguyên nhân→biện pháp khớp nhau.

### de101 — Why Do Some People Work Harder Than Others? (findings 549, 596, 597)

Intro1 differences in work ethic/subject of reflection đổi hành vi so sánh và mất always — khôi phục work harder than others + hai câu hỏi. b1s4 slot hệ quả cũ lặp tiền đề → hệ quả khác biệt thời gian/nỗ lực; cue invest time and effort không nguyên văn bị thay.

### de102 — Positive Economic Effects vs Negative Social Effects of Advertising (findings 550, 598, 599, 600)

Intro1 primarily/drives economic growth/harmful, bỏ may và hai nguồn bất mãn — khôi phục may + who they are/what they have. view_a intro2 firmly/vital role → possible economic benefits carry greater weight. view_a b2s3/b2s4 lặp improve products → cơ chế nhận biết thương hiệu/lựa chọn, hệ quả so sánh giá/dịch vụ. Cue remains a subject/showcasing idealised bị loại.

### de103 — Advantages and Disadvantages of a Gap Year (findings 551, 601, 602, 603)

Intro1 increasingly common/subject of debate thêm vào, bỏ in some countries/encouraged — khôi phục. b1s2 working abroad thu hẹp work or travel → working or travelling in unfamiliar places. Finding 603 (alternative route alt_s3) patch riêng, words/idea/structure đầy đủ.

### de104 — Is the Interview a Reliable Method of Hiring? (findings 552, 604, 605, 606, 607)

Intro1 primary/most tăng basic/many, common argument dịch Đôi khi — khôi phục basic selection method/many large companies/whom to employ. largely_agree intro2 firmly→largely agree đúng mệnh đề. completely_disagree b1s1 hết lặp intro2. largely_agree b1s5 minh họa cũ (nhiều vòng phỏng vấn lọc kỹ năng) ủng hộ giá trị phỏng vấn nói chung → ví dụ đánh giá giao tiếp trong nhượng bộ Body 1. Cue situational questions/real workplace bị cắt → cue nguyên văn.

### de105 — Will Public Museums and Art Galleries Still Be Needed? (findings 553, 608, 609, 610)

Agree intro2/conclusion may/many/routine venues hạ mức will no longer be needed — khôi phục agree + public viewing venues, tách rõ specialist conservation facilities là chức năng bảo quản còn lại. b1s4 Some argue vô chủ → câu cân trọng lượng do người viết sở hữu. Disagree b2s1 bỏ However, I disagree lặp intro2, điền words; tab4 nối gốc thật→gắn kết cộng đồng→minh họa.

## Kiểm tra tự động

- JSON parse OK; 15 đề/35 stance/467 slot/180 vocab; mỗi đề đúng 12 vocab + 2 paraphrase.
- Mọi slot đủ en/vi/idea/words/title/structure; `idea` ≠ `vi` ở 467/467 slot; mọi `words` cue xuất hiện nguyên văn trong `en` với biên từ (không cue cắt giữa từ như centre trong centres).
- Tab3 đủ số slot từng stance; tab4 6 mắt xích/stance (intro→Body 1→Body 2→conclusion).
- IPA không chứa ký hiệu eSpeak ɐ/ɛ; 180/180 mục có URL Cambridge Dictionary (UK) theo headword; 149 mục `in_sentence` (term xuất hiện nguyên văn trong câu primary), 31 mục `expansion`.
- Finding coverage: 63 ID duy nhất, khớp đúng tập finding de91–de105 trong resolution-draft.csv, không thiếu/thừa.
- Kiểm tra mức độ: không còn firmly believe/strongly disagree trong stance largely; không slot nào trùng nguyên văn en trong cùng stance.

## Giới hạn / chưa kiểm chứng

- URL Cambridge gắn theo headword chuẩn của pilot; chưa fetch trực tiếp từng trang để xác nhận IPA hiển thị tại thời điểm này — IPA viết theo BrE chuẩn, cần đối chiếu lại khi áp dụng nếu Owner yêu cầu bằng chứng từng trang.
- Slot không có finding giữ en/vi gốc (đã đọc topic sentence/intro/conclusion và slot finding; không thẩm định ngữ nghĩa độc lập từng câu còn lại) nhưng idea/words/structure được chuẩn hóa từ nội dung slot; lấy mẫu ngữ nghĩa độc lập trước khi merge theo PILOT.md.
- Alternative routes ngoài 2 finding nêu trên chưa sửa; quyết định giữ/xóa route thuộc bước áp dụng.
- Chưa chạy preview/UI vì fragment chưa ghi vào dữ liệu shared.
