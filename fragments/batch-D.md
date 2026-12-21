# Language Lab fix — batch D (2025 de46–de60)

Schema pilot (`pilot/pilot-data.json`) thích ứng cho slot patches: mỗi đề có tab1 (2 paraphrase + analysis + pitfalls), tab2 12 mục từ vựng IPA BrE có nguồn Cambridge UK + điều kiện gần nghĩa + in_sentence/expansion, topic_pair_correction, và theo từng stance: label/position, slot_patches (findings + similar instances, en/vi/idea/words nguyên văn/title/structure theo slot), tab4_argument_chain. Không sửa file shared nào.

Tổng: 15 đề, 180 mục từ vựng, 69 slot patches (gồm 22 similar instances), 62 findings trong phạm vi đều được gán patch/topic correction.

## de46 — Does Technology Decrease or Encourage Crime?

- Task: discuss both views + own opinion (view A: technology helps reduce crime; view B: creates new criminal opportunities)
- Findings: F340, F401; stances: view_a_stronger, view_b_stronger, integrated
- Topic pair: digital surveillance /ˈdɪdʒɪtəl səˈveɪləns/ ≠ electronic monitoring /ˌelɪkˈtrɒnɪk ˈmɒnɪtərɪŋ/ — IPA cũ sai trọng âm surveillance (səvˈeɪləns) và electronic (ɪlɛktrˈɒnɪk, ký hiệu eSpeak ɛ); VI cũ dịch electronic thay vì digital; hai cụm không thay thế tự do (xem tab2).
  - [F340] view_a_stronger/intro/-/intro2: Thesis cũ nói 'greater benefits' mơ hồ, không nêu lợi ích là giảm/phòng ngừa tội phạm như view A của đề; words cue 'i firmly believe' không xuất hiện trong câu.
  - [similar] view_a_stronger/body1/primary/b1s2: Similar: words cue 'cybercrime and online fraud' không nguyên văn (câu liệt kê có dấu phẩy và identity theft ở giữa).
  - [similar] view_b_stronger/body2/primary/b2s2: Similar: slot không có words cue; bổ sung cue nguyên văn và idea tách khỏi vi như pilot.
  - [similar] integrated/body1/primary/b1s1: Similar: words cue 'enhance surveillance and forensic analysis' không có trong câu; cue 'view argue' cắt dở cụm.
  - [similar] integrated/body2/primary/b2s2: Similar: cùng câu với view_a b1s2, cue ghép không nguyên văn.

## de47 — Hosting International Sporting Events

- Task: discuss both views + own opinion (view A: hosting benefits a country; view B: negative effects)
- Findings: F341, F342, F343, F344, F402; stances: view_a_stronger, view_b_stronger, integrated
- Topic pair: host sporting events /həʊst ˈspɔːtɪŋ ɪˈvents/ ≠ stage sports competitions /steɪdʒ spɔːts ˌkɒmpəˈtɪʃənz/ — IPA cũ sai trọng âm events/competitions và ký hiệu eSpeak ɛ; stage sports competitions hẹp hơn (tổ chức thi đấu) so với host (đăng cai, gánh chi phí/hạ tầng) nên không thay tự do.
  - [F341] view_a_stronger/intro/-/intro1: Intro1 cũ thêm major và phép so sánh 'more benefits than drawbacks' không có trong đề (đề chỉ nói benefits vs negative effects).
  - [F342] view_a_stronger/intro/-/intro2: Thesis cũ dựa vào điều kiện 'well-planned and realistically budgeted' nhưng chưa nói rõ khi thiếu điều kiện thì kết luận đổi; 'especially for developing countries' ở nhượng bộ bị bỏ rơi ở conclusion.
  - [F343] view_a_stronger/body2/primary/b2s2: B2s2 cũ liệt kê bốn lợi ích rời rạc, không nối với điều kiện kiểm soát chi phí ở b2s1; words cue ghép không nguyên văn.
  - [F344] view_b_stronger/intro/-/intro2: VI cũ bỏ 'like the Olympics or World Cup', bỏ often/particularly for developing countries và đổi thành 'cho nhiều nước chủ nhà', làm nhẹ lập trường.
  - [similar] view_b_stronger/body1/primary/b1s2: Similar: cùng câu b2s2 của view_a, cue ghép 'boost tourism and attract foreign investment' không nguyên văn.
  - [similar] integrated/body1/primary/b1s2: Similar: cue ghép không nguyên văn như hai stance kia.

