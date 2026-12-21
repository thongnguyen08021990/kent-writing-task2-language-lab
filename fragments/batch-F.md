# Language Lab fix batch F — 2025 de76–de90

15 đề, 36 stance, 180 mục tab2 (12/đề), 107 slot patches, phủ 41/41 findings trong resolution-draft.csv (gồm P0 de80 view_a).
Schema pilot: tab1 (2 paraphrase + analysis + pitfalls), tab2 (IPA BrE, POS, VI, near-synonym + điều kiện, ví dụ song ngữ, in_sentence/expansion, URL Cambridge), slot_patches (en/vi/idea/words/title/structure + route + finding_ids + reason), tab4 theo stance. Không sửa file shared.

## de76 — Methods Businesses Use to Increase Sales
- Task: two-part question: methods + most effective (phải chọn một cách hiệu quả nhất, có điều kiện)
- Findings: 451, 500, 501
- Topic pair: sales strategies /ˈseɪlz ˈstrætədʒiz/ ≠ methods of increasing sales /ˈmeθədz əv ɪnˈkriːsɪŋ seɪlz/ — IPA gốc sai trọng âm/âm: strategies /ˈstratədʒiz/ → /ˈstrætədʒiz/; methods /ˈmɛθədz/ → /ˈmeθədz/, increasing stress /ɪŋkrˈiːsɪŋ/ → /ɪnˈkriːsɪŋ/.
- default: patches [intro1(-), intro2(-), b1s2(primary), b2s3(primary), b2s4(primary), b2g7_n20_de76_default_body2_relevance_match_5(g7_n20_de76_relevance_match), b2g7_n20_de76_default_body2_measurable_refinement_5(g7_n20_de76_measurable_refinement)]; tab4 7 mắt xích

## de77 — Can Only Government Solve Housing Shortage?
- Task: agree/disagree với mệnh đề tuyệt đối 'only government action can solve'
- Findings: 452, 502, 503
- Topic pair: housing shortage /ˈhaʊzɪŋ ˈʃɔːtɪdʒ/ ≠ a lack of available homes /ə læk əv əˈveɪləbəl həʊmz/ — IPA gốc dùng ɐ/ˈlak (eSpeak) → BrE /ə/, /læk/; housing shortage giữ /ˈhaʊzɪŋ ˈʃɔːtɪdʒ/.
- largely_agree: patches [intro1(-), intro2(-), b1s3(primary)]; tab4 6 mắt xích
- largely_disagree: patches [intro1(-), intro2(-), conclusion(-)]; tab4 5 mắt xích
- completely_disagree: patches [intro1(-), b2g7_n19_de77_completely_disagree_b2_77_cooperative_s4(g7_n19_77_cooperative), b2g7_n19_de77_completely_disagree_b2_77_cooperative_s5(g7_n19_77_cooperative)]; tab4 6 mắt xích

## de78 — Mobile Phones and Face-to-Face Communication
- Task: agree/disagree: xu hướng dùng điện thoại/máy tính → mất khả năng giao tiếp trực tiếp
- Findings: 453, 504, 505
- Topic pair: face-to-face communication /ˌfeɪs tə ˈfeɪs kəˌmjuːnɪˈkeɪʃən/ ≠ in-person interaction /ˌɪn ˈpɜːsən ˌɪntərˈækʃən/ — IPA gốc thiếu trọng âm phụ và sai nguyên âm: face-to-face /ˈfeɪstəfˈeɪs/ → /ˌfeɪs tə ˈfeɪs/, communication /kəmjˌuːnɪkˈeɪʃən/ → /kəˌmjuːnɪˈkeɪʃən/, interaction /ɪntərˈakʃən/ → /ˌɪntərˈækʃən/.
- largely_agree: patches [intro1(-), b2s3(primary)]; tab4 5 mắt xích
- largely_disagree: patches [intro1(-), intro2(-), b2s3(primary)]; tab4 5 mắt xích
- completely_disagree: patches [intro1(-), b1s5(primary), b2s3(g7_n29_de78_completely_disagree_body2_primary)]; tab4 5 mắt xích

