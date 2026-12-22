#!/usr/bin/env python3
"""Round 39 HAND-EDIT fixer — source 2025 only (2025.json), base bcbe3e3.

Owner order: rules ONLY scan candidates; every final string below was
hand-written per record. No text generation: literal exact replacements
keyed by prompt + exact old EN + exact old cue; each new cue is a
verbatim substring of that record's EN (asserted). Where a completed
cue wholly contains another cue in the same record, the contained
duplicate subset cue is dropped (counted). Idempotent: second run
reports zero changes. No commit/push/overlay/JS.

BLOCKING (E alt-route sample .r33e + A stance sample .r33a):
- de59 completely_disagree conclusion: VI/idea dropped "completely"
  entirely (and the learning-about-the-past scope); restored
  "hoan toan khong dong y ... trong viec tim hieu cach con nguoi
  song trong qua khu" in VI and idea (1 copy in 2025.json).
  TAB4/OVERLAY SYNC NOTE for integrator: any overlay/Tab4 copy of
  this conclusion VI/idea must take the same restored text.
- de57 cue cut coordinated object: "turn environmental targets into
  binding permits" -> "..., inspections and penalties".
- de84 cue cut final list item: "make decisions about budgeting,
  saving, borrowing" -> "..., and everyday spending" (all copies).
- de97 garbled fragments: "qualifications later" -> "pursue further
  qualifications later"; "student's education permanently" ->
  "ending a student's education permanently".
- de38 cue cut in-which complement: "Redesigning high-risk junctions
  reduces situations" -> "reduces situations in which a small
  mistake can produce a severe crash" (all copies).
- de106 cue cut than-complement: "have fewer children" -> "have
  fewer children than they intended".
- de95 cue cut of-complement: "remain essential parts" -> "remain
  essential parts of protecting that person's health".

Corpus scans 2025 (scratch ~/workspace/.r39h25/scan-*.txt), hand-read:
- Coordinated-object/list-final-item cut: broad continuation scan
  3027 raw / 1691 uniq, narrowed list-continuation scan 218 raw /
  128 uniq hand-read. True truncated lists (cue carries 2+ list
  items or a verb+list and stops before the final item) hand-
  completed; single-item NP cues (e.g. "clean water" alone in other
  records, "venue hire" is completed here only where the cue was the
  list head in a cost list) and clause continuations left alone.
- Mandatory complement cut: next-word scans than 85/47 uniq, of
  42/23, in-which 7/4, without 112/77, from 83/47, noun-of 6,
  comparative-no-than 303/175 — all hand-read. Completed where the
  comparative/noun/verb head inside the cue requires the complement
  (than/of/in-which), where away/far/different/remove requires
  from, or where a focal without-negation reverses the gist if cut.
  Adjunct without/from PPs and NP cues whose comparative sits
  outside the cue left unchanged.
- Fragment noun+adverb/adjective: short-cue-ends-adverb 143/89 and
  noun+adjective 44/29 hand-read; true fragments completed with the
  governing verb/complement (de2, de16, de18, de38, de48, de85,
  de97). Verb+adverb and predicative patterns left unchanged.
- Cue spliced across clauses: subordinator scan 48/26, comma-
  conjunction 39/11, semicolon/colon 0 — hand-read; true splices
  completed (de35 so...that, de67 waiting until, de88 until the
  teacher, de97 would not suit some teenagers, de106 until their
  income is stable). Elliptical "those who do not" (de42) and the
  complete comparative "as reliably as, or more reliably than, a
  degree" (de66) left unchanged.
- VI intro/conclusion degree: largely/completely in EN intro/
  conclusion vs VI — completely missing 1 (de59, fixed), largely
  missing exact "phan lon" 3 (de23 "chu yeu", de54 x2 "nhin chung"
  both convey largely; left unchanged, recorded as skipped minor).
  Idea summaries omitting degree (42) skipped: VI/EN carry degree.
- Label mis-gist: 1442 route labels; overlap scan label-vs-body
  plus shortest labels hand-read. de13 largely_agree body1 primary
  label still described the pre-r38 body ("cities cannot function
  however beautiful") — rewritten to the capped-budget gist.
  de59 duplicate identical cue x3 deduped. de106 default body2 primary label was vague ("xa hoi va gia
  dinh") — sharpened to ageing/pensions/family. Sampled alt-route
  labels (de57/de84/de97/de38/de95) match their routes; unchanged.
- Cue not verbatim (case only): 7 raw / 4 uniq (de47, de103, de104,
  de113 sentence-initial capitalisation) — skipped, overlay/Tab3
  case handling, not a constituent cut.

Result from base: 183 literal cue edits + 2 field edits + 2 label
edits = 317 changes over 314 touched paths (311 records words,
1 record vi+idea, 2 route labels; 83 contained subset cues
dropped). Post-scan: next-of / next-in-which / noun-of /
degree-VI-completely candidates 0; next-than 47->8 uniq (rest NP
cues with comparative outside the cue, plus de94 long comparative
left for length), next-from 47->35, next-without 77->68 (adjuncts).

OVERLAY SYNC NOTES for integrator: (1) de59 conclusion VI/idea as
above; (2) every cue completion below must sync to overlay/Tab3
copies of the same record, including dropped subset cues;
(3) de13/de106 route labels sync to any overlay label copy.
"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "2025.json"

# (prompt, exact EN, {field: hand-written new})
FIELD_EDITS = [
 ("de59",
  "I completely disagree that films and recordings are generally better than written documents for learning about how people lived in the past, because historical understanding depends on source criticism and multiple perspectives rather than audiovisual appeal alone.",
  {"vi": "Tôi hoàn toàn không đồng ý rằng phim và bản ghi hình nhìn chung tốt hơn tư liệu viết trong việc tìm hiểu cách con người sống trong quá khứ, vì hiểu biết lịch sử phụ thuộc vào kiểm chứng nguồn và so sánh nhiều góc nhìn chứ không chỉ sức hấp dẫn nghe nhìn.",
   "idea": "Khép lập luận: hoàn toàn không đồng ý phim và bản ghi hình tốt hơn tư liệu viết để tìm hiểu đời sống quá khứ; hiểu biết lịch sử cần kiểm chứng nguồn và nhiều góc nhìn"}),
 ("de59",
  "More importantly, films and video records make settings, activities and social interaction visible, helping learners understand how people lived in the past.",
  {"words": ["make settings, activities and social interaction visible"]}),
]

# (prompt, stance, body, route, exact old label, hand-written new label)
LABEL_EDITS = [
 ("de13", "largely_agree", "body1", "primary",
  "Chính — các thành phố không thể vận hành hiệu quả bất kể trông chúng đẹp đến đâu",
  "Chính — ngân sách nghệ thuật có trần chạy song song với tài trợ được bảo vệ cho dịch vụ thiết yếu"),
 ("de106", "default", "body2", "primary",
  "Chính — xã hội và gia đình",
  "Chính — già hóa dân số, áp lực lương hưu và đời sống gia đình"),
]

# (prompt, exact EN, exact old cue, hand-written completed cue)
CUE_EDITS = [
 ('de57', 'National authorities can turn environmental targets into binding permits, inspections and penalties for facilities operating within their jurisdiction.', 'turn environmental targets into binding permits', 'turn environmental targets into binding permits, inspections and penalties'),
 ('de84', 'Young adults must make decisions about budgeting, saving, borrowing, and everyday spending soon after leaving school.', 'make decisions about budgeting, saving, borrowing', 'make decisions about budgeting, saving, borrowing, and everyday spending'),
 ('de97', 'That progress can make it easier to understand payslips, compare prices and pursue further qualifications later.', 'qualifications later', 'pursue further qualifications later'),
 ('de97', 'That intervention can prevent a temporary family difficulty from ending a student’s education permanently.', 'student’s education permanently', 'ending a student’s education permanently'),
 ('de38', 'Redesigning high-risk junctions reduces situations in which a small mistake can produce a severe crash.', 'Redesigning high-risk junctions reduces situations', 'reduces situations in which a small mistake can produce a severe crash'),
 ('de106', 'When delayed first births lead some households to have fewer children than they intended, the age distribution of society can shift over time.', 'have fewer children', 'have fewer children than they intended'),
 ('de95', "For example, an active person with an inherited heart disorder may need specialist treatment, yet regular activity and a balanced diet remain essential parts of protecting that person's health.", 'remain essential parts', "remain essential parts of protecting that person's health"),
 ('de10', 'Studying a range of subjects cultivates critical thinking, creativity, and the ability to connect ideas across domains.', 'critical thinking, creativity', 'critical thinking, creativity, and the ability to connect ideas across domains'),
 ('de43', 'Residents of suburban areas often enjoy private gardens, quieter neighbourhoods, and stronger social bonds with neighbours.', 'private gardens, quieter neighbourhoods', 'private gardens, quieter neighbourhoods, and stronger social bonds with neighbours'),
 ('de65', 'However, I largely disagree that work is the most important element in life, as health, relationships, and personal values are equally or more essential.', 'health, relationships', 'health, relationships, and personal values'),
 ('de65', 'Health, relationships, and personal values are equally or more essential.', 'Health, relationships', 'Health, relationships, and personal values'),
 ('de65', 'Investing time in these non-work roles gives people belonging, contribution, and identity that do not depend on career status.', 'belonging, contribution', 'belonging, contribution, and identity'),
 ('de68', 'Many released prisoners return to crime out of desperation, having no housing, employment, or social connections.', 'housing, employment', 'housing, employment, or social connections'),
 ('de71', 'By promoting electric vehicles, public transport, and urban planning that reduces car dependence, governments can cut overall emissions more effectively.', 'electric vehicles, public transport', 'electric vehicles, public transport, and urban planning'),
 ('de98', 'While science can measure physical phenomena, it cannot fully express love, grief, joy, or the complexity of the human condition.', 'cannot fully express love, grief, joy', 'cannot fully express love, grief, joy, or the complexity of the human condition'),
 ('de2', 'For example, a game of tag requires children to judge distance, change direction and react quickly to other players’ movements.', 'judge distance', 'judge distance, change direction and react quickly'),
 ('de9', 'For example, a cold country might import citrus fruit that cannot ripen outdoors there, while still producing its own potatoes, grains and vegetables.', 'producing its own potatoes', 'producing its own potatoes, grains and vegetables'),
 ('de14', 'Residents would have fewer places for exercise, relaxation and informal social contact, especially in neighbourhoods with little other public space.', 'fewer places for exercise', 'fewer places for exercise, relaxation and informal social contact'),
 ('de16', 'When plans change unexpectedly, they must compare options, solve problems and make decisions without immediate help from family.', 'must compare options', 'must compare options, solve problems and make decisions'),
 ('de16', 'Making such trade-offs requires weighing immediate safety, costs and future commitments together.', 'weighing immediate safety', 'weighing immediate safety, costs and future commitments together'),
 ('de18', 'No child can learn cooperation, conflict resolution and emotional intelligence from a screen alone; those skills require daily interaction with peers under adult supervision.', 'can learn cooperation', 'can learn cooperation, conflict resolution and emotional intelligence'),
 ('de19', 'These contacts can shorten the time needed to verify information, coordinate responsibilities and negotiate a feasible response.', 'verify information', 'verify information, coordinate responsibilities and negotiate a feasible response'),
 ('de20', 'For example, a hospital director deciding between two services might examine patient demand, staffing capacity and treatment outcomes before investing.', 'examine patient demand', 'examine patient demand, staffing capacity and treatment outcomes'),
 ('de39', 'Without a clear requirement, some beginners may postpone practising observation, braking and safe positioning in traffic.', 'postpone practising observation', 'postpone practising observation, braking and safe positioning in traffic'),
 ('de46', 'Digital-forensic tools can compare access logs, device records and timestamps to test whether an account was used during an offence.', 'compare access logs', 'compare access logs, device records and timestamps'),
 ('de47', "When costs are controlled, events create jobs, boost tourism and attract foreign investment while showcasing the nation's culture to a global audience.", 'create jobs', 'create jobs, boost tourism and attract foreign investment'),
 ('de47', 'Guests attending a tournament, for instance, might return for a longer trip after discovering local museums, markets and nearby attractions.', 'discovering local museums', 'discovering local museums, markets and nearby attractions'),
 ('de50', 'Digital books can adapt to readers through adjustable type, search functions and audio support where devices are accessible.', 'through adjustable type', 'through adjustable type, search functions and audio support'),
 ('de51', 'More importantly, advertising can connect people with useful goods, services and information that they might otherwise struggle to find or access.', 'people with useful goods', 'people with useful goods, services and information'),
 ('de54', 'Increasing business and cultural contact should be welcomed for its economic and social gains, provided countries also protect local languages, traditions and cultural institutions from avoidable loss.', 'protect local languages', 'protect local languages, traditions and cultural institutions from avoidable loss'),
 ('de56', 'Such findings can help governments redesign education, welfare and healthcare programmes around the needs of their intended users.', 'can help governments redesign education', 'can help governments redesign education, welfare and healthcare programmes'),
 ('de59', 'Moving images place buildings, tools and ordinary activities in a visible setting, making their practical relationships easier to understand.', 'Moving images place buildings', 'Moving images place buildings, tools and ordinary activities in a visible setting'),
 ('de60', 'Although students need different levels of support, I disagree that schools should not require all children to learn a foreign language merely because some lack a natural ability for languages; foreign-language study should remain compulsory for all, with accessible instruction, adapted goals and appropriate support.', 'accessible instruction', 'accessible instruction, adapted goals and appropriate support'),
 ('de60', 'Foreign-language study should therefore remain compulsory for all pupils in the common curriculum, with accessible instruction, adapted goals and appropriate support, even though some pupils lack a natural ability for languages.', 'accessible instruction', 'accessible instruction, adapted goals and appropriate support'),
 ('de66', 'Outside regulated fields, however, employers often judge portfolios, experience and results rather than certificates.', 'judge portfolios', 'judge portfolios, experience and results'),
 ('de78', 'Such exchanges require listeners to adapt to hesitation, tone and immediate questions rather than compose every reply in advance.', 'require listeners to adapt to hesitation', 'require listeners to adapt to hesitation, tone and immediate questions'),
 ('de83', 'For example, a child who repeatedly sees the same fast-food brand in videos may recognise it in a food court, yet the family still chooses where to eat by price, queues and what the parents judge suitable.', 'chooses where to eat by price', 'chooses where to eat by price, queues and what the parents judge suitable'),
 ('de83', 'Before buying a laptop, for example, a shopper may check repairability, warranty terms and performance rather than choosing the funniest commercial.', 'check repairability', 'check repairability, warranty terms and performance'),
 ('de84', 'Repeated exercises of this kind build transferable habits of checking fees, prioritising needs and considering future obligations.', 'build transferable habits of checking fees', 'build transferable habits of checking fees, prioritising needs and considering future obligations'),
 ('de85', 'Because they must rely on others to read contracts, bills and official letters, these adults have less independence and may withdraw from decisions that affect their own lives.', 'rely on others to read contracts', 'rely on others to read contracts, bills and official letters'),
 ('de86', 'University systems are expensive to staff, equip and expand, especially when enrolment rises after fees are removed.', 'expensive to staff', 'expensive to staff, equip and expand'),
 ('de91', 'I completely disagree that city centres should be made largely car-free because substantial restrictions can reduce accessibility for essential users and may simply displace traffic, pollution and commercial activity to surrounding areas.', 'displace traffic', 'displace traffic, pollution and commercial activity'),
 ('de93', 'Space research has shaped many everyday technologies, including satellite navigation, satellite communication and more accurate weather forecasting.', 'satellite navigation', 'satellite navigation, satellite communication and more accurate weather forecasting'),
 ('de93', 'Satellite navigation, weather monitoring and some long-distance communications depend partly on investment in space infrastructure and engineering.', 'Satellite navigation', 'Satellite navigation, weather monitoring and some long-distance communications'),
 ('de96', 'Introducing AI systems can also create specialised tasks in quality assurance, monitoring and staff training as workflows change.', 'quality assurance', 'quality assurance, monitoring and staff training'),
 ('de103', 'That maturity can help them settle into university life, manage deadlines and cope with living away from home.', 'settle into university life', 'settle into university life, manage deadlines and cope with living away from home'),
 ('de104', 'By discussing workloads, teamwork and schedules, employers can identify potential mismatches while applicants decide whether the job suits them.', 'discussing workloads', 'discussing workloads, teamwork and schedules'),
 ('de108', 'Coordinated action therefore depends on governments sharing data, money and technology before a crisis peaks.', 'sharing data', 'sharing data, money and technology'),
 ('de112', 'Strong research skills also support innovation in medicine, energy and technology, which drives national development.', 'support innovation in medicine', 'support innovation in medicine, energy and technology'),
 ('de112', 'The humanities, languages and arts develop critical thinking, communication and understanding of society.', 'critical thinking', 'critical thinking, communication and understanding of society'),
 ('de112', 'The humanities, arts and languages develop critical thinking, creativity and communication that science alone cannot provide.', 'critical thinking', 'critical thinking, creativity and communication'),
 ('de113', 'Age-related and inherited illnesses may require medication, rehabilitation and specialist monitoring over many years.', 'require medication', 'require medication, rehabilitation and specialist monitoring'),
 ('de114', 'Schools should teach study skills, time management and independent learning before students leave.', 'study skills', 'study skills, time management and independent learning'),
 ('de115', 'As incomes rise, diets often shift towards more animal products, which require more land, water and feed than plant foods.', 'more land', 'more land, water and feed than plant foods'),
 ('de115', 'Strengthening local storage, transport and crop resilience can reduce losses before food reaches consumers, improving effective supply.', 'Strengthening local storage', 'Strengthening local storage, transport and crop resilience'),
 ('de3', 'For example, a medical school cannot expand student numbers safely without enough specialist lecturers, laboratories and supervised hospital placements.', 'specialist lecturers', 'specialist lecturers, laboratories and supervised hospital placements'),
 ('de3', 'Shifting a larger share of funding towards vocational training could therefore leave universities with relatively less for the specialist lecturers, laboratories and placements that essential professional programmes require, putting training capacity and quality at risk.', 'relatively less for the specialist lecturers', 'relatively less for the specialist lecturers, laboratories and placements'),
 ('de32', "For example, a regional athletics league may rely on a large company's promotional fees to pay for venue hire, coaching and travel to away fixtures.", 'venue hire', 'venue hire, coaching and travel to away fixtures'),
 ('de35', 'Successful tourism also induces more tourism: a destination marketed as well preserved attracts further visitors, flights and building, so total pressure on water, land and residents grows rather than falls.', 'total pressure on water', 'total pressure on water, land and residents'),
 ('de53', 'The families least able to buy substitutes therefore lose clean water, fertile soil and stable weather first.', 'clean water', 'clean water, fertile soil and stable weather'),
 ('de53', 'Existing wealth, land and public revenue can be redirected through taxation, land reform and universal services to those who lack food, housing and healthcare.', 'Existing wealth', 'Existing wealth, land and public revenue'),
 ('de58', 'Including credible reports of successful solutions, recovery and community action gives audiences a more complete picture of reality rather than a purely negative one.', 'successful solutions', 'successful solutions, recovery and community action'),
 ('de59', 'Personal letters, diaries and local records can preserve experiences that large commercial productions have little incentive to include.', 'Personal letters', 'Personal letters, diaries and local records'),
 ('de59', 'Reading several such accounts reveals differences in work, family life and social expectations that disappear when a period is portrayed through one famous figure.', 'differences in work', 'differences in work, family life and social expectations'),
 ('de61', 'Employment can provide financial stability, purpose and career opportunities that unemployment does not guarantee.', 'financial stability', 'financial stability, purpose and career opportunities'),
 ('de63', 'On balance, the amount of time children spend watching television has the greater influence on their behaviour because excessive viewing displaces sleep, exercise and social interaction, even though content quality still matters.', 'excessive viewing displaces sleep', 'excessive viewing displaces sleep, exercise and social interaction'),
 ('de65', 'More importantly, work can combine income with a sense of purpose, identity and social contribution.', 'sense of purpose', 'sense of purpose, identity and social contribution'),
 ('de74', 'Overall, ambition is important because it sustains goals and effort, and it is positive when it drives achievement without overriding ethics, empathy and respect for others.', 'achievement without overriding ethics', 'achievement without overriding ethics, empathy and respect for others'),
 ('de75', 'Effective teaching matters because a teacher who sequences input, checks understanding and gives targeted feedback can create frequent, purposeful practice for the whole class, and much further practice can happen outside the classroom.', 'sequences input', 'sequences input, checks understanding and gives targeted feedback'),
 ('de88', 'Although technology will continue to change education, I largely disagree that face-to-face classroom teaching will disappear by 2050, because supervised practice, social learning and personal support will still give it an important role.', 'supervised practice', 'supervised practice, social learning and personal support'),
 ('de88', 'Some subjects still depend on physical facilities, equipment and direct supervision that online learning cannot fully reproduce.', 'physical facilities', 'physical facilities, equipment and direct supervision'),
 ('de91', 'Admittedly, centres with fewer cars can improve air quality, safety and the quality of public space.', 'air quality', 'air quality, safety and the quality of public space'),
 ('de100', 'Together, overcrowded housing, long commutes and stretched services leave many residents with chronic stress, poor health and a declining standard of living.', 'overcrowded housing', 'overcrowded housing, long commutes and stretched services'),
 ('de101', 'Differences in effort often reflect personal goals, financial pressures and family expectations; working hard can be valuable, but it is not always beneficial when excessive demands damage health or prevent adequate rest.', 'reflect personal goals', 'reflect personal goals, financial pressures and family expectations'),
 ('de111', 'Flexible schedules, compressed workweeks and childcare support would help people arrange work around family needs.', 'Flexible schedules', 'Flexible schedules, compressed workweeks and childcare support'),
 ('de112', 'The humanities, languages and arts develop critical thinking, communication and understanding of society.', 'The humanities', 'The humanities, languages and arts'),
 ('de112', 'The humanities, arts and languages develop critical thinking, creativity and communication that science alone cannot provide.', 'The humanities', 'The humanities, arts and languages'),
 ('de43', 'For example, a district of flats built around a railway station can house many residents within walking distance of trains, shops and a park.', 'within walking distance of trains', 'within walking distance of trains, shops and a park'),
 ('de46', 'For example, after a hospital suffers a ransomware attack, encrypted messages and anonymised payment routes can make it difficult for investigators to identify those responsible.', 'ransomware attack', 'ransomware attack, encrypted messages and anonymised payment routes'),
 ('de50', "Digital and printed texts therefore serve different strengths: digital formats suit rapid access and search, while print still plays an important role in sustained reading, preservation and some readers' needs.", 'important role in sustained reading', "important role in sustained reading, preservation and some readers' needs"),
 ('de50', 'Digital texts should be the main format where portability, search and rapid access matter, while printed books should remain available for sustained reading, preservation and readers who benefit from a physical format.', 'remain available for sustained reading', 'remain available for sustained reading, preservation and readers who benefit'),
 ('de52', 'Weighed against the access to services, work and information that the same devices provide, this mitigable displacement does not make the disadvantages greater than the advantages.', 'access to services', 'access to services, work and information'),
 ('de83', 'By using emotional appeal, colours and celebrity endorsement, advertisements create powerful subconscious associations with products.', 'emotional appeal', 'emotional appeal, colours and celebrity endorsement'),
 ('de112', 'Medicine, clean energy, food production and digital technology all need people trained in science.', 'clean energy', 'clean energy, food production and digital technology'),
 ('de3', 'Governments should nevertheless spend more on vocational training than on university education because many employers need job-ready technical workers.', 'spend more on vocational training', 'spend more on vocational training than on university education'),
 ('de3', 'Governments should spend more on vocational training than on university education because many employers need job-ready technical workers.', 'spend more on vocational training', 'spend more on vocational training than on university education'),
 ('de3', 'These programmes also offer faster pathways to employment than lengthy academic degrees.', 'faster pathways to employment', 'faster pathways to employment than lengthy academic degrees'),
 ('de3', 'While I acknowledge that university education remains essential for certain advanced professions, I largely agree that governments should spend more on skills and vocational training for practical work than on university education, because it directly addresses practical labour-market needs.', 'skills and vocational training for practical work', 'more on skills and vocational training for practical work than on university education'),
 ('de3', 'Governments should spend more on vocational training for practical work than on university education because it directly addresses practical labour-market needs, even though university education remains essential for certain advanced professions. I largely agree that governments should spend more on vocational training for practical work than on university education.', 'vocational training for practical work', 'more on vocational training for practical work than on university education'),
 ('de3', 'Vocational training should not receive more funding than university education, because university funding supports both advanced professional training and long-term research. I completely disagree that vocational training should receive more funding than university education.', 'should not receive more funding', 'should not receive more funding than university education'),
 ('de8', 'Children should not normally spend more time studying than on physical activities, although a slight, temporary increase in study time can be justified before examinations. I largely disagree that children should normally spend more time studying than on physical activities.', 'time studying', 'spend more time studying than on physical activities'),
 ('de8', 'I completely disagree that children should spend more time studying than on physical activities, because physical activity is essential for well-rounded development and can also support classroom concentration.', 'more time studying', 'more time studying than on physical activities'),
 ('de12', 'This encourages customers to replace products sooner than they would if they assessed the condition and usefulness of what they own.', 'replace products sooner',
  'replace products sooner than they would if they assessed '
  'the condition and usefulness of what they own'),
 ('de16', 'Between finishing school and beginning a degree, some young people take a job while others travel; some people believe work experience is more useful for adult life than travel.', 'more useful for adult life', 'more useful for adult life than travel'),
 ('de36', "For example, a false report that a local school will close may spread through a parents' messaging group before anyone checks with the school, and the correction may reach far fewer people than the original rumour.", 'reach far fewer people', 'reach far fewer people than the original rumour'),
 ('de44', 'Affordable community programmes can make regular physical activity easier to sustain than occasional exercise undertaken alone.', 'make regular physical activity easier to sustain', 'make regular physical activity easier to sustain than occasional exercise undertaken alone'),
 ('de52', 'When messages arrive during meals, meetings or family time, attention is divided and people who are physically present may receive less consideration than absent contacts.', 'may receive less consideration', 'may receive less consideration than absent contacts'),
 ('de53', 'Growth itself finances the research and equipment that make each unit of output cleaner than the last.', 'make each unit of output cleaner', 'make each unit of output cleaner than the last'),
 ('de57', 'National action tends to be more directly effective and responsive than distant international mandates.', 'directly effective and responsive', 'more directly effective and responsive than distant international mandates'),
 ('de66', 'Skilled trades, digital careers, and entrepreneurship often provide faster and more rewarding paths than traditional university routes.', 'provide faster and more rewarding paths', 'provide faster and more rewarding paths than traditional university routes'),
 ('de70', 'A household that earns a little more could therefore lose its home and end up worse off than before, which discourages people from improving their circumstances.', 'end up worse off', 'end up worse off than before'),
 ('de71', 'Until alternatives exist, discouraging optional flights is a more workable substitute than restricting the car journeys people are locked into.', 'a more workable substitute', 'a more workable substitute than restricting the car journeys'),
 ('de72', 'Bad examples do cause real harm, but they are the minority case: misconduct typically brings public criticism, lost sponsors or legal consequences, which teach most young followers to separate the achievement they admire from the behaviour they should reject, so the motivating effect reaches far more young people than the imitation of misconduct does.', 'far more young people', 'far more young people than the imitation of misconduct does'),
 ('de77', 'Private developers can then add housing supply faster than public construction alone, while government incentives can steer new projects towards affordability.', 'add housing supply faster', 'add housing supply faster than public construction alone'),
 ('de79', 'Bicycles occupy less road and parking space than cars while making physical movement part of a normal journey.', 'less road and parking space', 'less road and parking space than cars'),
 ('de80', 'For example, a large household may choose to use more water than a single resident, so an identical rigid quota would not reflect how each household uses water as it likes.', 'choose to use more water', 'choose to use more water than a single resident'),
 ('de93', 'Housing, healthcare and poverty reduction are simply more beneficial uses of the money than developing technology for space exploration.', 'more beneficial uses of the money', 'more beneficial uses of the money than developing technology for space exploration'),
 ('de96', 'Nevertheless, rapid AI adoption is a negative development because it eliminates routine jobs faster than workers can enter new roles.', 'eliminates routine jobs faster', 'eliminates routine jobs faster than workers can enter new roles'),
 ('de96', 'Overall, this is a negative development: although AI raises productivity, it is displacing workers faster than many can retrain, so realistic support for displaced workers is necessary to limit unemployment and inequality, but the need for such support does not make the overall change positive.', 'displacing workers faster', 'displacing workers faster than many can retrain'),
 ('de97', 'Learners who gain skills in this way can enter the workforce with both a qualification and practical experience, making them more attractive to employers than school-leavers with neither.', 'more attractive to employers', 'more attractive to employers than school-leavers with neither'),
 ('de99', 'Rent, food, utilities, and transport can make living expenses far higher than they would be in the family home.', 'make living expenses far higher', 'make living expenses far higher than they would be in the family home'),
 ('de102', 'On balance, although advertising can encourage dissatisfaction, its possible economic benefits carry greater weight than that social harm because it can stimulate economic growth and sustain modern market economies.', 'carry greater weight', 'carry greater weight than that social harm'),
 ('de110', 'For example, residents of a block without a shared courtyard may have fewer casual encounters than neighbours who regularly meet in a communal garden.', 'fewer casual encounters', 'fewer casual encounters than neighbours who regularly meet in a communal garden'),
 ('de112', 'Some people believe science education should receive more government investment than other subjects to promote national development.', 'more government investment', 'more government investment than other subjects'),
 ('de112', 'That need can be met by funding actual costs, without giving science a permanently larger share than every other subject.', 'permanently larger share', 'permanently larger share than every other subject'),
 ('de112', 'In conclusion, I completely agree that science education should receive a larger share of government investment than other subjects.', 'larger share of government investment', 'larger share of government investment than other subjects'),
 ('de112', 'I completely disagree that science education should receive more investment than other subjects.', 'more investment', 'more investment than other subjects'),
 ('de70', 'For example, a parent just above the threshold might lose housing assistance while a neighbour earning slightly less retains it.', 'neighbour earning slightly',
  'neighbour earning slightly less retains it'),
 ('de5', 'In many countries, people are buying a wider and wider range of goods for the home, from televisions to microwave ovens and rice cookers.', 'buying a wider and wider range', 'buying a wider and wider range of goods for the home'),
 ('de6', 'Supermarkets and food delivery services increasingly wrap products in multiple layers of plastic for convenience and hygiene.', 'wrap products in multiple layers', 'wrap products in multiple layers of plastic'),
 ('de9', 'Because harvests in different regions fall at different times of year, shipments from abroad can arrive when local supplies are out of season.', 'fall at different times', 'fall at different times of year'),
 ('de10', 'This adaptability can reduce the risk of becoming trapped in a narrow role when industries change.', 'the risk', 'reduce the risk of becoming trapped in a narrow role'),
 ('de12', 'More importantly, the main purpose of advertising is to increase sales of products people do not genuinely need, rather than simply to inform buyers.', 'increase sales', 'increase sales of products people do not genuinely need'),
 ('de13', 'More importantly, public artworks certainly contribute to the aesthetic appeal and cultural identity of a city.', 'aesthetic appeal and cultural identity', 'aesthetic appeal and cultural identity of a city'),
 ('de13', 'Public artworks certainly contribute to the aesthetic appeal and cultural identity of a city.', 'aesthetic appeal and cultural identity', 'aesthetic appeal and cultural identity of a city'),
 ('de35', 'I completely agree that it is impossible to be a responsible tourist: travelling itself damages the environment of the places visited, and no visitor can control or verify the full cultural and environmental effects of the services they buy.', 'control or verify the full cultural and environmental effects', 'full cultural and environmental effects of the services they buy'),
 ('de36', 'Print newspapers and television bulletins are losing audiences to online sources of world news.', 'losing audiences to online sources', 'losing audiences to online sources of world news'),
 ('de39', 'Protected intersections reduce the number of points where turning vehicles and bicycles must cross one another.', 'reduce the number', 'reduce the number of points where turning vehicles and bicycles must cross'),
 ('de41', 'Such research can deepen public understanding of the past, correcting simplified stories and revealing connections that a display of objects alone could not show.', 'deepen public understanding', 'deepen public understanding of the past'),
 ('de46', 'What matters is whether crime-prevention tools and legal safeguards can keep pace with the new forms of online offending that the same technologies make possible.', 'can keep pace with the new forms', 'can keep pace with the new forms of online offending'),
 ('de47', 'I believe that the negative effects of hosting an international sporting event are more significant than its benefits.', 'negative effects', 'negative effects of hosting an international sporting event'),
 ('de50', 'Such books can therefore connect generations, allowing children to discover the tastes and stories of the family members who owned them before.', 'discover the tastes and stories', 'discover the tastes and stories of the family members'),
 ('de56', 'For example, scholars may record an endangered local language alongside oral accounts of migration and everyday customs.', 'local language alongside oral accounts', 'oral accounts of migration and everyday customs'),
 ('de65', 'Admittedly, health, relationships and personal values remain important sources of meaning.', 'remain important sources', 'remain important sources of meaning'),
 ('de66', 'On balance, university remains the best route to success in general: alternatives can work, and occasionally work brilliantly, but none matches the combination of knowledge, credentials and networks a degree provides.', 'none matches the combination', 'none matches the combination of knowledge, credentials and networks'),
 ('de80', 'Supporters of strict government control of water use argue that governments should strictly control the use of fresh water, as consumption without limits threatens long-term sustainability.', 'strict government control', 'strict government control of water use'),
 ('de98', 'Artworks often preserve how communities interpret their past, not simply a record of what happened.', 'a record', 'a record of what happened'),
 ('de108', "Today's problems are larger in scale, but scale alone does not raise the importance of goodwill above the survival questions diplomacy has always decided.", 'raise the importance', 'raise the importance of goodwill'),
 ('de109', 'Elderly people may therefore receive too little company and help, which can increase loneliness and the risk of unnoticed health problems.', 'increase loneliness and the risk', 'increase loneliness and the risk of unnoticed health problems'),
 ('de112', 'A school laboratory might help pupils compare water samples and design a small study of pollution near their community.', 'help pupils compare water samples and design a small study', 'design a small study of pollution near their community'),
 ('de11', 'Taxation is essential for funding public services and maintaining social stability, so people should not keep all the money they earn without paying tax to the state.', 'keep all the money they earn', 'keep all the money they earn without paying tax to the state'),
 ('de45', 'Reliable bus routes can also help children from families without a car attend school regularly, so transport is less likely to determine whether some children attend regularly.', 'help children from families', 'help children from families without a car attend school regularly'),
 ('de58', 'When audiences repeatedly encounter alarming headlines without hearing about progress, some may become anxious or emotionally exhausted.', 'audiences repeatedly encounter alarming headlines', 'audiences repeatedly encounter alarming headlines without hearing about progress'),
 ('de66', 'For example, nobody may practise as a doctor without completing medical school and its supervised training.', 'practise as a doctor', 'practise as a doctor without completing medical school'),
 ('de84', 'This trade-off would be hard to justify if pupils merely memorised definitions without using them in decisions.', 'pupils merely memorised definitions', 'pupils merely memorised definitions without using them in decisions'),
 ('de86', 'When those services remain underfunded, students can gain formal access without receiving adequate teaching conditions.', 'gain formal access', 'gain formal access without receiving adequate teaching conditions'),
 ('de95', 'Something essential is indispensable, yet many people live long lives without a carefully healthy diet or regular exercise.', 'live long lives', 'live long lives without a carefully healthy diet or regular exercise'),
 ('de104', 'Someone may describe leading a successful team project without explaining which tasks they personally completed.', 'successful team project', 'successful team project without explaining which tasks they personally completed'),
 ('de104', 'For example, an applicant may deliver a rehearsed account of a successful team project without explaining what they personally contributed.', 'account of a successful team project', 'account of a successful team project without explaining what they personally contributed'),
 ('de24', 'Some patients may therefore undergo further operations or face continuing dissatisfaction without resolving the insecurity that led them to seek surgery in the first place.', 'continuing dissatisfaction', 'continuing dissatisfaction without resolving the insecurity'),
 ('de55', 'For example, a densely populated country where families have farmed small plots for generations may need different land rules from a sparsely populated country where large farms are the norm.', 'different land rules', 'different land rules from a sparsely populated country'),
 ('de83', 'For instance, someone searching for running shoes may first investigate a prominently advertised brand, but a poor fit or high price will normally remove it from contention.', 'poor fit or high price will normally remove it', 'poor fit or high price will normally remove it from contention'),
 ('de89', 'A targeted bypass can divert freight and through-traffic away from streets that also serve shops and homes.', 'freight and through-traffic away', 'freight and through-traffic away from streets'),
 ('de100', 'Developing jobs and services in smaller cities and rural areas can spread demand away from the largest cities, where housing and transport are overloaded.', 'spread demand away', 'spread demand away from the largest cities'),
 ('de105', 'Online collections remove the travel cost that prevents many people from seeing objects held far from their homes.', 'seeing objects held far', 'seeing objects held far from their homes'),
 ('de87', 'A new employee working entirely from home may find it harder to learn workplace norms or build a professional network.', 'working entirely', 'working entirely from home'),
 ('de112', 'When music and drama disappear from a timetable to fund extra science, for instance, pupils lose talents that no laboratory can replace.', 'music and drama disappear', 'music and drama disappear from a timetable'),
 ('de114', 'Independent learning means students must plan reading, coursework and revision themselves, with less daily direction from teachers.', 'less daily direction', 'less daily direction from teachers'),
 ('de50', 'Reading without interruption in this way may help readers remember more of what they read and follow a long argument from start to finish.', 'follow a long argument', 'follow a long argument from start to finish'),
 ('de94', 'However, I largely agree that the money would be better spent encouraging children to participate in sport from an early age, as this delivers broader public benefits.', 'encouraging children to participate in sport', 'encouraging children to participate in sport from an early age'),
 ('de94', 'I completely agree that the large sums some countries spend preparing athletes for the Olympic Games or the FIFA World Cup would be better spent encouraging children to participate in sport from an early age, because that use removes barriers for far more children.', 'encouraging children to participate in sport', 'encouraging children to participate in sport from an early age'),
 ('de94', 'While I acknowledge that elite sports bring national pride and international recognition, I largely agree that the money would be better spent encouraging children to participate in sport from an early age, as this delivers broader and more lasting public benefits.', 'participate in sport', 'participate in sport from an early age'),
 ('de38', 'An age rule prevents the riskiest journeys from happening at all, rather than punishing unsafe behaviour after it occurs.', 'riskiest journeys', 'riskiest journeys from happening at all'),
 ('de2', 'A digital strategy game can make the effects of a decision visible immediately, giving children a chance to compare the outcome with what they had predicted.', 'decision visible immediately', 'make the effects of a decision visible immediately'),
 ('de18', 'For example, a teacher who hears a pupil explain a fraction incorrectly can ask a follow-up question and correct the misunderstanding immediately.', 'fraction incorrectly', 'explain a fraction incorrectly'),
 ('de38', 'A teenager who practises under supervision at busy junctions, for instance, can learn to judge gaps before having to make the same decisions alone.', 'same decisions alone', 'make the same decisions alone'),
 ('de16', 'By communicating across different languages and customs, travellers have opportunities to practise cross-cultural skills useful in many international settings.', 'cross-cultural skills useful', 'practise cross-cultural skills useful in many international settings'),
 ('de48', 'Individuals who take ownership of their health may maintain healthy routines more consistently when the conditions around them make those routines affordable and practical.', 'affordable and practical', 'make those routines affordable and practical'),
 ('de85', 'By partnering with community centres and NGOs, governments can deliver literacy training in accessible, trusted local environments.', 'literacy training in accessible', 'literacy training in accessible, trusted local environments'),
 ('de67', 'Safeguarding those links can make ecosystems more resilient rather than waiting until one species is close to disappearing.', 'waiting until one species', 'waiting until one species is close to disappearing'),
 ('de88', 'During a reading lesson, a pupil might repeatedly misinterpret a question until the teacher asks them to explain their reasoning aloud.', 'a question until the teacher', 'misinterpret a question until the teacher asks them'),
 ('de97', 'Admittedly, schooling until 18 would not suit some teenagers if it meant only academic subjects, because they learn better through practical programmes.', 'schooling until 18 would not suit', 'schooling until 18 would not suit some teenagers'),
 ('de97', 'Admittedly, schooling until 18 would not suit some teenagers if it meant only academic subjects, because they need practical vocational programmes within their schooling.', 'schooling until 18 would not suit', 'schooling until 18 would not suit some teenagers'),
 ('de106', 'Many couples therefore postpone having children until their income is stable and their housing is more secure.', 'until their income', 'postpone having children until their income is stable'),
 ('de35', 'For example, a famous historic centre may become so crowded at peak times that residents cannot use its streets and services normally.', 'so crowded at peak times', 'so crowded at peak times that residents cannot use its streets'),
 ('de31', 'As these habitats recover inside protected reserves, stricter enforcement against poaching gives species safer areas in which to survive and breed.', 'species safer areas', 'gives species safer areas in which to survive and breed'),
 ('de52', "When this becomes routine, relatives lose shared time in which they might otherwise make plans, settle disagreements or simply enjoy one another's company.", 'lose shared time', 'lose shared time in which they might otherwise make plans'),
 ('de2', 'Modern games can also create collaborative environments in which children coordinate with teammates across distance.', 'collaborative environments', 'collaborative environments in which children coordinate with teammates across distance'),
 ('de80', 'For instance, a household caring for several children may choose to use more water for washing and a garden than one person living alone.', 'washing and a garden', 'use more water for washing and a garden than one person living alone'),
 ('de89', 'Buses, metro systems, and railways can carry far more passengers using less road space than private cars.', 'road space', 'less road space than private cars'),
 ('de112', 'I completely agree that governments should invest more money in science education than in other subjects.', 'science education', 'invest more money in science education than in other subjects'),
 ('de57', 'International coordination can produce more consistent and effective environmental outcomes than isolated national actions.', 'effective environmental outcomes', 'more consistent and effective environmental outcomes than isolated national actions'),
 ('de56', 'Research that can improve health, energy security or food production may offer more immediate public value than projects with mainly academic or cultural returns.', 'public value', 'more immediate public value than projects with mainly academic or cultural returns'),
]

def records(data, pid):
    def walk(o, path=""):
        if isinstance(o, dict):
            if "en" in o:
                yield path, o
            for k, v in o.items():
                yield from walk(v, path + "/" + str(k))
        elif isinstance(o, list):
            for i, v in enumerate(o):
                yield from walk(v, f"{path}[{i}]")
    yield from walk(data[pid], pid)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    data = json.loads(SRC.read_text(encoding="utf-8"))
    assert len(data) == 115, len(data)
    changes = []          # (path, field)
    unmatched = []
    subset_dropped = 0
    for pid, en, fields in FIELD_EDITS:
        matched = already = 0
        for path, r in records(data, pid):
            if r["en"] != en:
                continue
            if all(r.get(f) == v for f, v in fields.items()):
                already += 1
            else:
                matched += 1
                for f, v in fields.items():
                    if r.get(f) != v:
                        changes.append((path, f)); r[f] = v
        print(f"{pid} field matched={matched} already={already}")
        if not matched and not already:
            unmatched.append(f"{pid} field: {en}")
    for pid, stance, body, route, old, new in LABEL_EDITS:
        labels = data[pid]["stances"][stance].get("route_labels", {})
        cur = labels.get(body, {}).get(route)
        path = f"{pid}/stances/{stance}/route_labels/{body}/{route}"
        if cur == old:
            labels[body][route] = new; changes.append((path, "route_label"))
            print(f"{pid} label matched=1 :: {route}")
        elif cur == new:
            print(f"{pid} label already=1 :: {route}")
        else:
            unmatched.append(f"{pid} label {stance}/{body}/{route}: {cur!r}")
    # Resumable intermediate: an earlier integrator draft of
    # two completions stopped at a function word (would/less,
    # truncatedCue guard); match those exact intermediates too
    # so the final hand cue still lands set-to-value.  From
    # base the old cue matches directly; counts unchanged.
    INTERMEDIATE_CUES = {
        ("de12", "replace products sooner than they would if "
         "they assessed the condition and usefulness of what "
         "they own"):
            "replace products sooner than they would",
        ("de70", "neighbour earning slightly less retains it"):
            "neighbour earning slightly less",
    }
    for pid, en, old_cue, new_cue in CUE_EDITS:
        assert new_cue in en, (pid, new_cue, en)
        olds = [old_cue]
        inter = INTERMEDIATE_CUES.get((pid, new_cue))
        if inter:
            olds.append(inter)
        matched = already = 0
        for path, r in records(data, pid):
            if r["en"] != en:
                continue
            if any(o in r["words"] for o in olds):
                matched += 1
                words = []
                for w in r["words"]:
                    if w in olds:
                        if new_cue not in words:
                            words.append(new_cue)
                    elif w == new_cue or w in new_cue:
                        subset_dropped += 1
                    else:
                        words.append(w)
                r["words"] = words
                changes.append((path, "words"))
            elif new_cue in r["words"]:
                already += 1
        if not matched and not already:
            unmatched.append(f"{pid} cue: {old_cue!r} in {en!r}")
    touched = {c[0] for c in changes}
    errors = []
    for pid in data:
        for path, r in records(data, pid):
            if path not in touched:
                continue
            for cue in r["words"]:
                if cue not in r["en"]:
                    errors.append(f"{path} cue not verbatim: {cue!r}")
            if len(r["words"]) != len(set(r["words"])):
                errors.append(f"{path} duplicate cues: {r['words']!r}")
    print(f"cue_edits={len(CUE_EDITS)} changes={len(changes)} "
          f"touched_records={len(touched)} subset_dropped={subset_dropped} "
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