## de48 — Who Should Be Responsible for Health and Diet?

- Task: discuss both views + own opinion (view A: individuals responsible; view B: governments ensure access to healthy food/lifestyles)
- Findings: F345, F346, F347, F403; stances: view_a_stronger, view_b_stronger, integrated
- Topic pair: a balanced diet /ə ˈbælənst ˈdaɪət/ ≠ a nutritionally varied diet /ə njuːˈtrɪʃənəli ˈveərid ˈdaɪət/ — IPA cũ dùng ký hiệu eSpeak ɐ và sai nguyên âm balanced/nutritionally; varied (đa dạng) không đồng nghĩa balanced (cân bằng tỉ lệ).
  - [F345] view_a_stronger/intro/-/intro1: Intro1 cũ đổi vế B 'ensure access' thành 'bear primary responsibility for maintaining citizens' health', lệch đề; áp dụng cho cả ba stance dùng chung câu này.
  - [similar] view_a_stronger/intro/-/intro2: Similar: words cue 'public health' và 'i firmly believe' không có trong câu.
  - [F347] view_b_stronger/body1/primary/b1s4: Câu cũ khẳng định so sánh kết quả 'better than those who rely solely on external support' không có căn cứ trong chuỗi nhượng bộ và tự phá phía B; thay bằng hệ quả có điều kiện.
  - [F346] view_b_stronger/conclusion/-/conclusion: Conclusion cũ tuyệt đối hoá 'only the state can... for everyone', mâu thuẫn nhượng bộ trách nhiệm cá nhân và quá tay so với thân bài.
  - [similar] integrated/intro/-/intro1: Similar F345: cùng intro1 lệch vế B như view_a.
  - [similar] integrated/intro/-/intro2: Similar: words cue 'affordable accessible' không nguyên văn (câu có dấu phẩy).

## de49 — School Selection by Academic Ability

- Task: discuss both views + own opinion (view A: select by academic ability; view B: mixed abilities together)
- Findings: F348, F349, F350, F351, F404; stances: view_a_stronger, view_b_stronger, integrated
- Topic pair: academic ability /ˌækəˈdemɪk əˈbɪləti/ ≠ scholastic aptitude /skəˈlæstɪk ˈæptɪtjuːd/ — IPA cũ dùng ký hiệu eSpeak ɐ/ɛ, sai nguyên âm academic/scholastic/aptitude; aptitude (năng khiếu tiềm năng) hẹp hơn ability.
  - [F348] view_a_stronger/body2/primary/b2s1: Câu cũ nói grouping trong lớp nhưng đề vế A là schools select students; words cue 'group students by ability' không nguyên văn. Sửa để nối hai cơ chế và giữ điều kiện.
  - [F349] view_a_stronger/body2/primary/b2s4: Hệ quả cũ 'produce top academic performers and specialised talent' nhảy cóc từ cơ chế khớp thách thức và khẳng định quá mạnh.
  - [F350] view_a_stronger/body2/primary/b2s5: Minh họa cũ chỉ nói nhóm tạm thời môn toán, chưa nối điều kiện đánh giá lại/chuyển nhóm ở intro–conclusion.
  - [F351] view_b_stronger/body2/primary/b2s2: VI cũ dùng 'chúng' cho students và dịch cứng 'tài năng đa dạng'; words cue 'develop empathy and cooperation' không nguyên văn.
  - [similar] view_b_stronger/body1/primary/b1s4: Similar F349: cùng câu hệ quả nhảy cóc ở phía nhượng bộ.
  - [similar] integrated/body1/primary/b1s1: Similar F348: cue 'group students by ability' không nguyên văn và lẫn selection/grouping.