## de79 — Cars vs Bicycles in Modern Cities
- Task: two-part question: why (hai xu hướng ngược nhau) + which development is better
- Findings: 506
- Topic pair: urban cycling /ˈɜːbən ˈsaɪklɪŋ/ ≠ cycling in cities /ˈsaɪklɪŋ ɪn ˈsɪtiz/ — Không có finding topic-pair riêng; vẫn chuẩn hoá IPA: urban /ˈɜːbən/ đúng, cycling in cities giữ trọng âm chính ở cycling/cities.
- default: patches [intro1(-), intro2(-), b1s1(primary), b2s1(primary)]; tab4 6 mắt xích

## de80 — Fresh Water: Right to Use vs Government Control
- Task: discuss both views + own opinion: quyền dùng nước tuỳ ý vs chính phủ kiểm soát nghiêm
- Findings: 454, 507, 508, 509
- Topic pair: fresh water /freʃ ˈwɔːtə/ ≠ freshwater /ˈwɔːtə juːs/ — IPA gốc: consumption /kənsˈʌmpʃən/ → /kənˈsʌmpʃən/; use danh từ /juːs/ (không phải /juːz/ động từ); water consumption ≠ water use về sắc thái lượng dùng.
- view_a_stronger: patches [intro1(-), intro2(-), conclusion(-), b2s2(primary), b2s3(primary), b2s4(primary)]; tab4 5 mắt xích
- view_b_stronger: patches [intro1(-), b2s4(primary)]; tab4 5 mắt xích
- integrated: patches [intro1(-), b2s4(primary)]; tab4 5 mắt xích

## de81 — Subsidise Healthy Food vs Tax Unhealthy Food
- Task: discuss both views + own opinion: trợ cấp trái cây/rau vs đánh thuế thực phẩm không lành mạnh
- Findings: 455, 510, 511, 512
- Topic pair: food subsidies /fuːd ˈsʌbsədiz/ ≠ financial support for food purchases /faɪˈnænʃəl səˈpɔːt fə fuːd ˈpɜːtʃəsɪz/ — IPA gốc sai: subsidies /ˈsʌbsɪdiz/ → /ˈsʌbsədiz/; financial /faɪnˈanʃəl/ → /faɪˈnænʃəl/, support /səpˈɔːt/ → /səˈpɔːt/, purchases /ˈpɜːtʃɪsɪz/ → /ˈpɜːtʃəsɪz/; near-synonym chỉ là một dạng trợ cấp.
- view_a_stronger: patches [intro1(-), b1s3(primary), b1g7_n27_de81_view_a_stronger_body1_alt_s5(g7_n27_de81_view_a_stronger_body1_alternative)]; tab4 5 mắt xích
- view_b_stronger: patches [intro1(-), b2s3(primary), b1g7_n27_de81_view_b_stronger_body1_alt_s5(g7_n27_de81_view_b_stronger_body1_alternative)]; tab4 5 mắt xích
- integrated: patches [intro1(-), b1g7_n30_de81_integrated_body1_alternative_s5(g7_n30_de81_integrated_body1_alternative)]; tab4 5 mắt xích

## de82 — Teaching Recycling at School or at Home
- Task: discuss both opinions + own opinion: dạy tái chế/tránh rác ở trường vs ở nhà
- Findings: 456, 513, 514
- Topic pair: recycling habits /ˌriːˈsaɪklɪŋ ˈhæbɪts/ ≠ routine recycling practices /ruːˈtiːn ˌriːˈsaɪklɪŋ ˈpræktɪsɪz/ — IPA gốc: recycling /rɪsˈaɪklɪŋ/ → /ˌriːˈsaɪklɪŋ/, habits /ˈhabɪts/ → /ˈhæbɪts/, routine /ruːtˈiːn/ → /ruːˈtiːn/, practices /ˈpraktɪsɪz/ → /ˈpræktɪsɪz/.
- view_a_stronger: patches [intro1(-), intro2(-), b2s5(primary)]; tab4 5 mắt xích
- view_b_stronger: patches [intro1(-), b2s5(primary)]; tab4 5 mắt xích
- integrated: patches [intro1(-), b2s5(primary)]; tab4 5 mắt xích

