# Language Lab fix batch B — 2025 de16–de30

15 đề, 29 stance, 180 mục tab2 (12/đề: 152 `in_sentence`, 28 `expansion`),
149 slot patches, phủ 117/117 findings trong phạm vi (P0×2 de21; 15 topic-pair
qua tab2; 102 finding tại slot đều có patch tại đúng key, cộng patch cho các
occurrence tương tự ở stance/route khác). Schema pilot: tab1 (2 paraphrase
EN/VI + note giữ phạm vi, analysis, pitfalls), tab2 (IPA BrE, POS, VI,
near-synonym + điều kiện thay thế, ví dụ song ngữ, URL Cambridge từng mục),
`slot_patches` (key chuẩn `2025/deX/stance/section/route/slot`, giữ nguyên ID,
`en/vi/idea/words/title/structure` + `finding_ids` + `reasons`),
`tab4_argument_chains` theo stance (chuỗi primary route intro→body1→body2→
conclusion, relation + linker/reference + note; route thay thế ghi quan hệ
cùng chức năng luận điểm chính). Không sửa file shared nào.

## Sửa chính theo đề

- **de16** (8 findings, 12 patches): intro1 khôi phục bối cảnh after leaving
  school/before university + `more useful` ở cả 4 stance; completely_disagree
  nay khẳng định travel **generally more useful** (intro2/body1/conclusion),
  largely_disagree giữ ngang nhau nói chung — phân biệt mức độ; câu
  financial independence→mature decisions thay bằng cơ chế budget a regular
  income ở mọi occurrence. Topic pair: work experience /wɜːk ɪkˈspɪəriəns/,
  alt practical workplace experience hẹp hơn.
- **de17** (14, 21): intro1 bỏ private/responsible/operate/widely argued;
  phe đồng ý dùng **provide** nhất quán (intro2, body topic mọi route,
  conclusion), largely_agree có điều kiện quy mô; largely_disagree phân biệt
  với completely (không kỳ vọng cung cấp, hoan nghênh hỗ trợ tự nguyện);
  `enhance CSR`→`demonstrate CSR` mọi occurrence; VI publicly planned =
  cơ quan công quyền quy hoạch; ví dụ strawman "requiring a small shop"
  viết lại thành kỳ vọng chung. Topic pair: sports facilities
  /spɔːts fəˈsɪlətiz/, alt sports and social amenities (amenities rộng hơn;
  places to exercise bị loại).
- **de18** (24, 24): intro1 khôi phục `no longer necessary` + `just as
  effectively`; largely_agree body2 chứng minh effectiveness bằng assessed
  work + teacher feedback (không chỉ access/pace), concession ở phe disagree
  ghi rõ access alone does not guarantee; largely_disagree = trường cần cho
  đa số, thay được một phần; completely_disagree body2 riêng với
  safeguarding/socialisation/supervised routines; online tutor ghi rõ là
  guided online schooling. Topic pair: online learning /ˈɒnlaɪn ˈlɜːnɪŋ/,
  alt internet-based education rộng hơn.
- **de19** (4, 6): agree thành khẳng định chung generally better suited
  (intro2/body2/conclusion bỏ equally-or-more và điều kiện rapid-change),
  words cue intro2 sửa nguyên văn; tested judgement có setup từ accumulated
  experience. Topic pair: older leaders (senior ≠ top decision makers).
- **de20** (13, 15): intro1 restatement trực tiếp bỏ template debate;
  largely_disagree định nghĩa intelligence = cognitive ability, chọn một
  mức "matter more" xuyên intro/body mọi route/conclusion; loyalty claim
  hedge, customer-loyalty leap thay bằng adaptation/decision quality.
  Topic pair: leadership qualities, alt qualities of a leader (bỏ effective).
- **de21** (6 gồm P0×2, 5): bỏ verdict largely positive/outweigh ở intro2,
  body2 topic cả hai route và conclusion; intro1 giữ increasingly long
  hours. Topic pair: extended opening hours /ɪkˈstendɪd ˈəʊpənɪŋ aʊəz/,
  longer trading hours chỉ bán lẻ.
- **de22** (11, 16): intro1 khôi phục all lawbreakers + better alternatives;
  view_a = prison mặc định kể cả nhiều repeat non-violent, alternatives chỉ
  minor first-time; view_b = alternatives mặc định cho đa số, prison ngoại
  lệ hẹp serious violent threat; integrated giữ chia theo mức độ — ba
  stance khác nhau thật ở intro/body/conclusion; minh họa tautology thay
  bằng nạn nhân hồi phục an toàn. Topic pair: alternatives to prison
  /ɔːlˈtɜːnətɪvz tə ˈprɪzn/, non-custodial penalties là tập con pháp lý.