## de50 — Printed Books in the Digital Era

- Task: discuss both views + own opinion (view A: printed books unnecessary, all writing stored electronically; view B: printed books still important)
- Findings: F352, F353, F354, F355; stances: view_a_stronger, view_b_stronger, integrated
- Topic pair: printed books /ˈprɪntɪd bʊks/ ≠ physical books /ˈfɪzɪkəl bʊks/ — Không có finding topic-card cho de50; IPA cũ đã đúng, giữ nguyên. Physical books nhấn vật thể, printed books nhấn bản in giấy — gần thay thế được trong đề này.
  - [F352] view_a_stronger/intro/-/intro1: Intro1 cũ đổi 'not necessary because all writing can be stored electronically' thành 'entirely replaced by electronic formats', mạnh hơn đề và bỏ lý do lưu trữ.
  - [F355] view_a_stronger/body2/primary/b2s1: Luận điểm cũ liệt kê convenience/accessibility/costs chồng lấn b2s2 và cue 'exceptional convenience accessibility' không nguyên văn; tách ba cơ chế lưu trữ–truy cập–phân phối.
  - [F354] view_a_stronger/body2/primary/b2s2: Câu cũ lặp accessibility của b2s1 và khẳng định 'anywhere in the world' tuyệt đối; giới hạn điều kiện kết nối/thiết bị.
  - [F353] view_a_stronger/conclusion/-/conclusion: Conclusion cũ đổi tiêu chí necessary thành more practical; sửa quay về câu hỏi cần thiết hay không, giữ nhượng bộ chức năng của print.
  - [similar] view_b_stronger/body2/primary/b2s2: Similar: cue 'deep comprehension/physical books' không có trong câu.
  - [similar] integrated/body1/primary/b1s3: Similar: cue 'avoid printing and shipping costs' không nguyên văn.

## de51 — Advertisements Becoming More Common in Daily Life

- Task: positive or negative development? (advertisements becoming more common in everyday life)
- Findings: F282, F283, F405; stances: default
- Topic pair: advertising exposure /ˈædvətaɪzɪŋ ɪkˈspəʊʒə/ ≠ contact with advertisements /ˈkɒntækt wɪð ədˈvɜːtɪsmənts/ — IPA cũ sai trọng âm advertising/exposure/advertisements và ký hiệu eSpeak; exposure (mức độ chịu tác động) không đồng nghĩa contact (sự tiếp xúc).
  - [F282] default/body2/primary/b2s2: B2s2 cũ nêu doanh thu giúp thông tin miễn phí rồi b2s3 lặp lại cùng cơ chế; sửa b2s2 thành mắt xích khám phá lựa chọn, để doanh thu cho b2s3.
  - [F283] default/body2/alternative/b2alternative_followup_turn12_de51_body2: Câu alternative bị ghi chức năng Hệ quả nhưng thực chất minh họa lợi ích nhắm mục tiêu địa phương; words rỗng. Sửa title/structure/words, giữ nguyên câu.

## de52 — Disadvantages of Communication Technology

