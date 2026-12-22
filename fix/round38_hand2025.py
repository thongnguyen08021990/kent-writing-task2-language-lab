#!/usr/bin/env python3
"""Round 38 HAND-EDIT fixer — source 2025 only (2025.json), base 80354c4.

Owner order: rules ONLY scan candidates; every final string below was
hand-written per record (EN/VI/idea/words/structure/route label). No
text generation: literal exact replacements keyed by prompt + path
filter + exact old EN; hand-written cue pairs applied only where the
new cue is a verbatim word-boundary substring of that record's EN.
Idempotent: second run reports zero changes. No commit/push/overlay/JS.

Round32 readers (stance2025 A, alt+guided E):
- A BLOCKING de64 integrated: one-criterion need-only ranking collapsed
  into view_b_stronger. Rewritten as a genuine two-fund integration:
  protected domestic share for continuing local services + separate
  cross-border emergency fund released by severity of threat to life
  (intro2, body2 synthesis in both routes, conclusion, route labels).
  Body1/body2 view blocks retained as the two views discussed.
- A BLOCKING de83 largely_agree: proposition redefined (advertisements
  -> emotional reaction) and body1 concession (familiarity -> choosing)
  swallowed the stance. Rewritten to largely agree with the original
  proposition (people are not influenced by advertisements when making
  purchasing decisions): intro2, body1 all three routes (bounded
  concession: recognition/shortlist, not final purchase), body2 alt
  concession slots, conclusion, body1 route labels.
- E BLOCKING 2025: de39 cue "preparation universal" ->
  "makes preparation universal"; de53 cue "depend for their
  livelihoods" -> "resources on which poor communities depend for
  their livelihoods" (all 6 copies); de61 structure give [slot] to
  complete -> give someone [slot] to complete (both copies, largely
  agree + largely disagree); de99 cue "take responsibility for
  everyday" -> "take responsibility for everyday decisions" (3 copies).
- A minors source-owned fixed: de78 depends-on benefit, de33 useless
  -> not useful in preparing, de37 tautological topic sentences,
  de94 depends-on allocation + health per pound, de39 shared education
  conclusion, de1 as-a-subject scope (intro2 + body2 topic), de65 VI
  none-depend-solely, de76 e-commerce/social conflation, de55 human
  rights in mechanism, de61 unmarked final example, de77 largely vs
  completely degree (government-led vs several contributors), de13
  redundant conclusion sentences + concession-heavy largely body1,
  de35 genuinely responsible intro1, de91 commercial example +
  displaced commercial activity in body2.
  Skipped (overlay-owned, integrator note): de106 Tab1, de50 position,
  de54 position, de99 Tab1. de91 position summary also overlay.
- E minors sampled 2025 routes hand-completed: de109 duplicate subset
  cue, de54 generic cues, de40 generic cue + recycling VI, de52
  generic cues + route label, de104 generic cues, de86 generic cues +
  because/khi VI, de98 coordinated-object cue + possessive structure,
  de114 truncated/generic cues.

Corpus scans (scratch ~/workspace/.r38h25/scan-*.txt), hand-read:
- Integrated one-dimensional ranking: all 26 integrated stances
  (intro2/synthesis/conclusion vs both stronger conclusions) read.
  Only de64 true; rest classify/bound/combine (e.g. de22 sanction by
  seriousness with different instruments, de67 basic protection +
  concentrated funds, de43 density by place type).
- Largely/completely proposition redefinition: intro2+conclusion of
  every agree/disagree stance (440 lines) read against the question.
  Only de83 true blocking. Two-clause prompts handled explicitly
  (de53, de65, de93) and largely qualifiers with supporting bodies
  (de18, de61, de69, de95 narrow-sense labelled, de104 on-their-own)
  are degree distinctions, not redefinitions; left unchanged.
- Cue noun+adjective fragment (make/keep/leave + cue scan 85,
  noun+adj-ending scan 69): true fragments hand-completed with the
  governing verb: de13 cultural memory, de30 subject choices fairer,
  de39 preparation universal, de43 journeys shorter, de44 institutions
  intact, de48 healthier choices/nutritious options, de53 unit of
  output cleaner, de59 settings visible + social interaction visible,
  de81 healthier choices practical, de82 recycling knowledge
  consistent, de108 compromise possible + coordinated action essential.
  Rest complete NPs / predicative adjectives / complete patterns.
- Cue missing mandatory complement: depend-for scan 6 (all de53,
  fixed), responsibility-for scan 9 (de99 x3 true, rest complete),
  cue-ends-preposition 0, adjective-head-cut scan 7 (de99 x3 true),
  adj-suffix head-cut 85 hand-read (no further true head cuts).
- Structure placeholder merging indirect+direct object: ditransitive
  narrow scan 43 + verb-[slot]-to scan 17 + verb-adj-[slot] scan 79
  hand-read. True merges: de61 x2 (blocking), de8 give children time
  x2, de38 gives young people time x1 — all fixed to retain the
  indirect object literally and slot only the direct object.
  Head+complement merge scan 25 + head-deleted scan 174: heads are
  slotted or retained with complement intact; no true merge.
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "2025.json"

# (prompt, path_contains_or_None, exact old EN, {field: hand-written new})
EDITS = [
 # ===== A BLOCKING de64 integrated: two-fund integration =====
 ("de64", "integrated/intro/intro2",
  "Charitable aid should be allocated by one criterion: how great and urgent the need is, wherever the people in need live; nationality should not decide who is helped first.",
  {"en": "Charities should divide their work by type of need: a protected share should fund continuing local services at home, while a separate emergency fund should cross borders whenever a crisis threatens life and local resources cannot cope.",
   "vi": "Tổ chức từ thiện nên phân chia công việc theo loại nhu cầu: một phần dự trữ được bảo vệ nên tài trợ các dịch vụ địa phương thường xuyên trong nước, trong khi một quỹ khẩn cấp riêng nên vượt biên giới mỗi khi khủng hoảng đe dọa tính mạng và nguồn lực địa phương không thể ứng phó.",
   "idea": "Lập trường tích hợp: phần dự trữ trong nước cho dịch vụ thường xuyên; quỹ khẩn cấp riêng xuyên biên giới khi khủng hoảng đe dọa tính mạng",
   "words": ["protected share", "separate emergency fund should cross borders"],
   "structure": "Charities should divide their work by [nội dung] of need: a protected share should fund continuing local [nội dung] at home, while a separate emergency fund should cross borders whenever a crisis threatens [nội dung] and local resources cannot cope."}),
 ("de64", "integrated/body2",
  "The same rule applies at home and abroad: urgent domestic need competes on severity and urgency alone, with no home-first reserve and no withholding of life-saving help from a more severe crisis abroad solely because its victims live elsewhere.",
  {"en": "The two funds follow different rules: the domestic reserve is not raided for ordinary overseas projects, however worthy, but the emergency fund is released by severity of threat to life, so a famine or flood abroad can claim it ahead of non-urgent spending at home.",
   "vi": "Hai quỹ tuân theo hai nguyên tắc khác nhau: phần dự trữ trong nước không bị rút cho các dự án thường xuyên ở nước ngoài, dù xứng đáng đến đâu, nhưng quỹ khẩn cấp được giải ngân theo mức đe dọa tính mạng, nên nạn đói hay lũ lụt ở nước ngoài có thể được ưu tiên hơn chi tiêu không cấp bách trong nước.",
   "idea": "Tích hợp hai quỹ: dự trữ trong nước không rút cho dự án thường xuyên nước ngoài; quỹ khẩn cấp theo mức đe dọa tính mạng",
   "words": ["domestic reserve is not raided",
             "emergency fund is released by severity of threat to life"],
   # Integrator structure-collapse fix folded in: spending
   # retained, ordinary/non-urgent masked instead.
   "structure": "The two funds follow different rules: the domestic reserve is not raided for [nội dung] overseas projects, however worthy, but the emergency fund is released by severity of threat to life, so a famine or flood abroad can claim it ahead of [nội dung] spending at home."}),
 ("de64", "integrated/conclusion",
  "Charitable resources should therefore go first to people whose need is most severe and urgent, regardless of where they live, because that single criterion, applied at home and abroad alike, is what makes aid charitable.",
  {"en": "Charitable aid should therefore be split, not ranked on one scale: continuing local services deserve a protected domestic share, while life-threatening emergencies should draw on a cross-border fund allocated by severity, wherever they occur.",
   "vi": "Vì vậy, viện trợ từ thiện nên được phân chia, không xếp hạng trên một thang duy nhất: dịch vụ địa phương thường xuyên xứng đáng có phần dự trữ trong nước được bảo vệ, trong khi tình trạng khẩn cấp đe dọa tính mạng nên dùng quỹ xuyên biên giới phân bổ theo mức nghiêm trọng, dù xảy ra ở đâu.",
   "idea": "Kết luận tích hợp: phân chia viện trợ, không xếp hạng một thang; dự trữ trong nước cho dịch vụ thường xuyên, quỹ xuyên biên giới cho khẩn cấp đe dọa tính mạng",
   "words": ["split, not ranked on one scale", "protected domestic share",
             "cross-border fund allocated by severity"],
   "structure": "Charitable aid should therefore be split, not ranked on one scale: continuing local [nội dung] deserve a protected domestic share, while life-threatening [nội dung] should draw on a cross-border fund allocated by severity, wherever they occur."}),
 # ===== A BLOCKING de83 largely_agree: original proposition =====
 ("de83", "largely_agree/intro/intro2",
  "While I acknowledge that advertising can make brands more memorable, I largely agree that finding an advertisement amusing or annoying does not in itself influence what people buy.",
  {"en": "While advertising can make a brand easier to notice, I largely agree that people are not influenced by advertisements when making purchasing decisions, because for most purchases need, price and prior experience, not the advert, determine what is finally bought.",
   "vi": "Dù quảng cáo có thể khiến một thương hiệu dễ được chú ý hơn, tôi phần lớn đồng ý rằng mọi người không bị quảng cáo ảnh hưởng khi đưa ra quyết định mua sắm, vì với hầu hết lần mua, nhu cầu, giá cả và kinh nghiệm trước đó, chứ không phải quảng cáo, quyết định món đồ cuối cùng được mua.",
   "idea": "Lập trường của bài: phần lớn đồng ý mọi người không bị quảng cáo ảnh hưởng khi quyết định mua; nhu cầu, giá, kinh nghiệm quyết định",
   "words": ["not influenced by advertisements when making purchasing decisions",
             "need, price and prior experience"],
   "structure": "While advertising can make a [nội dung] easier to notice, I largely agree that people are not influenced by advertisements when making purchasing decisions, because for most purchases need, price and prior experience, not the advert, determine what is finally bought."}),
 ("de83", "largely_agree/body1",
  "Admittedly, advertising can influence brand familiarity even when viewers do not clearly recognise the effect.",
  {"en": "Admittedly, advertising can make a brand easier to recognise, even when viewers do not clearly remember a particular advert.",
   "vi": "Phải thừa nhận quảng cáo có thể khiến một thương hiệu dễ nhận ra hơn, ngay cả khi người xem không nhớ rõ một quảng cáo cụ thể.",
   "idea": "Nhượng bộ có giới hạn: quảng cáo giúp thương hiệu dễ nhận ra, không đồng nghĩa quyết định mua bị chi phối",
   "words": ["make a brand easier to recognise"],
   "structure": "Admittedly, advertising can make a [nội dung] easier to recognise, even when viewers do not clearly remember a particular advert."}),
 ("de83", "largely_agree/body1",
  "Repeated exposure to brand names and logos builds subconscious familiarity, making customers more likely to choose familiar products.",
  {"en": "Repeated exposure to brand names and logos may therefore bring one option to mind first, but recognition alone does not settle whether it is bought.",
   "vi": "Việc tiếp xúc lặp đi lặp lại với tên thương hiệu và logo vì vậy có thể khiến một lựa chọn hiện lên trong đầu trước, nhưng chỉ sự nhận diện không quyết định nó có được mua hay không.",
   "idea": "Giới hạn nhượng bộ: tiếp xúc lặp lại đưa một lựa chọn lên trước trong tâm trí, nhận diện không quyết định mua",
   "words": ["bring one option to mind first",
             "recognition alone does not settle whether it is bought"],
   "structure": "Repeated [nội dung] to brand names and logos may therefore bring one option to mind first, but recognition alone does not settle whether it is bought."}),
 ("de83", "largely_agree/body1/primary/b1s3",
  "By using emotional appeal, colours and celebrity endorsement, advertisements create powerful subconscious associations with products.",
  {"en": "Emotional appeal, colours and celebrity endorsement can make an advert memorable without giving the viewer a reason to pay for the product.",
   "vi": "Hấp dẫn cảm xúc, màu sắc và chứng thực người nổi tiếng có thể khiến một quảng cáo đáng nhớ mà không cho người xem lý do để trả tiền cho sản phẩm.",
   "idea": "Cơ chế giới hạn: quảng cáo đáng nhớ không tạo lý do trả tiền mua sản phẩm",
   "words": ["make an advert memorable",
             "without giving the viewer a reason to pay"],
   "structure": "Emotional appeal, colours and celebrity endorsement can make an advert memorable without giving the viewer a reason to pay for the [nội dung]."}),
 ("de83", "largely_agree/body1/primary/b1s4",
  "Consumers may therefore choose a familiar advertised brand without remembering a particular advert.",
  {"en": "Once shoppers compare price, quality and their own needs, that initial recognition usually loses to a cheaper or more suitable alternative.",
   "vi": "Khi người mua so sánh giá cả, chất lượng và nhu cầu của mình, sự nhận diện ban đầu ấy thường thua một lựa chọn rẻ hơn hoặc phù hợp hơn.",
   "idea": "Hệ quả: so sánh giá, chất lượng, nhu cầu khiến nhận diện ban đầu thường thua lựa chọn phù hợp hơn",
   "words": ["compare price, quality and their own needs",
             "initial recognition usually loses"],
   "structure": "Once shoppers compare price, quality and their own needs, that initial recognition usually loses to a cheaper or more suitable [nội dung]."}),
 ("de83", "largely_agree/body1/primary/b1s5",
  "A child who repeatedly sees the same fast-food brand in videos and games may ask for that brand when shopping with their parents.",
  {"en": "For example, a child who repeatedly sees the same fast-food brand in videos may recognise it in a food court, yet the family still chooses where to eat by price, queues and what the parents judge suitable.",
   "vi": "Ví dụ, một đứa trẻ thường xuyên thấy cùng thương hiệu đồ ăn nhanh trong video có thể nhận ra nó ở khu ẩm thực, nhưng gia đình vẫn chọn nơi ăn theo giá cả, hàng chờ và điều cha mẹ thấy phù hợp.",
   "idea": "Minh họa: trẻ nhận ra thương hiệu nhưng gia đình chọn theo giá, hàng chờ, sự phù hợp",
   "words": ["recognise it in a food court",
             "chooses where to eat by price"],
   "structure": "For example, a [nội dung] who repeatedly sees the same fast-food brand in videos may recognise it in a food court, yet the family still chooses where to eat by price, queues and what the parents judge suitable."}),
 ("de83", "largely_agree/body1/g7_n17_ad_familiarity_1",
  "Recognition can become a low-effort shortcut when a shopper has little time to compare the merits of several unfamiliar alternatives.",
  {"en": "Recognition can act as a low-effort shortcut in a hurried, low-cost choice, but such cases are the exception rather than the pattern in considered purchases.",
   "vi": "Sự nhận diện có thể đóng vai trò lối tắt ít tốn công trong một lựa chọn vội vàng, giá trị thấp, nhưng những trường hợp ấy là ngoại lệ chứ không phải khuôn mẫu trong các lần mua được cân nhắc.",
   "idea": "Ngoại lệ có giới hạn: nhận diện là lối tắt khi mua vội, giá trị thấp; không phải khuôn mẫu mua cân nhắc",
   "words": ["low-effort shortcut in a hurried, low-cost choice",
             "exception rather than the pattern"],
   "structure": "Recognition can act as a low-effort shortcut in a hurried, low-cost choice, but such cases are the exception rather than the pattern in considered [nội dung]."}),
 ("de83", "largely_agree/body1/g7_n17_ad_familiarity_1",
  "When two unfamiliar products have similar prices, a customer may select the name seen repeatedly online simply because it feels less uncertain.",
  {"en": "When two unfamiliar products have similar prices, a customer may glance first at the name seen repeatedly online, yet still reject it if reviews or ingredients disappoint.",
   "vi": "Khi hai sản phẩm xa lạ có giá tương tự, khách hàng có thể nhìn trước vào cái tên thường thấy trên mạng, nhưng vẫn từ chối nó nếu đánh giá hoặc thành phần gây thất vọng.",
   "idea": "Minh họa giới hạn: nhìn trước tên quen nhưng vẫn từ chối nếu đánh giá, thành phần không tốt",
   "words": ["glance first at the name seen repeatedly online",
             "still reject it if reviews or ingredients disappoint"],
   "structure": "When two unfamiliar [nội dung] have similar prices, a customer may glance first at the name seen repeatedly online, yet still reject it if reviews or ingredients disappoint."}),
 ("de83", "largely_agree/body1/g7_n17_ad_familiarity_1",
  "Familiarity is not proof that every advertisement works, but it offers one plausible path from exposure to a later decision.",
  {"en": "Familiarity thus influences what is noticed, not usually what is finally purchased once a real decision is made.",
   "vi": "Sự quen thuộc vì vậy ảnh hưởng đến điều được chú ý, chứ thường không ảnh hưởng đến món đồ cuối cùng được mua khi một quyết định thực sự được đưa ra.",
   "idea": "Khép nhượng bộ: quen thuộc ảnh hưởng điều được chú ý, không thường quyết định món mua cuối cùng",
   "words": ["influences what is noticed",
             "not usually what is finally purchased"],
   "structure": "Familiarity thus influences what is noticed, not usually what is finally purchased once a real [nội dung] is made."}),
 ("de83", "largely_agree/body1/g7_n17_ad_familiarity_2",
  "Advertising can also influence which brands a consumer considers before any deliberate comparison of price or quality begins.",
  {"en": "Advertising may also affect which brands enter an initial shortlist before deliberate comparison of price or quality begins.",
   "vi": "Quảng cáo cũng có thể ảnh hưởng đến những thương hiệu nào lọt vào danh sách ban đầu trước khi việc so sánh giá cả hay chất lượng một cách chủ ý bắt đầu.",
   "idea": "Nhượng bộ có giới hạn: quảng cáo ảnh hưởng danh sách ban đầu, trước khi so sánh chủ ý",
   "words": ["enter an initial shortlist",
             "deliberate comparison of price or quality"],
   "structure": "Advertising may also affect which [nội dung] enter an initial shortlist before deliberate comparison of price or quality begins."}),
 ("de83", "largely_agree/body1/g7_n17_ad_familiarity_2",
  "For instance, someone searching for running shoes may initially investigate a prominently advertised brand while overlooking an equally suitable lesser-known one.",
  {"en": "For instance, someone searching for running shoes may first investigate a prominently advertised brand, but a poor fit or high price will normally remove it from contention.",
   "vi": "Chẳng hạn, người tìm giày chạy bộ có thể xem trước một thương hiệu được quảng cáo nổi bật, nhưng độ vừa kém hoặc giá cao thường sẽ loại nó khỏi vòng cân nhắc.",
   "idea": "Minh họa giới hạn: xem trước thương hiệu quảng cáo nhưng vừa kém, giá cao sẽ loại khỏi cân nhắc",
   "words": ["first investigate a prominently advertised brand",
             "poor fit or high price will normally remove it"],
   "structure": "For instance, someone searching for running [nội dung] may first investigate a prominently advertised brand, but a poor fit or high price will normally remove it from contention."}),
 ("de83", "largely_agree/body1/g7_n17_ad_familiarity_2",
  "That initial shortlist shapes the range of available comparisons, although careful research can still reveal overlooked alternatives.",
  {"en": "That shortlist is only a starting point: careful comparison can still lead the buyer to a lesser-known alternative, so the advert has not determined the purchase.",
   "vi": "Danh sách ban đầu ấy chỉ là điểm khởi đầu: so sánh cẩn thận vẫn có thể dẫn người mua đến một lựa chọn ít được biết đến hơn, nên quảng cáo đã không quyết định việc mua.",
   "idea": "Khép nhượng bộ: danh sách ban đầu chỉ là khởi đầu; so sánh quyết định, quảng cáo không quyết định mua",
   "words": ["only a starting point",
             "advert has not determined the purchase"],
   "structure": "That shortlist is only a starting point: careful comparison can still lead the buyer to a lesser-known [nội dung], so the advert has not determined the purchase."}),
 ("de83", "largely_agree/body2",
  "Repeated exposure to advertising can lead consumers to ignore obvious sales messages, although this does not establish that advertising has no influence.",
  {"en": "Repeated exposure to advertising can lead consumers to ignore obvious sales messages, which is consistent with most buyers remaining uninfluenced in their final decisions.",
   "vi": "Tiếp xúc lặp đi lặp lại với quảng cáo có thể khiến người tiêu dùng bỏ qua những thông điệp bán hàng lộ liễu, điều phù hợp với việc hầu hết người mua vẫn không bị ảnh hưởng trong quyết định cuối cùng.",
   "idea": "Lý do: bỏ qua thông điệp bán hàng lộ liễu phù hợp với việc không bị ảnh hưởng ở quyết định cuối",
   "words": ["ignore obvious sales messages",
             "remaining uninfluenced in their final decisions"],
   "structure": "Repeated [nội dung] to advertising can lead consumers to ignore obvious sales messages, which is consistent with most buyers remaining uninfluenced in their final decisions."}),
 ("de83", "largely_agree/body2/g7_n17_ad_budget_2",
  "A structured comparison provides an alternative basis for choice, although marketing can still determine which options receive attention initially.",
  {"en": "A structured comparison provides an alternative basis for choice, and it is that comparison, rather than the advert, that normally settles the purchase.",
   "vi": "Một sự so sánh có cấu trúc tạo cơ sở lựa chọn khác, và chính sự so sánh ấy, chứ không phải quảng cáo, thường quyết định việc mua.",
   "idea": "Hệ quả: so sánh có cấu trúc, không phải quảng cáo, thường quyết định mua",
   "words": ["structured comparison provides an alternative basis for choice",
             "normally settles the purchase"],
   "structure": "A structured comparison provides an alternative basis for [nội dung], and it is that comparison, rather than the advert, that normally settles the purchase."}),
 ("de83", "largely_agree/conclusion",
  "I largely agree that amusement or irritation at advertisements does not, for the most part, influence purchasing decisions, even though no consumer is wholly immune to influence.",
  {"en": "I largely agree that people are not influenced by advertisements when making purchasing decisions: adverts may make brands recognisable, but need, budget and comparison normally decide what is bought.",
   "vi": "Tôi phần lớn đồng ý rằng mọi người không bị quảng cáo ảnh hưởng khi đưa ra quyết định mua sắm: quảng cáo có thể khiến thương hiệu dễ nhận ra, nhưng nhu cầu, ngân sách và sự so sánh thường quyết định món đồ được mua.",
   "idea": "Khép lập luận: không bị quảng cáo ảnh hưởng khi quyết định mua; nhu cầu, ngân sách, so sánh quyết định",
   "words": ["not influenced by advertisements when making purchasing decisions",
             "need, budget and comparison normally decide"],
   "structure": "I largely agree that people are not influenced by advertisements when making purchasing decisions: adverts may make [nội dung] recognisable, but need, budget and comparison normally decide what is bought."}),
 # ===== E BLOCKING de61 structure (both copies) =====
 ("de61", "largely_agree/body2/g7_n10_unemployment_reskill",
  "Being unemployed can give someone time to complete intensive training that a full-time schedule makes impractical.",
  {"words": ["give someone time", "full-time schedule"],
   "structure": "Being unemployed can give someone [nội dung] to complete intensive training that a [nội dung] makes impractical."}),
 ("de61", "largely_disagree/body1/g7_n10_unemployment_reskill",
  "A financially planned period without work can give someone time to complete intensive training that a full-time schedule makes impractical.",
  {"words": ["give someone time", "full-time schedule"],
   "structure": "A financially planned [nội dung] without work can give someone [nội dung] to complete intensive training that a [nội dung] makes impractical."}),
 # ===== Scan structure merges de8 / de38 =====
 ("de8", None,
  "A longer study period can give children time to review feedback and try a task again rather than moving on after a first attempt.",
  {"structure": "A longer study [nội dung] can give children [nội dung] to review [nội dung] and try a [nội dung] rather than moving on after a first attempt."}),
 ("de38", None,
  "Where supervised practice remains available, that interval gives young people time to encounter difficult situations with someone able to intervene or explain what to do.",
  {"structure": "Where supervised practice remains available, that interval gives young people [nội dung] to encounter difficult situations with [nội dung] able to intervene or explain what to do."}),
 # ===== A minors =====
 ("de78", "completely_disagree/body1/primary",
  "This benefit depends on whether people use online contact as a bridge to real meetings rather than a permanent substitute for them.",
  {"en": "Used in this way, online contact acts as a bridge to real meetings, so the technology supports rather than replaces face-to-face practice.",
   "vi": "Được dùng theo cách này, liên lạc trực tuyến đóng vai trò cầu nối cho những cuộc gặp thật, nên công nghệ hỗ trợ chứ không thay thế việc thực hành giao tiếp trực tiếp.",
   "idea": "Hệ quả: liên lạc trực tuyến làm cầu nối gặp thật, hỗ trợ chứ không thay thế giao tiếp trực tiếp",
   "words": ["acts as a bridge to real meetings",
             "supports rather than replaces face-to-face practice"],
   "structure": "Used in this way, online [nội dung] acts as a bridge to real meetings, so the technology supports rather than replaces face-to-face practice."}),
 ("de33", "completely_disagree/intro/intro2",
  "I completely disagree that traditional ideas are useless today: enduring ethical principles can guide young people’s choices, while shared traditions sustain identity and belonging.",
  {"en": "I completely disagree that traditional ideas are not useful in preparing younger generations for modern life: enduring ethical principles can guide young people’s choices, while shared traditions sustain identity and belonging.",
   "vi": "Tôi hoàn toàn không đồng ý rằng ý tưởng truyền thống không hữu ích trong việc chuẩn bị cho thế hệ trẻ bước vào đời sống hiện đại: nguyên tắc đạo đức bền vững có thể dẫn dắt lựa chọn của người trẻ, trong khi truyền thống chung duy trì bản sắc và cảm giác thuộc về.",
   "idea": "Lập trường của bài: ý tưởng truyền thống vẫn hữu ích chuẩn bị cho đời sống hiện đại; nguyên tắc đạo đức và truyền thống chung",
   "words": ["not useful in preparing younger generations for modern life",
             "enduring ethical principles"],
   "structure": "I completely disagree that traditional [nội dung] are not useful in preparing younger generations for modern life: enduring ethical principles can guide young people’s choices, while shared traditions sustain [nội dung] and belonging."}),
 ("de37", "agree/body1",
  "Young people who commit serious crimes should be punished in the same way as adults who commit serious crimes.",
  {"en": "The strongest reason is justice for victims: the harm of a serious crime does not become smaller because the offender is young.",
   "vi": "Lý do mạnh nhất là công lý cho nạn nhân: tổn hại của một tội nghiêm trọng không trở nên nhỏ hơn vì người phạm tội còn trẻ.",
   "idea": "Luận điểm chính: công lý cho nạn nhân; tổn hại không nhỏ đi vì tuổi người phạm tội",
   "words": ["justice for victims",
             "harm of a serious crime does not become smaller"],
   "structure": "The strongest reason is justice for victims: the harm of a serious crime does not become smaller because the [nội dung] is young."}),
 ("de37", "agree/body2",
  "Society also has a legitimate interest in applying the same punishment to young people who commit serious crimes as to adults who commit them.",
  {"en": "A second reason is consistency and public protection: applying the same punishment to a young offender as to an adult treats equally serious harm equally and, where custody follows, protects the public.",
   "vi": "Lý do thứ hai là tính nhất quán và bảo vệ cộng đồng: áp dụng cùng mức phạt cho người phạm tội trẻ như cho người trưởng thành là đối xử bình đẳng với tổn hại nghiêm trọng như nhau và, khi có giam giữ, bảo vệ cộng đồng.",
   "idea": "Luận điểm chính: nhất quán và bảo vệ cộng đồng; cùng mức phạt cho tổn hại nghiêm trọng như nhau",
   "words": ["consistency and public protection",
             "applying the same punishment to a young offender"],
   "structure": "A second reason is consistency and public protection: applying the same punishment to a young [nội dung] as to an adult treats equally serious harm equally and, where custody follows, protects the public."}),
 ("de94", "completely_disagree/body2/elite_to_youth_bridge_2025",
  "This wider benefit depends on how resources are allocated, but it can extend beyond the athletes who won the medals.",
  {"en": "This wider benefit can extend beyond the athletes who won the medals when federations direct support towards coaching and junior development.",
   "vi": "Lợi ích lan tỏa này có thể vượt ra ngoài những vận động viên trực tiếp giành huy chương khi các liên đoàn hướng hỗ trợ vào huấn luyện và phát triển vận động viên trẻ.",
   "idea": "Hệ quả: lợi ích vượt khỏi vận động viên giành huy chương khi liên đoàn hướng hỗ trợ vào huấn luyện trẻ",
   "words": ["extend beyond the athletes who won the medals",
             "direct support towards coaching and junior development"],
   "structure": "This wider benefit can extend beyond the athletes who won the medals when federations direct support towards coaching and junior [nội dung]."}),
 ("de94", "completely_agree/body2",
  "The reallocated money also buys more health per pound: regular participation from an early age supports physical and psychological well-being for thousands of children, not only a national squad.",
  {"en": "The reallocated money also delivers broader health benefits for the same spending: regular participation from an early age supports physical and psychological well-being for thousands of children, not only a national squad.",
   "vi": "Số tiền chuyển hướng cũng mang lại lợi ích sức khỏe rộng hơn với cùng mức chi: tham gia đều đặn từ nhỏ hỗ trợ sức khỏe thể chất và tinh thần cho hàng nghìn trẻ, không chỉ một đội tuyển quốc gia.",
   "idea": "Luận điểm chính: cùng mức chi mang lại lợi ích sức khỏe rộng hơn cho hàng nghìn trẻ, không chỉ đội tuyển",
   "words": ["broader health benefits for the same spending",
             "from an early age"],
   "structure": "The reallocated [nội dung] also delivers broader health benefits for the same spending: regular [nội dung] from an early [nội dung] supports physical and psychological well-being for thousands of [nội dung], not only a national [nội dung]."}),
 ("de39", "completely_disagree/conclusion",
  "Overall, I completely disagree that cyclists should be required to pass a test, because safer infrastructure and shared education address risks without adding an entry condition for cycling.",
  {"en": "Overall, I completely disagree that cyclists should be required to pass a test, because safer infrastructure and measures addressing dangerous road-user behaviour address risks without adding an entry condition for cycling.",
   "vi": "Nhìn chung, tôi hoàn toàn không đồng ý rằng người đi xe đạp nên phải vượt qua bài kiểm tra, vì hạ tầng an toàn hơn và biện pháp xử lý hành vi nguy hiểm của người tham gia giao thông xử lý rủi ro mà không thêm điều kiện tham gia đi xe đạp.",
   "idea": "Khép lập luận: hạ tầng an toàn và xử lý hành vi nguy hiểm thay cho điều kiện kiểm tra",
   "words": ["completely disagree",
             "safer infrastructure and measures addressing dangerous road-user behaviour"],
   "structure": "Overall, I completely disagree that cyclists should be required to pass a test, because safer [nội dung] and measures addressing dangerous road-user behaviour address risks without adding an [nội dung] for cycling."}),
 ("de1", "view_a_stronger/intro/intro2",
  "While some argue that teaching international news as a school subject is a waste of academic time, I firmly believe that learning international news can bring significant benefits and broaden students' horizons.",
  {"en": "While some argue that teaching international news as a school subject is a waste of academic time, I firmly believe that teaching international news as a subject in secondary school can bring significant benefits and broaden students' horizons.",
   "vi": "Dù một số người cho rằng dạy tin tức quốc tế thành một môn học là lãng phí thời gian học tập, tôi tin chắc rằng dạy tin tức quốc tế thành một môn học ở trường trung học có thể mang lại lợi ích đáng kể và mở rộng tầm nhìn của học sinh.",
   "idea": "Lập trường A: dạy tin quốc tế thành môn học mang lợi ích đáng kể, mở rộng tầm nhìn",
   "words": ["teaching international news as a subject in secondary school",
             "significant benefits"],
   "structure": "While some argue that teaching international news as a [nội dung] is a waste of academic [nội dung], I firmly believe that teaching international news as a subject in secondary school can bring significant benefits and broaden [nội dung] horizons."}),
 ("de1", "view_a_stronger/body2",
  "I believe that learning about international news can bring significant benefits and broaden students' horizons.",
  {"en": "I believe that teaching international news as a school subject can bring significant benefits and broaden students' horizons.",
   "vi": "Tôi tin rằng dạy tin tức quốc tế thành một môn học có thể mang lại lợi ích đáng kể và mở rộng tầm nhìn của học sinh.",
   "idea": "Luận điểm chính: dạy tin quốc tế thành môn học mang lợi ích đáng kể, mở rộng tầm nhìn",
   "words": ["teaching international news as a school subject",
             "significant benefits"],
   "structure": "I believe that teaching international news as a school subject can bring significant benefits and broaden [nội dung] horizons."}),
 ("de65", None,
  "A meaningful life encompasses family, friendship, physical health, spiritual well-being, and contribution to community, none of which depend solely on career success.",
  {"vi": "Cuộc sống có ý nghĩa bao gồm gia đình, tình bạn, sức khỏe thể chất, đời sống tinh thần và đóng góp cho cộng đồng; không điều nào trong số đó phụ thuộc duy nhất vào thành công nghề nghiệp.",
   "idea": "Lý do trực tiếp: gia đình, tình bạn, sức khỏe, đời sống tinh thần, đóng góp cộng đồng; không điều nào phụ thuộc duy nhất vào thành công nghề nghiệp"}),
 ("de76", "default/body1/primary",
  "By leveraging e-commerce platforms and social media marketing, businesses can reach audiences far beyond their physical locations.",
  {"en": "Online shops widen distribution by letting customers buy beyond a firm's physical locations, while social media marketing advertises products to audiences who may never visit a shop.",
   "vi": "Cửa hàng trực tuyến mở rộng phân phối bằng cách cho khách hàng mua vượt khỏi địa điểm vật lý của doanh nghiệp, trong khi tiếp thị mạng xã hội quảng cáo sản phẩm tới khán giả có thể không bao giờ ghé cửa hàng.",
   "idea": "Cơ chế phân biệt: cửa hàng trực tuyến mở rộng phân phối; mạng xã hội quảng cáo sản phẩm",
   "words": ["widen distribution",
             "social media marketing advertises products"],
   "structure": "Online shops widen distribution by letting customers buy beyond a firm's physical [nội dung], while social media marketing advertises products to audiences who may never visit a shop."}),
 ("de55", "view_a_stronger/body2/primary",
  "A single legal system covering trade, contracts and intellectual property would replace conflicting national rules with one set of standards, reducing disputes and facilitating international cooperation.",
  {"en": "A single legal system covering trade, contracts, intellectual property and basic human rights would replace conflicting national rules with one set of standards, reducing disputes and facilitating international cooperation.",
   "vi": "Một hệ thống pháp luật duy nhất bao phủ thương mại, hợp đồng, sở hữu trí tuệ và quyền con người cơ bản sẽ thay các quy tắc quốc gia xung đột bằng một bộ tiêu chuẩn chung, làm giảm tranh chấp và tạo thuận lợi cho hợp tác quốc tế.",
   "idea": "Cơ chế: hệ thống duy nhất gồm thương mại, hợp đồng, sở hữu trí tuệ, quyền con người cơ bản; một bộ tiêu chuẩn chung",
   "words": ["A single legal system", "basic human rights",
             "one set of standards"],
   "structure": "A single legal [nội dung] covering [nội dung], contracts, intellectual [nội dung] and basic human rights would replace conflicting national rules with [nội dung] set of standards, reducing disputes and facilitating international [nội dung]."}),
 ("de61", "largely_agree/body1/primary/b1s5",
  "A worker who remains unemployed for several months may face financial pressure, loss of routine, and increasing social isolation at the same time.",
  {"en": "For example, a worker who remains unemployed for several months may face financial pressure, loss of routine, and increasing social isolation at the same time.",
   "vi": "Ví dụ, một người thất nghiệp trong nhiều tháng có thể đồng thời chịu áp lực tài chính, mất nhịp sinh hoạt và ngày càng bị cô lập xã hội.",
   "idea": "Minh họa: thất nghiệp nhiều tháng đồng thời chịu áp lực tài chính, mất nhịp sinh hoạt, cô lập xã hội",
   "words": ["financial pressure", "social isolation"],
   "structure": "For example, a [nội dung] who remains unemployed for several months may face financial [nội dung], [nội dung] of [nội dung], and increasing social [nội dung] at the same [nội dung]."}),
 ("de77", "largely_disagree/intro/intro2",
  "While government action is essential, I largely disagree that it alone can solve housing shortages, because private developers and community organisations must also supply and manage homes.",
  {"en": "While government action must lead by setting land-use rules and funding infrastructure, I largely disagree that it alone can solve housing shortages, because private developers and community organisations must also supply and manage most of the homes built.",
   "vi": "Dù hành động của chính phủ phải dẫn dắt bằng cách đặt quy tắc sử dụng đất và tài trợ hạ tầng, tôi phần lớn không đồng ý rằng chỉ mình nó có thể giải quyết thiếu nhà ở, vì nhà phát triển tư nhân và tổ chức cộng đồng cũng phải cung cấp và quản lý hầu hết số nhà được xây.",
   "idea": "Lập trường của bài: chính phủ dẫn dắt quy tắc đất và hạ tầng nhưng không thể một mình giải quyết thiếu nhà",
   "words": ["government action must lead",
             "it alone can solve housing shortages"],
   "structure": "While government action must lead by setting [nội dung] rules and funding infrastructure, I largely disagree that it alone can solve housing shortages, because private developers and community organisations must also supply and manage most of the homes built."}),
 ("de77", "largely_disagree/body2",
  "However, I largely disagree that only government action can solve housing shortages, as private sector investment is equally crucial.",
  {"en": "However, I largely disagree that only government action can solve housing shortages: government should lead on rules and infrastructure, while private investment delivers much of the additional supply.",
   "vi": "Tuy nhiên, tôi phần lớn không đồng ý rằng chỉ hành động của chính phủ mới giải quyết được thiếu nhà ở: chính phủ nên dẫn dắt về quy tắc và hạ tầng, trong khi đầu tư tư nhân tạo ra phần lớn nguồn cung bổ sung.",
   "idea": "Luận điểm chính: chính phủ dẫn dắt quy tắc, hạ tầng; đầu tư tư nhân tạo phần lớn nguồn cung bổ sung",
   "words": ["only government action can solve housing shortages",
             "private investment delivers much of the additional supply"],
   "structure": "However, I largely disagree that only government action can solve housing shortages: government should lead on [nội dung] and infrastructure, while private investment delivers much of the additional supply."}),
 ("de77", "largely_disagree/conclusion",
  "Overall, I largely disagree that only government action can solve housing shortages: government action is essential, but private developers and community providers are also necessary contributors.",
  {"en": "Overall, I largely disagree that only government action can solve housing shortages: government must lead on land, infrastructure and affordability rules, but private developers and community providers are also necessary to deliver the homes.",
   "vi": "Nhìn chung, tôi phần lớn không đồng ý rằng chỉ hành động của chính phủ mới giải quyết được thiếu nhà ở: chính phủ phải dẫn dắt về đất đai, hạ tầng và quy tắc giá phải chăng, nhưng nhà phát triển tư nhân và nhà cung cấp cộng đồng cũng cần thiết để tạo ra nhà ở.",
   "idea": "Khép lập luận: chính phủ dẫn dắt đất, hạ tầng, quy tắc giá; tư nhân và cộng đồng tạo nhà ở",
   "words": ["only government action can solve housing shortages",
             "government must lead on land, infrastructure and affordability rules"],
   "structure": "Overall, I largely disagree that only government action can solve housing shortages: government must lead on land, infrastructure and [nội dung] rules, but private developers and community providers are also necessary to deliver the homes."}),
 ("de13", "completely_agree/conclusion",
  "Governments should spend money on public works of art because they strengthen the identity and attractiveness of towns and cities while also supporting tourism and local business. I completely agree that governments should spend money on public works of art.",
  # Integrator degree restatement folded into this spec
  # (conclusionDegreeMissing guard): completely agree stated.
  {"en": "I completely agree that governments should therefore spend money on public works of art, because well-designed works strengthen the identity and attractiveness of towns and cities while also supporting tourism and local business.",
   "vi": "Tôi hoàn toàn đồng ý rằng vì vậy chính phủ nên chi tiền cho các tác phẩm nghệ thuật công cộng, vì tác phẩm được thiết kế tốt củng cố bản sắc và sức hấp dẫn của thị trấn và thành phố, đồng thời hỗ trợ du lịch và kinh doanh địa phương.",
   "idea": "Khép lập luận: hoàn toàn đồng ý chi cho nghệ thuật công cộng củng cố bản sắc, sức hấp dẫn, du lịch, kinh doanh địa phương",
   "words": ["completely agree", "spend money on public works of art", "towns and cities"],
   "structure": "I completely agree that governments should therefore spend [nội dung] on public works of art, because well-designed works strengthen the [nội dung] and [nội dung] of towns and cities while also supporting [nội dung] and local [nội dung]."}),
 ("de13", "completely_disagree/conclusion",
  "Public budgets should fund essential services and infrastructure rather than artworks, while voluntary private and community funding can still support attractive public art without diverting government resources. I completely disagree with using government budgets to fund artworks.",
  # Integrator degree restatement folded into this spec.
  {"en": "I completely disagree with spending public money on artworks: public budgets should therefore fund essential services and infrastructure rather than artworks, while voluntary private and community funding can still support attractive public art without diverting government resources.",
   "vi": "Tôi hoàn toàn không đồng ý với việc chi tiền công cho tác phẩm nghệ thuật: vì vậy ngân sách công nên tài trợ dịch vụ thiết yếu và hạ tầng thay vì tác phẩm nghệ thuật, trong khi nguồn tài trợ tự nguyện từ tư nhân và cộng đồng vẫn có thể hỗ trợ nghệ thuật công cộng hấp dẫn mà không phân tán nguồn lực nhà nước.",
   "idea": "Khép lập luận: hoàn toàn không đồng ý chi tiền công cho nghệ thuật; ngân sách công cho dịch vụ thiết yếu, hạ tầng; tài trợ tư nhân, cộng đồng cho nghệ thuật",
   "words": ["completely disagree", "rather than artworks",
             "voluntary private and community funding"],
   "structure": "I completely disagree with spending public [nội dung] on artworks: public budgets should therefore fund essential services and [nội dung] rather than artworks, while voluntary private and [nội dung] funding can still support attractive public [nội dung] without diverting government resources."}),
 ("de13", "largely_agree/body1/primary",
  "Without proper infrastructure and public services, cities cannot function effectively regardless of how beautiful they look.",
  {"en": "A cap also forces councils to choose artworks with lasting public value rather than treating art as an open-ended claim on the budget.",
   "vi": "Mức trần cũng buộc hội đồng địa phương chọn tác phẩm có giá trị công cộng lâu dài thay vì coi nghệ thuật là khoản đòi hỏi ngân sách không giới hạn.",
   "idea": "Cơ chế mức trần: buộc chọn tác phẩm giá trị lâu dài, không đòi ngân sách vô hạn",
   "words": ["choose artworks with lasting public value",
             "open-ended claim on the budget"],
   "structure": "A cap also forces councils to choose artworks with lasting public value rather than treating art as an open-ended claim on the [nội dung]."}),
 ("de13", "largely_agree/body1/primary",
  "Misallocating funds would worsen existing social inequalities and erode public trust in government.",
  {"en": "Protecting essential-service budgets first means a mural or statue is funded only from the small share set aside for culture.",
   "vi": "Bảo vệ ngân sách dịch vụ thiết yếu trước có nghĩa một bức tranh tường hay tượng chỉ được tài trợ từ phần nhỏ dành riêng cho văn hóa.",
   "idea": "Hệ quả: bảo vệ dịch vụ thiết yếu trước; nghệ thuật chỉ từ phần nhỏ dành cho văn hóa",
   "words": ["Protecting essential-service budgets first",
             "small share set aside for culture"],
   "structure": "Protecting essential-service budgets first means a [nội dung] or statue is funded only from the small share set aside for culture."}),
 ("de13", "largely_agree/body1/primary",
  "For example, a city lacking reliable clean-water infrastructure may need to fund it before an expensive public artwork.",
  {"en": "For example, a city could commission a mural from its capped arts share while keeping clean-water repairs in a separate, protected infrastructure budget.",
   "vi": "Ví dụ, một thành phố có thể đặt làm tranh tường từ phần ngân sách nghệ thuật có trần, đồng thời giữ việc sửa chữa nước sạch trong ngân sách hạ tầng riêng được bảo vệ.",
   "idea": "Minh họa: tranh tường từ phần nghệ thuật có trần; sửa nước sạch trong ngân sách hạ tầng được bảo vệ",
   "words": ["capped arts share",
             "separate, protected infrastructure budget"],
   "structure": "For example, a city could commission a mural from its capped arts share while keeping clean-water repairs in a separate, protected infrastructure [nội dung]."}),
 ("de35", None,
  "Attempts by tourists in recent years to protect local culture and environments sit uneasily with the claim that genuinely responsible tourism is impossible.",
  {"en": "Attempts by tourists in recent years to protect local culture and environments sit uneasily with the claim that being a responsible tourist is impossible.",
   "vi": "Những nỗ lực của du khách trong những năm gần đây nhằm bảo vệ văn hóa và môi trường địa phương khó dung hòa với khẳng định rằng không thể là một du khách có trách nhiệm.",
   "idea": "Diễn đạt lại đề: nỗ lực bảo vệ văn hóa, môi trường khó dung hòa với khẳng định không thể là du khách có trách nhiệm",
   "words": ["protect local culture", "being a responsible tourist"],
   "structure": "Attempts by [nội dung] in recent years to protect local [nội dung] and environments sit uneasily with the claim that being a responsible [nội dung] is impossible."}),
 ("de91", "completely_agree/body2/g7_n28_de91_completely_agree_body2_primary",
  "For example, a centre with frequent buses and safe cycle routes can restrict private cars while still allowing shoppers and workers to arrive conveniently.",
  {"en": "For example, a pedestrianised centre where shoppers can browse several streets on foot may see cafes and small shops gain passing trade, provided buses and cycle routes still bring customers in.",
   "vi": "Ví dụ, một trung tâm dành cho người đi bộ, nơi người mua sắm có thể dạo qua vài con phố, có thể thấy quán cà phê và cửa hàng nhỏ tăng khách qua đường, miễn là xe buýt và làn xe đạp vẫn đưa khách tới.",
   "idea": "Minh họa thương mại: trung tâm đi bộ giúp quán cà phê, cửa hàng nhỏ tăng khách qua đường",
   "words": ["pedestrianised centre",
             "cafes and small shops gain passing trade"],
   "structure": "For example, a pedestrianised centre where [nội dung] can browse several streets on foot may see cafes and small shops gain passing trade, provided buses and cycle routes still bring [nội dung] in."}),
 ("de91", "completely_disagree/body2",
  "Large restrictions in the centre can also displace traffic and pollution to surrounding neighbourhoods rather than eliminate them.",
  {"en": "Large restrictions in the centre can also displace traffic, pollution and some commercial activity to surrounding neighbourhoods rather than eliminate them.",
   "vi": "Hạn chế xe quy mô lớn ở trung tâm còn có thể đẩy giao thông, ô nhiễm và một phần hoạt động thương mại sang các khu vực lân cận thay vì loại bỏ chúng.",
   "idea": "Luận điểm chính: hạn chế lớn đẩy giao thông, ô nhiễm, một phần thương mại sang khu lân cận",
   "words": ["displace traffic, pollution and some commercial activity",
             "surrounding neighbourhoods"],
   "structure": "Large restrictions in the [nội dung] can also displace traffic, pollution and some commercial activity to surrounding [nội dung] rather than eliminate them."}),
 # ===== E minors =====
 ("de109", "default/body2/g7_n21_de109_body2_distinct_development",
  "Governments and employers can help by expanding support systems for elderly care.",
  {"words": ["expanding support systems for elderly care",
             "Governments and employers can help"]}),
 ("de40", "view_b_stronger/body2/g7_10_alt",
  "Up-to-date online guidance can also help residents respond quickly when rules change, such as finding new recycling arrangements without waiting for a printed leaflet.",
  {"vi": "Hướng dẫn trực tuyến cập nhật cũng có thể giúp cư dân phản ứng nhanh khi quy định thay đổi, chẳng hạn như tìm được cách sắp xếp tái chế mới mà không cần chờ tờ rơi in.",
   "idea": "Hệ quả: hướng dẫn trực tuyến giúp phản ứng nhanh khi quy định đổi, như cách sắp xếp tái chế mới"}),
 ("de86", "completely_agree/body2",
  "Publicly funded tuition can help develop a skilled workforce because university places can be aligned with genuine labour-market needs.",
  {"vi": "Học phí do ngân sách công chi trả có thể góp phần phát triển lực lượng lao động có kỹ năng vì chỉ tiêu đại học có thể được định hướng theo nhu cầu thực tế của thị trường lao động.",
   "idea": "Luận điểm chính: học phí công phát triển lao động có kỹ năng vì chỉ tiêu định hướng theo nhu cầu thị trường"}),
 ("de98", "default/body1/g7_n20_de98_fiction_perspective",
  "A novel can place readers inside a character's limited viewpoint and invite them to experience uncertainty from that position.",
  {"structure": "A [nội dung] can place readers inside a character's limited [nội dung] and invite them to experience [nội dung] from that [nội dung]."}),
]

# Hand-written cue completions: (prompt, path_contains_or_None, old, new).
# Applied only where new cue is verbatim in that record's EN.
CUE_PAIRS = [
 # E BLOCKING
 ("de39", None, "preparation universal", "makes preparation universal"),
 ("de53", None, "depend for their livelihoods",
  "resources on which poor communities depend for their livelihoods"),
 ("de99", None, "take responsibility for everyday",
  "take responsibility for everyday decisions"),
 # Scan noun+adjective fragments, governing verb restored
 ("de13", None, "cultural memory part of ordinary journeys",
  "make cultural memory part of ordinary journeys"),
 ("de13", None, "leaving municipal funds available",
  "leaving municipal funds available for essential repairs"),
 ("de30", None, "subject choices fairer", "make subject choices fairer"),
 ("de43", None, "journeys to work and school shorter",
  "keep journeys to work and school shorter"),
 ("de44", None, "essential institutions intact",
  "leave essential institutions intact"),
 ("de48", None, "healthier choices more realistic",
  "make healthier choices more realistic"),
 ("de48", None, "nutritious options affordable",
  "makes nutritious options affordable"),
 ("de53", None, "each unit of output cleaner",
  "make each unit of output cleaner"),
 ("de59", None, "settings, activities and social interaction",
  "make settings, activities and social interaction visible"),
 ("de59", None, "social interaction visible",
  "make settings, activities and social interaction visible"),
 ("de76", None, "making products available",
  "making products available where and when customers already want to buy them"),
 ("de81", None, "healthier choices practical",
  "makes healthier choices practical"),
 ("de82", None, "recycling knowledge consistent",
  "make recycling knowledge consistent"),
 ("de108", None, "compromise possible", "make compromise possible"),
 ("de108", None, "coordinated action essential",
  "make trust and coordinated action essential"),
 # E minor generic/truncated cues, sampled routes
 ("de54", "view_a_stronger/body2/g7_13_alt", "cultural contact",
  "increased business and cultural contact is largely positive"),
 ("de54", "view_a_stronger/body2/g7_13_alt", "new opportunities",
  "creates new opportunities"),
 ("de40", "view_b_stronger/body2/g7_10_alt", "Modern users",
  "search millions of digital sources"),
 ("de52", "completely_agree/body1/g7_full_shared_time", "in person",
  "continue conversations with absent contacts"),
 ("de52", "completely_agree/body1/g7_full_shared_time", "shared meal",
  "spend much of their one shared meal answering separate chats"),
 ("de104", "completely_disagree/body1/g7_n13_interview_structured_2",
  "important decision", "leaves an important decision unexplained"),
 ("de104", "completely_disagree/body1/g7_n13_interview_structured_2",
  "Their explanations", "Their explanations reveal whether they recognise risk"),
 ("de86", None, "skilled workforce", "develop a skilled workforce"),
 ("de86", "completely_agree/body2/g7_n18_86_work2",
  "benefit public services", "benefit public services and businesses"),
 ("de86", "completely_agree/body2/g7_n18_86_work2",
  "receiving practical instruction",
  "improve energy efficiency after receiving practical instruction"),
 ("de86", "completely_agree/body2/g7_n18_86_work2",
  "productive capacity", "strengthen their productive capacity"),
 ("de98", None, "cannot fully express love",
  "cannot fully express love, grief, joy"),
 ("de114", "default/body1/g7_n29_de114_default_body1_alternative",
  "research assignment due", "research assignment due in six weeks"),
 ("de114", "default/body1/g7_n29_de114_default_body1_alternative",
  "own schedules", "manage their own schedules"),
 ("de114", "default/body1/g7_n29_de114_default_body1_alternative",
  "monitor progress", "closely monitor progress and set regular homework"),
 ("de114", "default/body1/g7_n29_de114_default_body1_alternative",
  "feedback and reminders", "feedback and reminders they relied on at school"),
 ("de114", "default/body1/g7_n29_de114_default_body1_alternative",
  "lower work quality", "rush can lower work quality"),
]

# Route-label rewrites inside 2025.json:
# (prompt, stance, section, route, exact old label, hand-written new label)
LABEL_EDITS = [
 ("de64", "integrated", "body1", "primary",
  "Chính — tập trung ở địa phương có thể giúp tổ chức từ thiện kiểm tra nhu cầu và kết quả dễ hơn nhờ liên hệ trực tiếp giữa người đóng góp với người nhận",
  "Chính — phần dự trữ trong nước: tập trung ở địa phương giúp kiểm tra nhu cầu và kết quả nhờ liên hệ trực tiếp giữa người đóng góp với người nhận"),
 ("de64", "integrated", "body1", "g7_n30_de64_integrated_body1_alternative",
  "Thay thế — tổ chức địa phương có thể xác định chính xác hơn các hộ bị bỏ sót vì họ thường xuyên liên hệ với dịch vụ cộng đồng",
  "Thay thế — phần dự trữ trong nước: tổ chức địa phương xác định chính xác hơn các hộ bị bỏ sót nhờ liên hệ với dịch vụ cộng đồng"),
 ("de64", "integrated", "body2", "primary",
  "Chính — cung cấp y tế, thực phẩm và chỗ trú cho người ở vùng khủng hoảng có thể đáp ứng nhu cầu cứu sống mà nguồn lực địa phương không đáp ứng được",
  "Chính — quỹ khẩn cấp xuyên biên giới: y tế, thực phẩm, chỗ trú đáp ứng nhu cầu cứu sống mà nguồn lực địa phương không đáp ứng được"),
 ("de64", "integrated", "body2", "g7_n30_de64_integrated_body2_alternative",
  "Thay thế — nhu cầu nhân đạo có thể lớn hơn nhiều trong tình trạng khẩn cấp nghiêm trọng ở nước ngoài so với khu vực sống của người quyên góp",
  "Thay thế — quỹ khẩn cấp xuyên biên giới: nhu cầu nhân đạo trong khẩn cấp nghiêm trọng ở nước ngoài lớn hơn nhiều so với khu vực sống của người quyên góp"),
 ("de83", "largely_agree", "body1", "primary",
  "Chính — cảm xúc, màu sắc và người nổi tiếng trong quảng cáo tạo liên tưởng tiềm thức với thương hiệu",
  "Chính — nhượng bộ có giới hạn: quảng cáo giúp thương hiệu dễ nhận ra nhưng nhận diện không quyết định việc mua"),
 ("de83", "largely_agree", "body1", "g7_n17_ad_familiarity_1",
  "Thay thế 1 — sự quen thuộc có thể thành lối tắt ít tốn công khi người mua không có nhiều thời gian so sánh ưu nhược điểm của các lựa chọn xa lạ",
  "Thay thế 1 — nhận diện chỉ là lối tắt trong lựa chọn vội, giá trị thấp; mua sắm cân nhắc vẫn theo giá và nhu cầu"),
 ("de83", "largely_agree", "body1", "g7_n17_ad_familiarity_2",
  "Thay thế 2 — quảng cáo cũng có thể ảnh hưởng đến những thương hiệu được người tiêu dùng cân nhắc trước khi họ chủ ý so sánh giá hoặc chất lượng",
  "Thay thế 2 — quảng cáo có thể đưa thương hiệu vào danh sách ban đầu nhưng so sánh giá, chất lượng vẫn quyết định mua"),
 ("de52", "completely_agree", "body1", "g7_full_shared_time",
  "Thay thế 2 — thiết bị di động giúp mọi người dễ tiếp tục trò chuyện với người ở xa ngay trong những khoảng thời gian ít ỏi mà cả gia đình có mặt cùng nhau",
  "Thay thế 2 — nhắn tin và thư điện tử giúp tiếp tục trò chuyện với người ở xa ngay trong khoảng thời gian ít ỏi cả gia đình có mặt cùng nhau"),
]

def records(data, pid):
    out = []
    def walk(o, p):
        if isinstance(o, dict):
            if "en" in o and "words" in o:
                out.append((p, o))
            else:
                for k, v in o.items():
                    walk(v, f"{p}/{k}")
    walk(data[pid], pid)
    return out

def verbatim(en, cue):
    return re.search(r"(?<![A-Za-z])" + re.escape(cue) + r"(?![A-Za-z])",
                     en, re.I) is not None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    data = json.loads(SRC.read_text(encoding="utf-8"))
    assert len(data) == 115, f"expected 115 prompts, got {len(data)}"
    changes = []
    unmatched = []
    for pid, path_contains, old_en, fields in EDITS:
        matched = already = 0
        for path, r in records(data, pid):
            if path_contains and path_contains not in path:
                continue
            is_old = r["en"] == old_en
            is_new = "en" in fields and r["en"] == fields["en"]
            if is_old or is_new:
                if is_old and not all(r.get(f) == v for f, v in fields.items()):
                    matched += 1
                else:
                    already += 1
                for f, new in fields.items():
                    if r.get(f) != new:
                        changes.append((path, f))
                        r[f] = new
        print(f"{pid} edit matched={matched} already={already} :: {old_en[:70]}")
        if not matched and not already:
            unmatched.append(f"{pid} [{path_contains}]: {old_en}")
    for pid, path_contains, old_cue, new_cue in CUE_PAIRS:
        n = skipped = 0
        for path, r in records(data, pid):
            if path_contains and path_contains not in path:
                continue
            if old_cue in r["words"]:
                if verbatim(r["en"], new_cue):
                    r["words"] = [new_cue if w == old_cue else w
                                  for w in r["words"]]
                    changes.append((path, "words"))
                    n += 1
                else:
                    skipped += 1
        print(f"{pid} cue x{n} skipped={skipped} :: {old_cue!r} -> {new_cue!r}")
        if skipped:
            unmatched.append(f"{pid} cue skipped={skipped}: {old_cue!r} -> {new_cue!r}")
        if not n and not skipped:
            print(f"{pid} cue already-applied :: {old_cue!r}")
    for pid, stance, section, route, old_label, new_label in LABEL_EDITS:
        labels = data[pid]["stances"][stance].get("route_labels", {})
        current = labels.get(section, {}).get(route)
        path = f"{pid}/stances/{stance}/route_labels/{section}/{route}"
        if current == old_label:
            labels[section][route] = new_label
            changes.append((path, "route_label"))
            print(f"{pid} label matched=1 :: {route}")
        elif current == new_label:
            print(f"{pid} label already=1 :: {route}")
        else:
            unmatched.append(f"{pid} label [{stance}/{section}/{route}]: {current!r}")
            print(f"{pid} label UNMATCHED :: {route}: {current!r}")
    touched = {c[0] for c in changes}
    errors = []
    for pid in data:
        for path, r in records(data, pid):
            if path not in touched:
                continue
            for cue in r["words"]:
                if not verbatim(r["en"], cue):
                    errors.append(f"{path} cue not verbatim: {cue!r}")
            if r["idea"].strip() == r["vi"].strip():
                errors.append(f"{path} idea == vi")
            if r["structure"].strip() == r["en"].strip():
                errors.append(f"{path} structure == en")
    print(f"changes={len(changes)} touched_records={len(touched)} "
          f"errors={len(errors)} unmatched={len(unmatched)}")
    for e in errors + unmatched:
        print("ERR", e, file=sys.stderr)
    if errors or unmatched:
        return 1
    if args.dry_run:
        print("dry-run: no write")
    elif changes:
        SRC.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                       encoding="utf-8")
        print(f"wrote {SRC}")
    else:
        print("no changes (idempotent no-op)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