## de83 — Are People Really Unaffected by Advertisements?
- Task: agree/disagree: thấy quảng cáo vui/khó chịu nhưng không bị ảnh hưởng khi mua
- Findings: 457, 515, 516
- Topic pair: consumer behaviour /kənˈsjuːmə bɪˈheɪvjə/ ≠ buying patterns /ˈbaɪɪŋ ˈpætənz/ — IPA gốc sai trọng âm consumer /kənsˈuːmə/ → /kənˈsjuːmə/ (BrE có /j/), behaviour /bɪhˈeɪvjə/ → /bɪˈheɪvjə/, patterns /ˈpatənz/ → /ˈpætənz/.
- largely_agree: patches [intro1(-), b2s2(primary), b1s3(primary)]; tab4 5 mắt xích
- largely_disagree: patches [intro1(-), intro2(-), b2s3(primary)]; tab4 5 mắt xích
- completely_disagree: patches [intro1(-)]; tab4 5 mắt xích

## de84 — Financial Literacy in Schools
- Task: agree/disagree: trường nên dạy mọi học sinh quản lý tài chính cá nhân (budgeting, saving)
- Findings: 458, 517, 518
- Topic pair: financial literacy /faɪˈnænʃəl ˈlɪtərəsi/ ≠ money management skills /ˈmʌni ˈmænɪdʒmənt skɪlz/ — IPA gốc: financial /faɪnˈanʃəl/ → /faɪˈnænʃəl/, literacy /ˈlɪtərəsi/ đúng; management /ˈmanɪdʒmənt/ → /ˈmænɪdʒmənt/; literacy ≠ skills.
- largely_agree: patches [intro1(-), intro2(-), b2s1(primary)]; tab4 5 mắt xích
- largely_disagree: patches [intro1(-)]; tab4 5 mắt xích
- completely_agree: patches [intro1(-), b1s1(primary), b1s5(primary)]; tab4 5 mắt xích

## de85 — Adult Illiteracy: Disadvantages and Government Solutions
- Task: two-part question: disadvantages + what governments can do (không hỏi agree/disagree)
- Findings: 459, 519
- Topic pair: adult illiteracy /ˈædʌlt ɪˈlɪtərəsi/ ≠ inability to read and write in adulthood /ɪnəˈbɪləti tə riːd ənd raɪt ɪn ˈædʌlthʊd/ — IPA gốc: adult /ˈadʌlt/ → /ˈædʌlt/, illiteracy /ɪlˈɪtərəsi/ → /ɪˈlɪtərəsi/, inability /ɪnɐbˈɪləti/ → /ɪnəˈbɪləti/, adulthood /ɐdˈʌlthʊd/ → /ˈædʌlthʊd/; cụm gần nghĩa là định nghĩa dài, không thay trực tiếp.
- default: patches [intro2(-), b1s1(primary), b1s4(primary), b2s3(primary)]; tab4 6 mắt xích

## de86 — Should Governments Pay Full University Course Fees?
- Task: agree/disagree: chính phủ trả toàn bộ học phí đại học cho sinh viên
- Findings: 520
- Topic pair: tuition fees /tjuˈɪʃən fiːz/ ≠ course fees /kɔːs fiːz/ — Không có finding topic-pair riêng; chuẩn hoá: tuition /tjuːˈɪʃən/ → /tjuˈɪʃən/ (nguyên âm đầu ngắn trong BrE chuẩn), fees /fiːz/ đúng; course fees không hoàn toàn đồng nghĩa tuition fees.
- largely_agree: patches [intro1(-), b2s5(primary)]; tab4 5 mắt xích
- largely_disagree: patches [intro1(-), b1s5(primary), b2s5(primary)]; tab4 5 mắt xích
- completely_agree: patches [intro1(-), b2b2_de86_2025_sector_skills_illustration(workforce_skills_illustration_2025)]; tab4 5 mắt xích
- completely_disagree: patches [intro1(-), b2g7_n18_de86_completely_disagree_b2_86_budget1_s5(g7_n18_86_budget1), b2s2(g7_n18_86_budget1)]; tab4 5 mắt xích