- Task: extent agree/disagree: disadvantages of communication technology outweigh advantages
- Findings: F356, F357, F358, F406; stances: largely_agree, largely_disagree, completely_agree, completely_disagree
- Topic pair: digital communication /ˈdɪdʒɪtəl kəˌmjuːnɪˈkeɪʃən/ ≠ electronic interaction /ˌelɪkˈtrɒnɪk ˌɪntərˈækʃən/ — IPA cũ sai trọng âm communication/interaction/electronic và ký hiệu eSpeak; electronic interaction rộng hơn (gồm tương tác người–máy), không đồng nghĩa truyền thông số giữa người với người.
  - [F358] largely_agree/body2/primary/b2s4: Slot ghi Cân trọng lượng nhưng câu cũ chỉ là hệ quả giấc ngủ/lo âu, chưa cân với lợi ích tiện lợi; sửa thành câu cân rõ, giữ hệ quả ở slot cons1 kế tiếp.
  - [F356] largely_disagree/body2/primary/b2s1: Câu cũ 'transformed society in overwhelmingly positive ways' mạnh hơn mức largely, mơ hồ và không trả lời phép cân outweigh của đề.
  - [F357] completely_agree/intro/-/intro2: Intro2 cũ thu hẹp chủ thể thành 'excessive mobile-device use', đổi mệnh đề của đề; words rỗng. Khôi phục chủ thể công nghệ, giữ hai cơ chế hại.
  - [similar] completely_agree/conclusion/-/conclusion: Similar F357: conclusion cũng thu hẹp thành excessive mobile-device use.

## de53 — Economic Growth as the Solution to World Poverty

- Task: extent, hai mệnh đề: (1) growth là cách DUY NHẤT chấm dứt nghèo đói; (2) nên dừng growth vì hại môi trường. Phải trả lời cả hai.
- Findings: F359, F360, F361, F362, F407; stances: largely_agree, largely_disagree
- Topic pair: reduce poverty /rɪˈdjuːs ˈpɒvəti/ ≠ alleviate poverty /əˈliːvieɪt ˈpɒvəti/ — IPA cũ sai trọng âm reduce/alleviate và ký hiệu eSpeak ɐ; alleviate = giảm mức độ nghiêm trọng, reduce = giảm lượng/mức — không thay tự do (xem pilot tab2).
  - [F359] largely_agree/intro/-/intro2: P0: intro2 cũ chỉ trả lời mệnh đề dừng tăng trưởng ô nhiễm, không bác bỏ 'only way to end poverty'. Lấy thesis pilot đã duyệt.
  - [F362] largely_agree/body2/primary/b2s4: Câu cũ 'Some argue...' vô chủ ở slot cân trọng lượng, người viết không sở hữu lập trường; thay bằng câu cân do người viết sở hữu (pilot).
  - [F360,361] largely_disagree/intro/-/intro2: P0: intro2 cũ chưa bác bỏ rõ 'only way'; F361 (all stances) là thiếu stance completely — pilot ghi nhận không tự thêm stance, quyết định sản phẩm. Words cue 'remains essential' không có trong câu.
  - [similar] largely_disagree/body1/primary/b1s4: Similar F362: cùng câu 'Some argue...' vô chủ ở phía nhượng bộ; quy chiếu critics rõ.

## de54 — Business and Cultural Contact Between Countries

- Task: discuss both views + own opinion (view A: increasing business/cultural contact has many positive effects; view B: loss of national identity)
- Findings: F363, F364, F408; stances: view_a_stronger, view_b_stronger, integrated
- Topic pair: cultural exchange /ˈkʌltʃərəl ɪksˈtʃeɪndʒ/ ≠ sharing cultural traditions /ˈʃeərɪŋ ˈkʌltʃərəl trəˈdɪʃənz/ — IPA cũ sai trọng âm exchange/traditions và ký hiệu eSpeak; cultural exchange hẹp hơn business and cultural contact của đề, sharing traditions chỉ là một hình thức giao lưu.
  - [F363] view_a_stronger/intro/-/intro1: Intro1 cũ thêm phép cân 'more benefits or erodes' không có trong đề và thu hẹp business contact thành exchange; áp dụng cả ba stance.
  - [F364] view_a_stronger/body2/primary/b2s5: Minh họa cũ: thu nhập lễ hội tài trợ lớp ngôn ngữ — nhân quả gượng và lệch luận điểm làm giàu xã hội/tạo cơ hội; thay minh họa nối đúng cơ chế trao đổi ý tưởng/thị trường.
  - [similar] view_b_stronger/body1/primary/b1s5: Similar F364: cùng minh họa lễ hội nhân quả gượng ở phía nhượng bộ.
  - [similar] integrated/body2/primary/b2s3: Similar: cue 'weakening connection to cultural roots' không nguyên văn.