- **de23** (5, 6): intro1 khôi phục many/choosing/first child; housing
  deposit = tiền đặt cọc mua nhà; body2 cả hai route có disadvantage
  (fertility/pregnancy risks) + weighing có điều kiện không trì hoãn quá mức.
  Topic pair: delay parenthood /dɪˈleɪ ˈpeərənhʊd/, alt postpone having a
  first child (giữ first).
- **de24** (5, 6): intro1 surgery không procedures; intro2 forecast
  appearance pressure đủ rộng (social media/celebrity/marketing, đỡ cả route
  professional rewards), VI bỏ "tuy nhiên"; conclusion khôi phục largely
  negative. Topic pair: cosmetic surgery /kɒzˈmetɪk ˈsɜːdʒəri/, aesthetic
  surgery trang trọng/rộng hơn.
- **de25** (4, 4): intro1 khôi phục people/places; intro2+conclusion causes
  khớp body (labour-market demand + social expectations), largely +
  mental health; route distinct body2 bổ sung mental-health harm bên cạnh
  inequality. Topic pair: university admission /ˌjuːnɪˈvɜːsəti ədˈmɪʃn/,
  entry to university là kết quả, không phải quá trình.
- **de26** (4, 7): intro1 many countries, bỏ intensifiers; intro2 forecast
  habitat destruction + climate pressures; body2 mọi route có climate/plant
  measure (reduce emissions, conservation cho cả animal/plant, native plant
  communities), distinct body1 thêm climate; conclusion measures cụ thể.
  Topic pair: declining biodiversity /dɪˈklaɪnɪŋ ˌbaɪəʊdaɪˈvɜːsəti/ (quá
  trình) ≠ loss (kết quả).
- **de27** (4, 5): intro1 giữ đủ ba câu hỏi; intro2/conclusion forecast cả
  attention + commercial incentives; minh họa vòng tròn thay bằng độ phủ
  cụ thể. Topic pair: negative news /ˈneɡətɪv njuːz/, alt unfavourable news
  coverage.
- **de28** (5, 8): intro1 khôi phục long periods; intro2/conclusion forecast
  employment + personal priorities; personal priorities được phát triển ở cả
  primary (b1s3) và distinct route; câu hệ quả trong body causes thay bằng
  cơ chế housing costs/schooling (title Cơ chế). Topic pair: time away from
  family /taɪm əˈweɪ frəm ˈfæməli/ (relatives ≠ family).
- **de29** (6, 7): intro1 committing more crimes; intro2 causes khớp body
  (weak adult guidance + peer influence, bỏ media không phát triển);
  punishment qualified: rehabilitation cho đa số, custody ngoại lệ serious
  offences/public protection ở intro/body2 mọi route/conclusion. Topic pair:
  youth crime /juːθ kraɪm/ = tội phạm ở người trẻ, juvenile offending hẹp
  pháp lý.
- **de30** (4, 7): intro1 tend/often + words cues; intro/body2/conclusion
  nhất quán thách thức restrictive stereotypes (không thách thức lựa chọn
  tự do); cơ chế nối trực tiếp arts/science subject guidance. Topic pair:
  subject choices /ˈsʌbdʒekt ˈtʃɔɪsɪz/, alt choice of subjects (preferences
  ≠ choices).

## Validate (tự động, trên batch-B.json đối chiếu 2025.json + findings)

- 15/15 đề de16–de30; mỗi đề 2 paraphrase, analysis + pitfalls không rỗng;
  12/12 vocab mỗi đề, đủ term/IPA/POS/VI/near-synonym/điều kiện/ví dụ song
  ngữ/URL Cambridge; ví dụ chứa term nguyên văn; IPA không chứa ɐ/ɛ.
- 149/149 patch: ID tồn tại trong dữ liệu gốc, `original_en` khớp bản gốc,
  đủ en/vi/idea/words/title/structure, `idea` ≠ `vi`, mọi `words` cue
  nguyên văn trong `en` đã vá, không patch nào trùng en/vi gốc.
- Findings: 117/117 phủ (15 topic-pair qua tab2 mục đầu + điều kiện;
  102/102 finding tại slot có patch tại đúng stance/section/route/slot).
- Tab4: 29/29 stance có chuỗi; số steps = sequence−1, mọi from/to thuộc
  sequence; de21 không còn outweigh/largely positive trong patch.

## Giới hạn còn lại

- Đây là **slot patches**, không phải viết lại toàn bộ primary route như
  pilot: slot không có finding/tương tự giữ nguyên dữ liệu gốc (kể cả
  `idea` trùng `vi` và words cue yếu ở các slot đó) — xử lý khi áp overlay
  toàn corpus, không lấp filler ở batch này.
- Tab4 chuỗi đầy đủ theo primary route; route thay thế ghi quan hệ ở mức
  luận điểm chính (cùng chức năng), chưa phân tích từng mắt xích nội bộ của
  route thay thế.
- IPA tra theo quy ước BrE Cambridge và ghi URL nguồn từng mục; chưa nghe
  audio đối chiếu. Chưa merge/deploy, chưa sửa file shared.