## de87 — Remote Working: Advantages and Disadvantages
- Task: outweigh: lợi ích làm việc tại nhà thay vì tới nơi làm mỗi ngày có lớn hơn bất lợi không
- Findings: 460, 521
- Topic pair: remote work /rɪˈməʊt wɜːk/ ≠ working from home /ˈwɜːkɪŋ əˈweɪ frəm ði ˈɒfɪs/ — IPA gốc: remote /rɪmˈəʊt/ → /rɪˈməʊt/; working away from the office /wɜːkɪŋ ɐwˈeɪ frʌmðɪ ˈɒfɪs/ → /ˈwɜːkɪŋ əˈweɪ frəm ði ˈɒfɪs/; remote work rộng hơn working from home.
- default: patches [intro1(-), intro2(-)]; tab4 6 mắt xích

## de88 — Will Classroom Teaching Disappear by 2050?
- Task: agree/disagree với dự đoán: dạy trực tiếp truyền thống biến mất vào 2050
- Findings: 461, 522, 523
- Topic pair: classroom teaching /ˈklɑːsruːm ˈtiːtʃɪŋ/ ≠ in-person instruction /ˌɪn ˈpɜːsən ɪnˈstrʌkʃən/ — IPA gốc: classroom /ˈklasruːm/ → /ˈklɑːsruːm/; in-person /ɪnpˈɜːsən/ → /ˌɪn ˈpɜːsən/, instruction /ɪnstrˈʌkʃən/ → /ɪnˈstrʌkʃən/.
- largely_agree: patches [intro1(-), intro2(-), conclusion(-), b1s5(primary)]; tab4 5 mắt xích
- largely_disagree: patches [intro1(-), intro2(-), b1s5(primary)]; tab4 5 mắt xích
- completely_disagree: patches [intro1(-), b1s5(primary)]; tab4 5 mắt xích

## de89 — Public Transport vs Building More Roads
- Task: discuss both views + own opinion: chi nhiều hơn cho giao thông công cộng vs xây thêm đường để giảm ùn tắc
- Findings: 462, 524, 525
- Topic pair: public transport /ˈpʌblɪk ˈtrænspɔːt/ ≠ mass transit /ˈbɪldɪŋ njuː rəʊdz/ — IPA gốc: road /ˈrəʊd/ đúng, construction /kənstrˈʌkʃən/ → /kənˈstrʌkʃən/; building new roads chỉ đường mới, hẹp hơn road construction; topic pair cũng lệch trọng tâm đề (public transport là view A).
- view_a_stronger: patches [intro1(-), b2s5(primary)]; tab4 5 mắt xích
- view_b_stronger: patches [intro1(-), intro2(-), conclusion(-), b2s1(primary), b2s5(primary)]; tab4 5 mắt xích
- integrated: patches [intro1(-), b2s5(primary)]; tab4 5 mắt xích

## de90 — Do Advantages of Private Healthcare Outweigh Disadvantages?
- Task: outweigh: lợi ích y tế tư nhân (công ty vì lợi nhuận) có lớn hơn bất lợi không, trong bối cảnh sức khoẻ rất quan trọng
- Findings: 463, 526, 527
- Topic pair: private healthcare /ˈpraɪvət ˈhelθkeə/ ≠ privately provided medical care /ˈpraɪvətli prəˈvaɪdɪd ˈmedɪkəl keə/ — IPA gốc: private /ˈpraɪvət/ đúng, healthcare /ˈhɛlθkeə/ → /ˈhelθkeə/ (BrE /e/); privately provided medical care là diễn giải dài, không phải cụm thay thế gọn.
- default: patches [intro1(-), b1s1(primary), b1s3(primary), b1s4(primary), b2s3(primary), conclusion(-)]; tab4 6 mắt xích

## Validate
- JSON parse OK; 15/15 đề; tab2 đúng 12/đề; mọi example chứa term; mọi words cue nguyên văn trong en của patch; idea ≠ vi; slot/route tồn tại trong 2025.json; tab4 ≥5 mắt xích/stance; findings phủ đủ theo resolution-draft.csv.
- Chưa kiểm: render UI, alternative routes ngoài các route findings nêu (chỉ vá slot alternative bị finding/similar chạm), audio phát âm.