## de55 — One Global Legal System vs National Laws

- Task: discuss both views + own opinion (view A: single global legal system; view B: each country its own laws)
- Findings: F365, F366, F367, F409; stances: view_a_stronger, view_b_stronger, integrated
- Topic pair: a universal legal system /ə ˌjuːnɪˈvɜːsəl ˈliːɡəl ˈsɪstəm/ ≠ a common set of laws /ə ˈkɒmən set əv lɔːz/ — IPA cũ dùng ký hiệu eSpeak ɐ/ɛ, sai trọng âm universal/legal/system/set/of/laws; common set of laws có thể chỉ một số luật chung, yếu hơn single/universal system của đề.
  - [F365] view_a_stronger/body2/primary/b2s2: Sai hoà hợp: 'complex legal environments, which increases' — which chỉ danh từ số nhiều; sửa cấu trúc quan hệ và words.
  - [F366] view_a_stronger/body2/primary/b2s5: Minh họa EU cũ tự thừa nhận không có một bộ luật thống nhất nên chỉ minh họa coordination, không minh họa single global system; thay minh họa giả định khớp luận điểm và ghi rõ là giả định.
  - [F367] view_b_stronger/intro/-/intro2: Intro2 cũ thêm 'agreeing common standards' biến view_b thành integrated; words cue 'i firmly believe' không có trong câu. Giới hạn chuẩn chung thành nhượng bộ phụ.
  - [similar] view_b_stronger/body1/primary/b1s2: Similar F365: cùng câu sai hoà hợp which increases ở phía nhượng bộ.
  - [similar] integrated/body1/primary/b1s2: Similar F365: cùng câu sai hoà hợp.

## de56 — Government Funding for Postgraduate Research

- Task: extent agree/disagree: limited postgraduate research money, government support only for scientific research rather than less useful subjects
- Findings: F368, F369, F370, F410; stances: largely_agree, largely_disagree, completely_agree, completely_disagree
- Topic pair: research funding /rɪˈsɜːtʃ ˈfʌndɪŋ/ ≠ financial support for research /faɪˈnænʃəl səˈpɔːt fə rɪˈsɜːtʃ/ — IPA cũ sai trọng âm research/financial/support/for và ký hiệu eSpeak; financial support rộng hơn research funding (gồm hỗ trợ cá nhân/học bổng).
  - [F369] largely_agree/body2/primary/b2s3: Câu cũ đổi scientific research thành STEM (hẹp hơn) và khẳng định maximise social return quá mạnh; cue 'maximise social return on investment' không nguyên văn.
  - [F368] largely_disagree/intro/-/intro2: Thesis cũ chỉ khen nhân văn/khoa học xã hội, không bác bỏ only/exclusion của đề; conclusion lặp lại nguyên câu nên cũng chưa trả lời mệnh đề.
  - [similar] largely_disagree/conclusion/-/conclusion: Similar F368: conclusion lặp thesis cũ, chưa bác bỏ only.
  - [F370] completely_agree/intro/-/intro2: Điều kiện 'genuinely scarce' và 'private markets may underfund' là giới hạn mới so với đề; giữ nhưng đánh dấu rõ là điều kiện của stance, không trình bày như nội dung đề. Words bổ sung nguyên văn.

## de57 — International Organisations vs National Governments on Environmental Issues

- Task: agree/disagree: solving environmental problems should be responsibility of an international organisation rather than each national government
- Findings: F371, F372, F373, F411; stances: agree, disagree
- Topic pair: environmental protection /ɪnˌvaɪrənˈmentəl prəˈtekʃən/ ≠ safeguarding the environment /ˈseɪfɡɑːdɪŋ ði ɪnˈvaɪrənmənt/ — IPA cũ sai trọng âm environmental/protection/safeguarding và ký hiệu eSpeak; safeguarding nhấn biện pháp phòng ngừa, protection gồm cả chính sách/quản lý rộng hơn.
  - [F371] agree/intro/-/intro1: Intro1 cũ thêm primary và đổi an international organisation thành số nhiều, làm nhẹ phép thay thế rather than của đề.
  - [F373] agree/body1/primary/b1s4: Slot ghi Cân trọng lượng nhưng nội dung là cơ chế diễn đàn chung; words rỗng. Sửa chức năng/cue, giữ câu.
  - [F372] disagree/intro/-/intro2: Câu cũ dùng largely disagree (đề không hỏi extent) và it chỉ cooperation mơ hồ; sửa thành disagree rõ mệnh đề thay thế trách nhiệm.
  - [similar] disagree/body2/primary/b2s1: Similar F372: b2s1 cũng dùng largely disagree.

## de58 — Media Should Report More Positive News

- Task: extent agree/disagree: media should report more positive news stories
- Findings: F374, F375, F376, F412; stances: largely_agree, largely_disagree, completely_agree, completely_disagree
- Topic pair: positive news /ˈpɒzɪtɪv njuːz/ ≠ uplifting reports /ʌpˈlɪftɪŋ rɪˈpɔːts/ — IPA cũ sai trọng âm positive/uplifting/reports và ký hiệu eSpeak; uplifting (nâng đỡ cảm xúc) hẹp hơn positive (tích cực/tiến bộ/giải pháp).
  - [F375] largely_agree/intro/-/intro1: Intro1 cũ thu hẹp media thành broadcast và đổi more thành increase the proportion; khôi phục phạm vi đề.
  - [F374] largely_agree/intro/-/intro2: Thesis cũ lặp nguyên văn ở conclusion và thiếu điều kiện credible; thêm điều kiện tin cậy và mức largely rõ.
  - [F376] largely_disagree/body2/primary/b2s2: Câu cũ tự dựng positive-news quota (đề chỉ nói more) để phản bác; sửa thành đánh đổi nguồn lực khi ưu tiên giọng tích cực.
  - [similar] completely_disagree/body1/primary/b1s2: Similar F376: câu này đã tránh quota nhưng cue/idea cần tách; giữ câu, sửa cue nguyên văn.

## de59 — Learning About the Past Through Films vs Written Documents

- Task: extent agree/disagree: films/video recordings better than written documents for learning how people lived in the past
- Findings: F377, F378, F379, F380, F381, F413; stances: largely_agree, largely_disagree, completely_agree, completely_disagree
- Topic pair: historical records /hɪˈstɒrɪkəl ˈrekɔːdz/ ≠ accounts of the past /əˈkaʊnts əv ðə pɑːst/ — IPA cũ sai trọng âm historical/records/accounts, ký hiệu eSpeak ɐ và nguyên âm past; accounts chỉ lời kể, records gồm cả bản ghi hình/vật chứng.
  - [F378] largely_agree/body2/primary/b2s1: Luận điểm cũ chỉ nói accessible/emotionally engaging (hứng thú) chưa nối tiêu chí học cách con người sống; sửa nối trực tiếp đời sống quá khứ.
  - [F379] largely_agree/body2/primary/b2s3: Câu cũ gọi văn bản viết là dry (cảm tính) và chỉ nói hứng thú công chúng; cue không nguyên văn. Sửa cơ chế hình ảnh–âm thanh–tự sự nối hiểu đời sống.
  - [F380] largely_agree/body2/primary/b2s5: Minh họa cũ kết thúc bằng tra hồi ký để biết đời sống thật, tự phá phía largely_agree; sửa kết luận minh họa ở lại với điều phim cho thấy, hồi ký chỉ bổ sung.
  - [F377] largely_disagree/intro/-/intro2: Words cue 'i firmly believe' không có trong câu; giữ nguyên câu, sửa cue nguyên văn và idea.
  - [F381] completely_agree/intro/-/intro2: Phép so sánh cũ thêm alone (written documents alone) làm nhẹ phía đối lập; bỏ alone, giữ completely.

## de60 — Forcing Children to Learn a Foreign Language

- Task: agree/disagree: schools should not force children to learn a foreign language because some lack natural ability
- Findings: F382, F383, F384, F385, F414; stances: agree, disagree
- Topic pair: foreign language learning /ˈfɒrən ˈlæŋɡwɪdʒ ˈlɜːnɪŋ/ ≠ learning another language /ˈlɜːnɪŋ əˈnʌðə ˈlæŋɡwɪdʒ/ — IPA cũ sai nguyên âm foreign/language và ký hiệu eSpeak ɐ; another language rộng hơn foreign language (có thể là ngôn ngữ trong nước).
  - [F382] agree/intro/-/intro1: Intro1 cũ đổi natural ability thành find it especially difficult, làm mất lý do năng khiếu của mệnh đề.
  - [F383] agree/intro/-/intro2: Thesis cũ thêm lý do thiếu hỗ trợ phân hoá ngoài năng khiếu và words rỗng; giữ lý do phụ nhưng đánh dấu thứ tự và bổ sung cue, nối điều kiện chọn sau nền tảng chung ở conclusion.
  - [F384] disagree/intro/-/intro2: Câu cũ dùng largely disagree (đề agree/disagree thuần) và cue 'provides essential/natural aptitude' không nguyên văn; sửa mức và cue.
  - [F385] disagree/body2/g7_11_alt/b2s3_alt: Câu alternative về cơ hội nghề nghiệp lạc chuỗi thích ứng nhu cầu/mục tiêu thực tế của primary và khẳng định multilingualism highly valued quá chung; sửa nối lợi ích nghề nghiệp có điều kiện mức đạt được.

## Ghi nhận / giới hạn

- de53: tab1/tab2/tab4 và thesis intro2 lấy từ pilot đã duyệt; F361 (thiếu stance completely agree/disagree) là quyết định sản phẩm — không tự thêm stance.
- de50: không có finding topic-card; topic pair giữ IPA cũ đã đúng, chỉ ghi điều kiện printed ≠ physical.
- Một số stance không có route primary ở một body (de52 completely_disagree body2, de56 completely_disagree body2, de57 agree body2, de58 completely_* body2, de59 completely_disagree body2, de60 agree body2): tab4 ghi rõ route thay thế đã đọc.
- de55 view_a b2s3 harmonising yếu hơn single system ở b2s1: ghi trong tab4, cần quyết định khi áp dụng (giữ như bước chuyển hay đổi unified rules) — ngoài findings nên không tự sửa.
- Validate: 15 đề đúng thứ tự, 12 vocab/đề, 2 paraphrase/đề, stance khớp dữ liệu gốc, mọi words cue nguyên văn trong en, idea ≠ vi, IPA không chứa ɐ/ɛ, mọi vocab có URL Cambridge, mọi patch path tồn tại trong 2025.json, findings coverage khớp resolution-draft.csv (62/62).
- 9 mục in_sentence xuất hiện ở dạng biến thể hình thái trong câu mẫu (subsidising, held back, electronic books, displacing, harmonising, human-rights, multinational companies, hold governments accountable) — như pilot, ghi nhận thay vì đổi nhãn expansion.
- Chưa chạy check.js/preview UI vì fragment chưa áp vào dữ liệu shared; kiểm tra UI thuộc bước áp dụng sau duyệt.
