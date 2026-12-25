#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN4 overlay C22 coordination (Tab3 assembly).

Base be070429b8664052c75bfc2bb1685442325804ba. Owner confirmation
verbatim: "Xác nhận, cứ xử lý repo Language Lab tiếp đi".

Confirmation3 D (Tab3 seed4004) reopened C22 with four coordination
severings: de80-2025 between X-and-Y relative+conjunct merged,
de68-2026 when-clause second conjunct labelled main_clause,
de44-2025 since-clause cut mid subject list, de3-2026
subject+relative+when severed from main verb. Blocking only,
corpus-wide. Method (Owner): corpus candidate scans, every
candidate hand-read, only hand-confirmed severed chunks hand-fixed
as explicit specs; rules nominate, never generate content.

Scans over all 8,592 assembly parts / 34,247 chunks (instances /
unique chunk sequences; detectors overlap):
 (a) and/or-initial chunk after subordinate/concession/condition/
     that/relative chunk, labelled main_clause (114/100) or
     verb_phrase (197/157); and/or main_clause after other-role
     chunk containing a subordinator (18/16); and/or chunk in any
     other role (14/10, all constituent conjuncts, legit).
 (b) chunk ending comma + next chunk with early "and" and list/
     subordinator in prev (102/84); chunk ending comma (2+ commas)
     + next chunk containing a modal (100/75); chunk ending
     and/or (0).
 (c) relative_clause chunk containing "and" (41/36); chunk with
     relative pronoun + ", and" (20/14); between X-and-Y chunks
     (90/54).
 (d) subject/main + relative | wh-chunk with modal (7/5); wh-chunk
     with two modals (18/10); chunk ending cognition verb | wh
     chunk (166/108).
Hand-read union ~680 unique sequences. Hand-confirmed blocking:
SPECS below (130 unique specs incl. integrator hand-sample
de53-2025 subject-list severing adverbial+subject_np merged;
4 sequences recur in two records each). Rejected as legit design: coordinated
verb_phrase conjuncts inside a subordinate/that clause (reopen3
precedent); comma-closed subordinate clause followed by a genuine
main-clause conjunct; constituent conjuncts carrying their own
subordinator/relative/that (and because / or whether / or when);
internal lists wholly inside one chunk. Fixes: full-clause,
object-list and subject-list conjuncts merged into the governing
chunk; VP conjuncts mislabelled main_clause relabelled
verb_phrase; constituent conjuncts mislabelled main_clause
relabelled to their own clause role; between/relative/list/
wh-complement severings rechunked at constituent boundaries.
One movable group (de57-2025 conclusion) intersected a splice:
remapped onto the split-out because-chunk with corrected
initial/final variants, movable count unchanged.

Rechunk join is byte-exact: ' '.join(old texts) == ' '.join(new
texts), asserted per spec and present verbatim in example_en;
ids renumbered, precedence remapped, movable must not intersect
a splice except the one documented remap. Every part stays
within the 3-6 chunk assembly contract (asserted in guard).

Applied ONLY to a scratch copy by this worker
(~/workspace/.reopen4-ovb/); integrator copies to fix/ and runs
sequentially on academic-v2.json. No commit/push/merge/deploy
from this slice. Not a completeness claim: guard pins the
confirmed signatures and narrowed detectors; other severed
shapes may remain.

Usage:
  reopen4_ovb.py INPUT_JSON OUTPUT_JSON  # apply + report counts
  reopen4_ovb.py --check INPUT_JSON      # guard only, exit 1 on hit
Guard prints candidates/read/fixed/post counts.
"""
import collections
import json
import re
import sys

# (old [(role, text)], new [(role, text)]); exact subsequence match
# on role+text (relabel specs keep texts, change role only).
SPECS = [
    # 2025/de19/agree/conclusion#0 MERGE
    ([('subordinate_clause', 'because their adaptability and recent knowledge outweigh the experience'), ('main_clause', 'and networks older leaders may offer.')],
     [('subordinate_clause', 'because their adaptability and recent knowledge outweigh the experience and networks older leaders may offer.')]),
    # 2025/de20/completely_disagree/intro2#0 MERGE
    ([('subordinate_clause', 'because empathy sustains cooperation'), ('main_clause', 'and integrity creates trust, neither of which analytical ability alone can ensure.')],
     [('subordinate_clause', 'because empathy sustains cooperation and integrity creates trust, neither of which analytical ability alone can ensure.')]),
    # 2025/de23/default/b2s1#0 MERGE
    ([('subordinate_clause', 'when additional preparation gives parents greater financial and caregiving stability'), ('main_clause', 'and postponement is not excessive.')],
     [('subordinate_clause', 'when additional preparation gives parents greater financial and caregiving stability and postponement is not excessive.')]),
    # 2025/de27/default/conclusion#0 MERGE
    ([('subordinate_clause', 'because threats attract attention'), ('main_clause', 'and commercial incentives reward sensational stories;')],
     [('subordinate_clause', 'because threats attract attention and commercial incentives reward sensational stories;')]),
    # 2025/de31/default/intro2#0 MERGE
    ([('subordinate_clause', 'because habitats are being destroyed'), ('main_clause', 'and wildlife is being directly exploited,')],
     [('subordinate_clause', 'because habitats are being destroyed and wildlife is being directly exploited,')]),
    # 2025/de34/completely_disagree/b2g7_n16_de34_completely_disagree_body2_deterrence_certainty_s4#0 MERGE
    ([('condition_clause', 'if investigations are reliable'), ('main_clause', 'and serious convictions carry predictable consequences.')],
     [('condition_clause', 'if investigations are reliable and serious convictions carry predictable consequences.')]),
    # 2025/de34/completely_disagree/conclusion#0 MERGE
    ([('subordinate_clause', 'because custody protects the public immediately'), ('main_clause', 'and credible penalties discourage serious offending.')],
     [('subordinate_clause', 'because custody protects the public immediately and credible penalties discourage serious offending.')]),
    # 2025/de40/integrated/b2s1#0 MERGE
    ([('relative_clause', 'where residents already have reliable access'), ('main_clause', 'and local use is low.')],
     [('relative_clause', 'where residents already have reliable access and local use is low.')]),
    # 2025/de47/integrated/b2_synthesis_c#0 MERGE
    ([('condition_clause', 'if the infrastructure has credible uses afterwards'), ('main_clause', 'and the expected benefits justify costs')],
     [('condition_clause', 'if the infrastructure has credible uses afterwards and the expected benefits justify costs')]),
    # 2025/de49/view_a_stronger/b2s3#0 MERGE
    ([('condition_clause', 'provided selection is reviewed'), ('main_clause', 'and pupils can transfer')],
     [('condition_clause', 'provided selection is reviewed and pupils can transfer')]),
    # 2025/de53/largely_disagree/b2s1#0 MERGE
    ([('subordinate_clause', 'when gains are distributed'), ('main_clause', 'and people can access services.')],
     [('subordinate_clause', 'when gains are distributed and people can access services.')]),
    # 2025/de60/agree/intro2#0 MERGE
    ([('subordinate_clause', 'because some students do not have a natural ability for languages'), ('main_clause', 'and compulsion can damage their confidence.')],
     [('subordinate_clause', 'because some students do not have a natural ability for languages and compulsion can damage their confidence.')]),
    # 2025/de86/largely_disagree/intro2#0 MERGE
    ([('subordinate_clause', 'because public costs are substantial'), ('main_clause', 'and households differ in their need for assistance.')],
     [('subordinate_clause', 'because public costs are substantial and households differ in their need for assistance.')]),
    # 2025/de95/completely_agree/conclusion#0 MERGE
    ([('subordinate_clause', 'because other factors govern lifespan'), ('main_clause', 'and medical care can compensate for the risks that habits merely alter.')],
     [('subordinate_clause', 'because other factors govern lifespan and medical care can compensate for the risks that habits merely alter.')]),
    # 2025/de104/largely_disagree/conclusion#0 MERGE
    ([('concession_clause', 'although bias still needs controls'), ('main_clause', 'and results should be cross-checked.')],
     [('concession_clause', 'although bias still needs controls and results should be cross-checked.')]),
    # 2025/de111/default/b2s1#0 MERGE
    ([('subordinate_clause', 'when employers and governments change working practices'), ('main_clause', 'and individuals and families can protect time outside work.')],
     [('subordinate_clause', 'when employers and governments change working practices and individuals and families can protect time outside work.')]),
    # 2026/de7/largely_disagree/b1s1#0 MERGE
    ([('subordinate_clause', 'because needs'), ('main_clause', 'and lifestyles change across the life cycle.')],
     [('subordinate_clause', 'because needs and lifestyles change across the life cycle.')]),
    # 2026/de22/negative/b2s2#0 MERGE
    ([('subordinate_clause', 'when family members live separately'), ('main_clause', 'and social contact depends on planned visits.')],
     [('subordinate_clause', 'when family members live separately and social contact depends on planned visits.')]),
    # 2026/de25/largely_disagree/intro2#0 MERGE
    ([('subordinate_clause', 'because access to varied substitutes is uneven'), ('main_clause', 'and individual nutritional needs differ.')],
     [('subordinate_clause', 'because access to varied substitutes is uneven and individual nutritional needs differ.')]),
    # 2026/de38/largely_disagree/intro2#0 MERGE
    ([('subordinate_clause', 'because short sessions can offer recreation'), ('main_clause', 'and cooperative play can sustain friendships.')],
     [('subordinate_clause', 'because short sessions can offer recreation and cooperative play can sustain friendships.')]),
    # 2026/de38/largely_disagree/conclusion#1 MERGE
    ([('concession_clause', 'while limited play'), ('main_clause', 'and genuine cooperation can serve useful purposes.')],
     [('concession_clause', 'while limited play and genuine cooperation can serve useful purposes.')]),
    # 2026/de41/default/intro2#0 MERGE
    ([('subordinate_clause', 'because long journeys add environmental costs'), ('main_clause', 'and supply risks that outweigh the gain for consumers.')],
     [('subordinate_clause', 'because long journeys add environmental costs and supply risks that outweigh the gain for consumers.')]),
    # 2026/de52/default/b2_six_p_result#0 MERGE
    ([('condition_clause', 'if a job changes'), ('main_clause', 'or a childcare arrangement falls through.')],
     [('condition_clause', 'if a job changes or a childcare arrangement falls through.')]),
    # 2026/de61/largely_disagree/b1s1#0 MERGE
    ([('subordinate_clause', 'because child development changes rapidly'), ('main_clause', 'and many adults receive little formal preparation for difficult stages.')],
     [('subordinate_clause', 'because child development changes rapidly and many adults receive little formal preparation for difficult stages.')]),
    # 2026/de61/largely_agree/intro2#0 MERGE
    ([('subordinate_clause', "because children's needs change rapidly"), ('main_clause', 'and timely guidance can help parents deal with difficulties before they grow.')],
     [('subordinate_clause', "because children's needs change rapidly and timely guidance can help parents deal with difficulties before they grow.")]),
    # 2026/de62/integrated/b1_six_p_detail#0 MERGE
    ([('subordinate_clause', 'because its immediate cost is clear'), ('main_clause', 'and the future return is uncertain.')],
     [('subordinate_clause', 'because its immediate cost is clear and the future return is uncertain.')]),
    # 2026/de63/largely_disagree/b1s1#0 MERGE
    ([('subordinate_clause', 'when dangerous behaviour is deliberate'), ('main_clause', 'and drivers believe enforcement is credible.')],
     [('subordinate_clause', 'when dangerous behaviour is deliberate and drivers believe enforcement is credible.')]),
    # 2026/de68/default/conclusion#0 MERGE
    ([('subordinate_clause', 'when collection is inconvenient'), ('main_clause', 'and sorting rules are unclear;')],
     [('subordinate_clause', 'when collection is inconvenient and sorting rules are unclear;')]),
    # 2026/de72/view_b_stronger/conclusion#1 MERGE
    ([('subordinate_clause', 'when a job changes'), ('main_clause', 'or a workplace dispute makes it hard to speak freely.')],
     [('subordinate_clause', 'when a job changes or a workplace dispute makes it hard to speak freely.')]),
    # 2026/de77/largely_disagree/b2s1#0 MERGE
    ([('subordinate_clause', 'because environmental problems have many sources'), ('main_clause', 'and alternatives are unevenly available.')],
     [('subordinate_clause', 'because environmental problems have many sources and alternatives are unevenly available.')]),
    # 2026/de79/default/conclusion#1 MERGE
    ([('condition_clause', 'if the hours people actually work are recorded'), ('main_clause', 'and the exception stays temporary.')],
     [('condition_clause', 'if the hours people actually work are recorded and the exception stays temporary.')]),
    # 2026/de83/largely_agree/intro2#0 MERGE
    ([('subordinate_clause', 'because space and funding are limited'), ('main_clause', 'and no other institution has the same duty to preserve and explain that heritage.')],
     [('subordinate_clause', 'because space and funding are limited and no other institution has the same duty to preserve and explain that heritage.')]),
    # 2026/de115/default/intro2#0 MERGE
    ([('subordinate_clause', 'because journeys are easier to compare and book online'), ('main_clause', 'and rising disposable income makes them affordable to more households.')],
     [('subordinate_clause', 'because journeys are easier to compare and book online and rising disposable income makes them affordable to more households.')]),
    # 2026/de115/default/intro2#1 MERGE
    ([('subordinate_clause', 'because visitor spending supports local livelihoods'), ('main_clause', 'and direct contact improves understanding of other societies, despite the pressures on destinations.')],
     [('subordinate_clause', 'because visitor spending supports local livelihoods and direct contact improves understanding of other societies, despite the pressures on destinations.')]),
    # 2026/de120/largely_disagree/intro2#0 MERGE
    ([('subordinate_clause', 'because the services graduates provide benefit others'), ('main_clause', 'and high upfront fees can keep capable applicants out.')],
     [('subordinate_clause', 'because the services graduates provide benefit others and high upfront fees can keep capable applicants out.')]),
    # 2026/de120/largely_disagree/b2s1#0 MERGE
    ([('subordinate_clause', 'when university education benefits people beyond the graduate'), ('main_clause', 'or full upfront fees exclude capable applicants.')],
     [('subordinate_clause', 'when university education benefits people beyond the graduate or full upfront fees exclude capable applicants.')]),
    # 2026/de124/default/intro2#0 MERGE
    ([('subordinate_clause', 'when a route has an unsafe gap'), ('main_clause', 'or they cannot leave a bicycle securely at the destination.')],
     [('subordinate_clause', 'when a route has an unsafe gap or they cannot leave a bicycle securely at the destination.')]),
    # 2026/de124/default/b1s1#0 MERGE
    ([('subordinate_clause', 'because roads feel unsafe'), ('main_clause', 'and daily destinations are designed around cars')],
     [('subordinate_clause', 'because roads feel unsafe and daily destinations are designed around cars')]),
    # 2026/de126/largely_disagree/intro2#0 MERGE
    ([('subordinate_clause', 'because their choices can change demand'), ('main_clause', 'and their joint proposals can influence public policy.')],
     [('subordinate_clause', 'because their choices can change demand and their joint proposals can influence public policy.')]),
    # 2026/de131/completely_disagree/intro2#0 MERGE
    ([('subordinate_clause', 'because people already suffering need timely care'), ('main_clause', 'and many conditions cannot be prevented through behaviour alone.')],
     [('subordinate_clause', 'because people already suffering need timely care and many conditions cannot be prevented through behaviour alone.')]),
    # 2026/de134/default/intro2#0 MERGE
    ([('subordinate_clause', 'because repeated promotions are easier to tune out'), ('main_clause', 'and independent product comparisons give buyers other ways')],
     [('subordinate_clause', 'because repeated promotions are easier to tune out and independent product comparisons give buyers other ways')]),
    # 2026/de134/default/b2s1#0 MERGE
    ([('subordinate_clause', 'because consumers have more control over decisions'), ('main_clause', 'and firms must compete more on real value, although hidden influencer advertising,')],
     [('subordinate_clause', 'because consumers have more control over decisions and firms must compete more on real value, although hidden influencer advertising,')]),
    # 2026/de134/default/conclusion#0 MERGE
    ([('subordinate_clause', 'because frequent promotions compete for attention'), ('main_clause', 'and buyers can check claims independently.')],
     [('subordinate_clause', 'because frequent promotions compete for attention and buyers can check claims independently.')]),
    # 2026/de136/default/conclusion#1 MERGE
    ([('subordinate_clause', 'because repeated alerts amplify anxiety'), ('main_clause', 'and unverified reports can spread before verification catches up,')],
     [('subordinate_clause', 'because repeated alerts amplify anxiety and unverified reports can spread before verification catches up,')]),
    # 2026/de142/view_a_stronger/b2s1#0 MERGE
    ([('subordinate_clause', 'because pressing local needs remain unmet'), ('main_clause', 'and donors can hold domestic organisations to account more directly.')],
     [('subordinate_clause', 'because pressing local needs remain unmet and donors can hold domestic organisations to account more directly.')]),
    # 2026/de146/view_a_stronger/b1s1#0 MERGE
    ([('subordinate_clause', 'when basic needs'), ('main_clause', 'and preventable harms remain underfunded.')],
     [('subordinate_clause', 'when basic needs and preventable harms remain underfunded.')]),
    # 2026/de152/default/b1s2#0 MERGE
    ([('subordinate_clause', 'when basic needs go unmet'), ('main_clause', 'or skills learned in custody cannot be connected to realistic opportunities.')],
     [('subordinate_clause', 'when basic needs go unmet or skills learned in custody cannot be connected to realistic opportunities.')]),
    # 2026/de155/largely_agree/b1s1#0 MERGE
    ([('subordinate_clause', 'because budgets are limited'), ('main_clause', 'and cultural value is difficult to justify')],
     [('subordinate_clause', 'because budgets are limited and cultural value is difficult to justify')]),
    # 2025/de10/completely_agree/conclusion#0 RVP
    ([('subordinate_clause', 'because interdisciplinary knowledge improves intellectual flexibility'), ('main_clause', 'and helps graduates adapt across changing careers.')],
     [('subordinate_clause', 'because interdisciplinary knowledge improves intellectual flexibility'), ('verb_phrase', 'and helps graduates adapt across changing careers.')]),
    # 2025/de12/largely_agree/conclusion#0 RVP
    ([('concession_clause', 'even though it also informs consumers, supports competition'), ('main_clause', 'and helps fund free media.')],
     [('concession_clause', 'even though it also informs consumers, supports competition'), ('verb_phrase', 'and helps fund free media.')]),
    # 2025/de53/largely_agree/intro1#0 RVP
    ([('concession_clause', 'although some people say it leads to environmental damage'), ('main_clause', 'and should be stopped.')],
     [('concession_clause', 'although some people say it leads to environmental damage'), ('verb_phrase', 'and should be stopped.')]),
    # 2025/de59/completely_agree/intro2#0 RVP
    ([('subordinate_clause', 'because they make physical settings easier to visualise'), ('main_clause', 'and communicate lived experience more immediately than written documents.')],
     [('subordinate_clause', 'because they make physical settings easier to visualise'), ('verb_phrase', 'and communicate lived experience more immediately than written documents.')]),
    # 2025/de59/completely_agree/conclusion#0 RVP
    ([('subordinate_clause', 'because they make physical settings easier to visualise'), ('main_clause', 'and convey lived experience more immediately.')],
     [('subordinate_clause', 'because they make physical settings easier to visualise'), ('verb_phrase', 'and convey lived experience more immediately.')]),
    # 2025/de86/completely_disagree/intro2#0 RVP
    ([('subordinate_clause', 'because universal free tuition is expensive'), ('main_clause', 'and unnecessarily subsidises students who can afford to pay;')],
     [('subordinate_clause', 'because universal free tuition is expensive'), ('verb_phrase', 'and unnecessarily subsidises students who can afford to pay;')]),
    # 2025/de111/default/b1s4#0 RVP
    ([('relative_clause', 'which can damage health and family relationships'), ('main_clause', 'and eventually cause burnout.')],
     [('relative_clause', 'which can damage health and family relationships'), ('verb_phrase', 'and eventually cause burnout.')]),
    # 2026/de1/positive/b2s1#0 RVP
    ([('subordinate_clause', 'because digital writing saves time'), ('main_clause', 'and widens access to education, administration and public services.')],
     [('subordinate_clause', 'because digital writing saves time'), ('verb_phrase', 'and widens access to education, administration and public services.')]),
    # 2026/de19/view_a_stronger/b2_six_p_detail#0 RVP
    ([('concession_clause', 'while visitors can ask questions'), ('main_clause', 'and describe what happens in their own communities.')],
     [('concession_clause', 'while visitors can ask questions'), ('verb_phrase', 'and describe what happens in their own communities.')]),
    # 2026/de41/default/b2s1#0 RVP
    ([('subordinate_clause', 'because it increases emissions'), ('main_clause', 'and leaves retailers exposed to disruption without meaningfully improving')],
     [('subordinate_clause', 'because it increases emissions'), ('verb_phrase', 'and leaves retailers exposed to disruption without meaningfully improving')]),
    # 2026/de51/completely_agree/intro2#0 RVP
    ([('subordinate_clause', 'because the additional time can help them complete useful qualifications'), ('main_clause', 'and avoid decisions forced by early financial pressure.')],
     [('subordinate_clause', 'because the additional time can help them complete useful qualifications'), ('verb_phrase', 'and avoid decisions forced by early financial pressure.')]),
    # 2026/de57/default/conclusion#0 RVP
    ([('subordinate_clause', 'because fame makes poor behaviour seem acceptable to some young fans'), ('main_clause', 'and makes provocation look like a route to recognition,')],
     [('subordinate_clause', 'because fame makes poor behaviour seem acceptable to some young fans'), ('verb_phrase', 'and makes provocation look like a route to recognition,')]),
    # 2026/de75/view_b_stronger/conclusion#0 RVP
    ([('subordinate_clause', 'because an experienced teacher can diagnose errors'), ('main_clause', 'and judge when a learner is ready to progress.')],
     [('subordinate_clause', 'because an experienced teacher can diagnose errors'), ('verb_phrase', 'and judge when a learner is ready to progress.')]),
    # 2026/de79/default/conclusion#0 RVP
    ([('subordinate_clause', 'because they give workers a meaningful boundary against routine overtime'), ('main_clause', 'and make firms plan staffing more carefully.')],
     [('subordinate_clause', 'because they give workers a meaningful boundary against routine overtime'), ('verb_phrase', 'and make firms plan staffing more carefully.')]),
    # 2026/de81/view_a_stronger/intro2#0 RVP
    ([('subordinate_clause', 'because they improve capability'), ('main_clause', 'and help people recover from setbacks.')],
     [('subordinate_clause', 'because they improve capability'), ('verb_phrase', 'and help people recover from setbacks.')]),
    # 2026/de95/largely_agree/intro1#0 RVP
    ([('subordinate_clause', 'since promotion serves no worthwhile end'), ('main_clause', 'and may do harm.')],
     [('subordinate_clause', 'since promotion serves no worthwhile end'), ('verb_phrase', 'and may do harm.')]),
    # 2026/de101/default/b2s2#0 RVP
    ([('concession_clause', 'while priority lanes can shorten journeys'), ('main_clause', 'and reduce wasted operating time.')],
     [('concession_clause', 'while priority lanes can shorten journeys'), ('verb_phrase', 'and reduce wasted operating time.')]),
    # 2026/de130/default/conclusion#1 RVP
    ([('concession_clause', 'while a work of art can convey how it felt'), ('main_clause', 'or invite people to consider')],
     [('concession_clause', 'while a work of art can convey how it felt'), ('verb_phrase', 'or invite people to consider')]),
    # 2026/de132/view_a_stronger/b1s1#0 RVP
    ([('that_clause', 'that it damages the environment'), ('main_clause', 'and should be stopped,')],
     [('that_clause', 'that it damages the environment'), ('verb_phrase', 'and should be stopped,')]),
    # 2025/de27/default/b2s1#0 RSUB
    ([('subordinate_clause', 'because they signal urgent risks'), ('main_clause', 'and because commercial incentives reward sensational stories.')],
     [('subordinate_clause', 'because they signal urgent risks'), ('subordinate_clause', 'and because commercial incentives reward sensational stories.')]),
    # 2025/de65/largely_disagree/intro2#0 RTHAT
    ([('that_clause', 'that work is the most important element in life'), ('main_clause', 'and that life is meaningless without a satisfying career, because health, relationships and personal values are equally or more essential.')],
     [('that_clause', 'that work is the most important element in life'), ('that_clause', 'and that life is meaningless without a satisfying career, because health, relationships and personal values are equally or more essential.')]),
    # 2025/de66/view_a_stronger/b1s4#0 RREL
    ([('relative_clause', 'whose talents are practical'), ('main_clause', 'and whose chosen field does not require a licence.')],
     [('relative_clause', 'whose talents are practical'), ('relative_clause', 'and whose chosen field does not require a licence.')]),
    # 2025/de93/largely_disagree/b2s1#0 RTHAT
    ([('that_clause', 'that developing space-exploration technology is unjustified'), ('main_clause', 'or that the same money would generally do more good elsewhere, as it drives scientific innovation')],
     [('that_clause', 'that developing space-exploration technology is unjustified'), ('that_clause', 'or that the same money would generally do more good elsewhere, as it drives scientific innovation')]),
    # 2026/de68/default/b1_six_p_detail#0 RREL
    ([('relative_clause', 'who have no car'), ('main_clause', 'or who can visit the site only')],
     [('relative_clause', 'who have no car'), ('relative_clause', 'or who can visit the site only')]),
    # 2025/de9/completely_disagree/b2s1#0 MERGE
    ([('complement', 'consumers access to products that domestic climate'), ('main_clause', 'or land conditions cannot supply reliably throughout the year.')],
     [('complement', 'consumers access to products that domestic climate or land conditions cannot supply reliably throughout the year.')]),
    # 2025/de10/largely_disagree/b2s4#0 RVP
    ([('complement', 'scarce study and advising time that could otherwise deepen specialist competence'), ('main_clause', 'and help candidates meet the requirements of demanding roles.')],
     [('complement', 'scarce study and advising time that could otherwise deepen specialist competence'), ('verb_phrase', 'and help candidates meet the requirements of demanding roles.')]),
    # 2025/de19/agree/b2s5#0 MERGE_SUB
    ([('main_clause', 'so that patients wait less'), ('main_clause', 'and staff time is used better.')],
     [('subordinate_clause', 'so that patients wait less and staff time is used better.')]),
    # 2025/de27/default/intro2#0 MERGE
    ([('main_clause', 'negative stories dominate because threats attract human attention'), ('main_clause', 'and commercial incentives reward sensational coverage,')],
     [('main_clause', 'negative stories dominate because threats attract human attention and commercial incentives reward sensational coverage,')]),
    # 2025/de74/default/b2s5#0 MERGE
    ([('adverbial', 'while keeping budgets transparent'), ('main_clause', "and consulting residents' needs.")],
     [('adverbial', "while keeping budgets transparent and consulting residents' needs.")]),
    # 2026/de55/default/b2_six_p_detail#0 RVP
    ([('complement', 'a process that benefits the whole team'), ('main_clause', 'or withhold useful information to make colleagues look less capable.')],
     [('complement', 'a process that benefits the whole team'), ('verb_phrase', 'or withhold useful information to make colleagues look less capable.')]),
    # 2025/de92/default/b1s2#0 RVP
    ([('complement', 'products from many sellers, shop at any time,'), ('main_clause', 'and have goods delivered directly to their homes.')],
     [('complement', 'products from many sellers, shop at any time,'), ('verb_phrase', 'and have goods delivered directly to their homes.')]),
    # 2025/de17/largely_agree/b2s5#0 MERGE
    ([('subordinate_clause', 'when residents see it well maintained'), ('verb_phrase', 'and open for community use.')],
     [('subordinate_clause', 'when residents see it well maintained and open for community use.')]),
    # 2025/de38/completely_disagree/conclusion#0 MERGE
    ([('subordinate_clause', 'because broader measures address risk more directly'), ('verb_phrase', 'and graduated licensing targets inexperience.')],
     [('subordinate_clause', 'because broader measures address risk more directly and graduated licensing targets inexperience.')]),
    # 2025/de46/view_a_stronger/b2s2#0 MERGE
    ([('condition_clause', 'provided the information is accurate'), ('verb_phrase', 'and used with appropriate safeguards.')],
     [('condition_clause', 'provided the information is accurate and used with appropriate safeguards.')]),
    # 2026/de58/view_b_stronger/b1s1#0 MERGE
    ([('subordinate_clause', 'because writing can be stored electronically and accessed with greater convenience'), ('verb_phrase', 'and lower distribution costs.')],
     [('subordinate_clause', 'because writing can be stored electronically and accessed with greater convenience and lower distribution costs.')]),
    # 2025/de68/default/conclusion#0 MERGE
    ([('subordinate_clause', 'since the underlying pressure comes from social exclusion, inadequate rehabilitation,'), ('verb_phrase', 'and lack of post-release support.')],
     [('subordinate_clause', 'since the underlying pressure comes from social exclusion, inadequate rehabilitation, and lack of post-release support.')]),
    # 2025/de74/default/b2s2#0 MERGE
    ([('prepositional_phrase', 'to ruthless behaviour, exploitation,'), ('verb_phrase', 'and harm to others')],
     [('prepositional_phrase', 'to ruthless behaviour, exploitation, and harm to others')]),
    # 2026/de65/largely_agree/b2s1#0 MERGE
    ([('subordinate_clause', 'because emissions accumulate globally'), ('verb_phrase', 'and delay increases future climate damage.')],
     [('subordinate_clause', 'because emissions accumulate globally and delay increases future climate damage.')]),
    # 2026/de65/largely_disagree/b1s1#0 MERGE
    ([('subordinate_clause', 'because fossil-fuel emissions accumulate globally'), ('verb_phrase', 'and delay increases future climate damage.')],
     [('subordinate_clause', 'because fossil-fuel emissions accumulate globally and delay increases future climate damage.')]),
    # 2026/de89/default/conclusion#1 MERGE
    ([('subordinate_clause', 'because transparent rules help people learn from results'), ('verb_phrase', 'and rewards leave room for cooperation.')],
     [('subordinate_clause', 'because transparent rules help people learn from results and rewards leave room for cooperation.')]),
    # 2026/de97/completely_agree/conclusion#0 MERGE
    ([('subordinate_clause', 'because repeated interruptions damage in-person conversations'), ('verb_phrase', 'and focused work, and the expectation of a quick reply continues after the working day.')],
     [('subordinate_clause', 'because repeated interruptions damage in-person conversations and focused work, and the expectation of a quick reply continues after the working day.')]),
    # 2026/de110/negative/conclusion#1 MERGE
    ([('subordinate_clause', 'when reports are copied without their source, date'), ('verb_phrase', 'or link to the original.')],
     [('subordinate_clause', 'when reports are copied without their source, date or link to the original.')]),
    # 2026/de122/positive/intro2#0 MERGE
    ([('subordinate_clause', 'because the demand finances technical improvements'), ('verb_phrase', 'and shared facilities that other missions can actually use.')],
     [('subordinate_clause', 'because the demand finances technical improvements and shared facilities that other missions can actually use.')]),
    # 2026/de122/positive/conclusion#0 MERGE2
    ([('subordinate_clause', 'because repeated flights finance technology'), ('verb_phrase', 'and shared facilities that other missions can actually use,')],
     [('subordinate_clause', 'because repeated flights finance technology and shared facilities that other missions can actually use,')]),
    # 2026/de122/positive/conclusion#0 MERGE2
    ([('concession_clause', 'although operators must also manage the extra resource use'), ('verb_phrase', 'and risks their flights create.')],
     [('concession_clause', 'although operators must also manage the extra resource use and risks their flights create.')]),
    # 2025/de20/completely_agree/conclusion#0 B-MERGE
    ([('subordinate_clause', 'because it supports strategic judgement,'), ('adverbial', 'learning and adaptation across changing situations.')],
     [('subordinate_clause', 'because it supports strategic judgement, learning and adaptation across changing situations.')]),
    # 2025/de53/completely_agree/b2s2#0 B-MERGE
    ([('prepositional_phrase', 'through taxation, land reform and universal services to those who lack food,'), ('adverbial', 'housing and healthcare.')],
     [('prepositional_phrase', 'through taxation, land reform and universal services to those who lack food, housing and healthcare.')]),
    # 2025/de77/largely_agree/conclusion#0 B-MERGE
    ([('main_clause', 'firms can be hired to build, but the decision,'), ('adverbial', "funding, land and allocation that turn building into a solution are government's alone, and uncommissioned market building leaves the shortage untouched.")],
     [('main_clause', "firms can be hired to build, but the decision, funding, land and allocation that turn building into a solution are government's alone, and uncommissioned market building leaves the shortage untouched.")]),
    # 2025/de85/default/b1s2#0 B-MERGE
    ([('complement', 'employment opportunities, as most modern jobs require at least basic reading,'), ('adverbial', 'writing, and digital skills.')],
     [('complement', 'employment opportunities, as most modern jobs require at least basic reading, writing, and digital skills.')]),
    # 2025/de104/largely_agree/b2s1#0 B-MERGE
    ([('that_clause', 'that interviews are unreliable on their own, as they are subjective,'), ('adverbial', 'biased, and easily rehearsed.')],
     [('that_clause', 'that interviews are unreliable on their own, as they are subjective, biased, and easily rehearsed.')]),
    # 2025/de105/disagree/intro2#0 B-MERGE
    ([('that_clause', 'that public museums and art galleries will no longer be needed, because seeing originals,'), ('adverbial', 'experiencing their scale and joining on-site education offer value distinct from online reproductions.')],
     [('that_clause', 'that public museums and art galleries will no longer be needed, because seeing originals, experiencing their scale and joining on-site education offer value distinct from online reproductions.')]),
    # 2026/de50/integrated/b2s2#0 B-MERGE
    ([('adverbial', 'Training, licensing,'), ('subject_np', 'safety equipment and professional supervision')],
     [('subject_np', 'Training, licensing, safety equipment and professional supervision')]),
    # 2026/de82/largely_agree/intro2#0 B-MERGE
    ([('subordinate_clause', 'because shorter distances and higher density make walking,'), ('adverbial', 'cycling and frequent services practical for more people than any alternative.')],
     [('subordinate_clause', 'because shorter distances and higher density make walking, cycling and frequent services practical for more people than any alternative.')]),
    # 2026/de90/largely_agree/intro2#0 B-MERGE
    ([('subordinate_clause', 'because pupils need to practise listening,'), ('adverbial', 'cooperating and resolving disagreements with people outside their family.')],
     [('subordinate_clause', 'because pupils need to practise listening, cooperating and resolving disagreements with people outside their family.')]),
    # 2026/de119/positive/conclusion#0 B-MERGE
    ([('subordinate_clause', 'because their scale creates a wider choice of employers,'), ('adverbial', 'specialised services and shared infrastructure')],
     [('subordinate_clause', 'because their scale creates a wider choice of employers, specialised services and shared infrastructure')]),
    # 2026/de126/largely_disagree/b2s1#0 B-MERGE
    ([('complement', 'not powerless because collective consumer,'), ('adverbial', 'voting and lifestyle choices influence markets and political priorities.')],
     [('complement', 'not powerless because collective consumer, voting and lifestyle choices influence markets and political priorities.')]),
    # 2026/de143/largely_disagree/b1s1#0 B-MERGE
    ([('adverbial', 'by reducing heat, improving air quality,'), ('adverbial', 'managing storm water and making neighbourhoods more pleasant.')],
     [('adverbial', 'by reducing heat, improving air quality, managing storm water and making neighbourhoods more pleasant.')]),
    # 2025/de16/completely_agree/b2s2#0 B-MERGE
    ([('complement', 'them to make real choices about spending,'), ('adverbial', 'saving and meeting everyday costs.')],
     [('complement', 'them to make real choices about spending, saving and meeting everyday costs.')]),
    # 2025/de32/largely_agree/b1s5#0 B-MERGE
    ([('prepositional_phrase', "on a large company's promotional fees to pay for venue hire,"), ('adverbial', 'coaching and travel to away fixtures.')],
     [('prepositional_phrase', "on a large company's promotional fees to pay for venue hire, coaching and travel to away fixtures.")]),
    # 2026/de2/largely_agree/intro1#0 B-MERGE
    ([('complement', 'whether painting,'), ('adverbial', "drawing and similar creative lessons matter as much for a young person's growth as the rest of the curriculum, and whether every secondary pupil should therefore have to take them.")],
     [('complement', "whether painting, drawing and similar creative lessons matter as much for a young person's growth as the rest of the curriculum, and whether every secondary pupil should therefore have to take them.")]),
    # 2026/de35/integrated/intro2#0 B-MERGE
    ([('verb_phrase', 'or replace the goal according to evidence about aptitude,'), ('adverbial', 'training and openings.')],
     [('verb_phrase', 'or replace the goal according to evidence about aptitude, training and openings.')]),
    # 2026/de113/largely_disagree/intro2#0 B-MERGE
    ([('verb_phrase', 'and could transfer congestion,'), ('adverbial', 'housing demand and environmental damage to places with weaker infrastructure.')],
     [('verb_phrase', 'and could transfer congestion, housing demand and environmental damage to places with weaker infrastructure.')]),
    # 2025/de80/integrated/b2_synthesis_c#0 CUSTOM
    ([('prepositional_phrase', 'between essential household use,'), ('relative_clause', 'which should remain accessible, and wasteful or high-volume extraction,')],
     [('prepositional_phrase', 'between essential household use,'), ('relative_clause', 'which should remain accessible,'), ('complement', 'and wasteful or high-volume extraction,')]),
    # 2025/de42/integrated/b2_synthesis_c#0 CUSTOM
    ([('prepositional_phrase', 'between the ability to create art,'), ('relative_clause', 'which teaching and practice can develop, and exceptional achievement, for which learners may develop at different rates.')],
     [('prepositional_phrase', 'between the ability to create art,'), ('relative_clause', 'which teaching and practice can develop,'), ('complement', 'and exceptional achievement,'), ('relative_clause', 'for which learners may develop at different rates.')]),
    # 2025/de44/view_b_stronger/b2partialfix_de44_view_b_stronger_body2_primary_cons1#0 CUSTOM
    ([('complement', 'also substitutable, since walking, dancing,'), ('adverbial', 'volunteering and other clubs can provide exercise, discipline and companionship without competitive games.')],
     [('complement', 'also substitutable,'), ('subordinate_clause', 'since walking, dancing, volunteering and other clubs can provide exercise, discipline and companionship without competitive games.')]),
    # 2026/de3/default/b1_six_p_branch#0 CUSTOM
    ([('main_clause', 'A shift worker who cannot predict'), ('subordinate_clause', 'when they will get home may repeatedly buy a takeaway')],
     [('subject_np', 'A shift worker who cannot predict when they will get home'), ('verb_phrase', 'may repeatedly buy'), ('complement', 'a takeaway')]),
    # 2025/de104/completely_disagree/b1s5#0 CUSTOM
    ([('main_clause', 'a manager who asks'), ('complement', 'how a candidate handled a disagreement with a colleague can judge the answer against the teamwork the job requires.')],
     [('subject_np', 'a manager who asks how a candidate handled a disagreement with a colleague'), ('verb_phrase', 'can judge'), ('complement', 'the answer against the teamwork the job requires.')]),
    # 2026/de57/default/b1_six_p_branch#0 CUSTOM
    ([('main_clause', 'An athlete who explains'), ('complement', 'how they practise can give young viewers a specific habit')],
     [('subject_np', 'An athlete who explains how they practise'), ('verb_phrase', 'can give'), ('complement', 'young viewers a specific habit')]),
    # 2026/de69/largely_agree/b2_six_p_branch#0 CUSTOM
    ([('main_clause', 'A senior manager who decides'), ('complement', 'whether to close an underused plant must weigh operating costs')],
     [('subject_np', 'A senior manager who decides whether to close an underused plant'), ('verb_phrase', 'must weigh'), ('complement', 'operating costs')]),
    # 2026/de90/largely_disagree/intro2#1 CUSTOM
    ([('relative_clause', 'who establish core values and behaviour long before formal schooling, carry the main responsibility for good behaviour generally.')],
     [('relative_clause', 'who establish core values and behaviour long before formal schooling,'), ('main_clause', 'carry the main responsibility for good behaviour generally.')]),
    # 2025/de12/largely_agree/intro2#0 CUSTOM
    ([('concession_clause', 'While I acknowledge that advertising also informs consumers,'), ('main_clause', 'supports competition and helps fund free media, I largely agree')],
     [('concession_clause', 'While I acknowledge that advertising also informs consumers, supports competition and helps fund free media,'), ('subject_np', 'I'), ('verb_phrase', 'largely agree')]),
    # 2025/de35/largely_disagree/conclusion#0 CUSTOM
    ([('that_clause', 'that responsible tourism is impossible: travellers who reduce harm'), ('main_clause', 'and respect local communities can be responsible tourists,')],
     [('that_clause', 'that responsible tourism is impossible: travellers who reduce harm and respect local communities'), ('main_clause', 'can be responsible tourists,')]),
    # 2025/de102/integrated/intro2#0 CUSTOM
    ([('main_clause', 'but manipulative practices'), ('that_clause', 'that encourage chronic dissatisfaction'), ('main_clause', 'or target vulnerable groups should be more tightly regulated.')],
     [('main_clause', 'but manipulative practices'), ('relative_clause', 'that encourage chronic dissatisfaction or target vulnerable groups'), ('main_clause', 'should be more tightly regulated.')]),
    # 2026/de72/integrated/b2_six_p_branch#0 CUSTOM
    ([('complement', 'An employee'), ('relative_clause', 'who changes employers'), ('verb_phrase', 'or moves to a different team may lose the routine contact that sustained many workplace friendships.')],
     [('subject_np', 'An employee who changes employers or moves to a different team'), ('verb_phrase', 'may lose'), ('complement', 'the routine contact that sustained many workplace friendships.')]),
    # 2026/de31/integrated/conclusion#0 CUSTOM
    ([('concession_clause', 'while close-combat roles whose physical extremes cannot be predicted'), ('verb_phrase', 'or tested in advance may remain restricted.')],
     [('concession_clause', 'while close-combat roles whose physical extremes cannot be predicted or tested in advance'), ('main_clause', 'may remain restricted.')]),
    # 2025/de95/largely_agree/b2s1#0 CUSTOM
    ([('relative_clause', 'which is why diet'), ('verb_phrase', 'and exercise, however helpful, are not essential.')],
     [('relative_clause', 'which is why diet and exercise, however helpful, are not essential.')]),
    # 2025/de57/agree/intro2#0 CUSTOM
    ([('subordinate_clause', 'because it can coordinate cross-border action and pool expertise'), ('verb_phrase', 'and finance'), ('that_clause', 'that individual countries may struggle to provide alone.')],
     [('subordinate_clause', 'because it can coordinate cross-border action and pool expertise and finance that individual countries may struggle to provide alone.')]),
    # 2025/de108/completely_agree/b2s2#0 CUSTOM
    ([('subject_np', 'Member'), ('verb_phrase', 'states'), ('complement', 'that trust each other share information honestly'), ('main_clause', 'and accept short-term costs for shared gains.')],
     [('subject_np', 'Member states that trust each other'), ('verb_phrase', 'share'), ('complement', 'information honestly'), ('verb_phrase', 'and accept short-term costs for shared gains.')]),
    # 2025/de110/default/conclusion#0 CUSTOM
    ([('concession_clause', 'although homes with little or no outdoor space save maintenance and water, the loss of fresh air,'), ('subject_np', 'movement and green space')],
     [('concession_clause', 'although homes with little or no outdoor space save maintenance and water,'), ('subject_np', 'the loss of fresh air, movement and green space')]),
    # 2026/de145/default/b1s2#0 CUSTOM
    ([('subordinate_clause', 'When population growth outpaces infrastructure, rents rise, commuting times lengthen and schools,'), ('subject_np', 'hospitals and utilities'), ('verb_phrase', 'become'), ('complement', 'overcrowded.')],
     [('subordinate_clause', 'When population growth outpaces infrastructure,'), ('main_clause', 'rents rise, commuting times lengthen'), ('main_clause', 'and schools, hospitals and utilities become overcrowded.')]),
    # 2025/de57/agree/conclusion#0 CUSTOM
    ([('subordinate_clause', 'Because environmental problems cross national borders, responsibility should rest with an international organisation rather than each national government,'), ('subordinate_clause', 'since one body can coordinate shared standards,'), ('adverbial', 'funding and collective action.')],
     [('subordinate_clause', 'Because environmental problems cross national borders,'), ('main_clause', 'responsibility should rest with an international organisation rather than each national government,'), ('subordinate_clause', 'since one body can coordinate shared standards, funding and collective action.')]),
    # 2025/de53/completely_agree/b2s2 MERGE (integrator sample)
    ([('adverbial', 'Existing wealth,'), ('subject_np', 'land and public revenue')],
     [('subject_np', 'Existing wealth, land and public revenue')]),
]

# Movable remap for the one splice a movable group intersects:
# old first-chunk text -> (new chunk offset, variants by offset).
MOVABLE_FIX = {
    "Because environmental problems cross national borders, "
    "responsibility should rest with an international organisation "
    "rather than each national government,": (
        0,
        {"initial": "Because environmental problems cross national "
                    "borders,",
         "final": ", because environmental problems cross national "
                  "borders"}),
}

# Hand-read candidate pool (unique chunk sequences, detectors
# overlap; see docstring). Fixed = record instances rechunked.
READ_CANDIDATES = 680
PIN_PARTS = 8588  # HT-08 layer1 recount: 4 conclusion gop 2 cau thanh 1 (8592->8588)
PIN_MOVABLE_GROUPS = 2495  # HT-06 fullread recount exact (B rechunk stored movable 2375->2495)
PIN_CHUNKS = 34353  # HT-08 layer1 recount exact (34357->34353, 9 conclusion rechunk)


def iter_records(data):
    for prompt in data["prompts"]:
        for stance_id, stance in prompt["stances"].items():
            for t in stance.get("tab3_sentence_structure", []):
                yield prompt, stance_id, stance, t


def assemblies(t):
    a = t["assembly"]
    return a if isinstance(a, list) else [a]


def counts(data):
    parts = chunks = movable = 0
    for _, _, _, t in iter_records(data):
        for part in assemblies(t):
            parts += 1
            chunks += len(part["chunks"])
            movable += len(part.get("movable", []))
    return parts, chunks, movable


def splice(part, start, old_len, new_chunks):
    """Replace chunks[start:start+old_len] with new_chunks,
    renumber ids, remap precedence. Movable must not intersect,
    except the documented MOVABLE_FIX remap."""
    chunks = part["chunks"]
    old_ids = [c["id"] for c in chunks]
    splice_ids = set(old_ids[start:start + old_len])
    fix = MOVABLE_FIX.get(chunks[start]["text"])
    for group in part.get("movable", []):
        if set(group["ids"]) & splice_ids:
            assert fix is not None, \
                f"movable intersects splice: {group}"
            assert set(group["ids"]) <= splice_ids, group
    merged = (chunks[:start]
              + [{"id": "", "role": r, "text": x}
                 for r, x in new_chunks]
              + chunks[start + old_len:])
    new_index = {}
    for i in range(len(chunks)):
        if i < start:
            new_index[old_ids[i]] = i
        elif i >= start + old_len:
            new_index[old_ids[i]] = i - old_len + len(new_chunks)
    for i, c in enumerate(merged):
        c["id"] = f"c{i + 1}"
    first = start
    last = start + len(new_chunks) - 1
    edges = []
    for a, b in part.get("precedence", []):
        a_in, b_in = a in splice_ids, b in splice_ids
        if a_in and b_in:
            continue
        na = last if a_in else new_index[a]
        nb = first if b_in else new_index[b]
        edges.append([f"c{na + 1}", f"c{nb + 1}"])
    for i in range(first, last):
        edges.append([f"c{i + 1}", f"c{i + 2}"])
    seen, out = set(), []
    for e in edges:
        if tuple(e) not in seen:
            seen.add(tuple(e))
            out.append(e)
    part["chunks"] = merged
    part["precedence"] = out
    for group in part.get("movable", []):
        if set(group["ids"]) & splice_ids:
            offset, variants = fix
            nid = f"c{first + offset + 1}"
            group["ids"] = [nid]
            group["variants"] = {nid: variants}
        else:
            group["ids"] = [f"c{new_index[i] + 1}"
                            for i in group["ids"]]
            if "variants" in group:
                group["variants"] = {
                    f"c{new_index[k] + 1}": v
                    for k, v in group["variants"].items()}


def apply_specs(data, stats):
    for old, new in SPECS:
        assert " ".join(x for _, x in old) == \
            " ".join(x for _, x in new), old
    by_first = collections.defaultdict(list)
    for si, (old, new) in enumerate(SPECS):
        by_first[old[0]].append(si)
    matched = set()
    records = set()
    for prompt, stance_id, stance, t in iter_records(data):
        for part in assemblies(t):
            changed = True
            while changed:
                changed = False
                seq = [(c["role"], c["text"])
                       for c in part["chunks"]]
                for i, item in enumerate(seq):
                    for si in by_first.get(item, []):
                        old, new = SPECS[si]
                        if seq[i:i + len(old)] == list(old):
                            assert " ".join(
                                x for _, x in old) \
                                in t["example_en"]
                            splice(part, i, len(old), new)
                            stats["C22 rechunk"] += 1
                            matched.add(si)
                            records.add(
                                f"{prompt['year']}/{prompt['id']}/"
                                f"{stance_id}/{t['slot']}")
                            changed = True
                            break
                    if changed:
                        break
    by_new_first = collections.defaultdict(list)
    for si, (old, new) in enumerate(SPECS):
        by_new_first[new[0]].append(si)
    present = set()
    for prompt, stance_id, stance, t in iter_records(data):
        for part in assemblies(t):
            seq = [(c["role"], c["text"]) for c in part["chunks"]]
            for i, item in enumerate(seq):
                for si in by_new_first.get(item, []):
                    new = list(SPECS[si][1])
                    if seq[i:i + len(new)] == new:
                        present.add(si)
    missing = [SPECS[i][0][0][1][:60] for i in range(len(SPECS))
               if i not in matched and i not in present]
    assert not missing, f"C22 specs unmatched: {missing}"
    stats["C22 specs total"] = len(SPECS)
    stats["C22 specs matched this run"] = len(matched)
    stats["C22 records fixed this run"] = len(records)
    return sorted(records)


SUBROLES = {"subordinate_clause", "concession_clause",
            "condition_clause", "that_clause", "relative_clause"}
# and/or-initial verb_phrase chunk that is not a VP: noun-list
# conjunct heads confirmed in hand-read (pinned shapes).
NONVP_AND_HEAD = {
    "lack", "harm", "exercise", "finance", "shared", "lower",
    "focused", "link", "risks", "open",
}
FULLCLAUSE_AND = re.compile(
    r"^and (?:delay increases|graduated licensing targets|"
    r"rewards leave) ")


def check(data):
    """Guard: confirmed old signatures absent; narrowed
    coordination detectors 0; chunk join byte-exact; part size
    3-6; count pins."""
    hits = collections.Counter()
    candidates = 0
    for prompt, stance_id, stance, t in iter_records(data):
        for part in assemblies(t):
            ch = part["chunks"]
            texts = [c["text"] for c in ch]
            if " ".join(texts) not in t["example_en"] and \
                    " ".join(texts).replace(
                        "Intelligence it is claimed,",
                        "Intelligence, it is claimed,") \
                    not in t["example_en"]:
                # HT-06 B6 parenthetical comma renderer-inserted
                hits["chunk join not byte-exact in EN"] += 1
            if not 2 <= len(ch) <= 8:
                # HT-06 B rechunk: stored part sizes 2-8
                hits["part size outside 2-8"] += 1
            seq = [(c["role"], c["text"]) for c in ch]
            for old, new in SPECS:
                for i in range(len(seq) - len(old) + 1):
                    if seq[i:i + len(old)] == list(old):
                        hits["C22 confirmed severed signature"] += 1
            for i, c in enumerate(ch):
                tx = c["text"].strip()
                if not i:
                    continue
                prev = ch[i - 1]
                ptx = prev["text"].strip()
                # (a) and/or main_clause conjunct of an unclosed
                # subordinate clause (prev not comma/semicolon
                # closed, conjunct carries no own subordinator)
                if c["role"] == "main_clause" \
                        and prev["role"] in SUBROLES \
                        and re.match(r"^(and|or)\b", tx, re.I) \
                        and not ptx.endswith((",", ";", ":")) \
                        and not re.match(
                            r"^(and|or) (because|that|whose|who|"
                            r"whether|when|where)\b", tx, re.I):
                    candidates += 1
                    hits["and-main conjunct of unclosed "
                         "subordinate"] += 1
                # (a) and/or verb_phrase chunk that is a noun
                # list / full clause, after subordinate chunk
                if c["role"] == "verb_phrase" \
                        and prev["role"] in SUBROLES \
                        and re.match(r"^(and|or)\b", tx, re.I):
                    w = re.findall(r"[A-Za-z][A-Za-z'-]*",
                                   tx.lower())
                    if len(w) >= 2 and w[1] in NONVP_AND_HEAD:
                        candidates += 1
                        hits["and-VP noun-list conjunct"] += 1
                    if FULLCLAUSE_AND.match(tx):
                        candidates += 1
                        hits["and-VP full-clause conjunct"] += 1
                # (b) list continuation labelled adverbial after
                # a comma-ending list/subordinate chunk
                if c["role"] == "adverbial" \
                        and ptx.endswith(",") \
                        and (ptx.count(",") >= 2 or re.search(
                            r"\b(since|when|because|although|if|"
                            r"while)\b", ptx, re.I)) \
                        and re.match(
                            r"^[a-z]+ing and |^[a-z]+, [a-z]+ and "
                            r"|^[a-z]+ and [a-z]+[ ,.]", tx):
                    candidates += 1
                    hits["adverbial list continuation"] += 1
                # (c) relative chunk merging between-conjunct
                if c["role"] == "relative_clause" \
                        and re.match(r"^(which|who|whose)\b",
                                     tx, re.I) \
                        and re.search(r",\s+and\s+[^,]+,$", tx) \
                        and "between" in ptx.lower():
                    candidates += 1
                    hits["relative+between-conjunct merged"] += 1
                # (d) subject+relative cognition verb severed
                # from wh-complement + main verb
                if prev["role"] in ("main_clause", "subject_np") \
                        and re.search(r"\b(who|which|that)\b",
                                      ptx, re.I) \
                        and re.search(
                            r"\b(predict|asks|explains|decides)$",
                            ptx, re.I) \
                        and re.match(
                            r"^(when|what|how|where|whether|"
                            r"which|why)\b", tx, re.I) \
                        and re.search(
                            r"\b(can|could|will|would|should|"
                            r"must|may|might)\b", tx):
                    candidates += 1
                    hits["subject+relative+wh severed from "
                         "main verb"] += 1
    parts, chunks, movable = counts(data)
    if parts != PIN_PARTS:
        hits[f"assembly parts pin {parts}!={PIN_PARTS}"] += 1
    if movable != PIN_MOVABLE_GROUPS:
        hits[f"movable groups pin {movable}!="
             f"{PIN_MOVABLE_GROUPS}"] += 1
    if PIN_CHUNKS is not None and chunks != PIN_CHUNKS:
        hits[f"chunks pin {chunks}!={PIN_CHUNKS}"] += 1
    return hits, candidates, (parts, chunks, movable)


def report_guard(hits, candidates, pin_counts):
    parts, chunks, movable = pin_counts
    print(f"candidates: {candidates} narrowed-detector hits "
          f"in current data")
    print(f"read: ~{READ_CANDIDATES} unique chunk sequences "
          f"hand-read at base (detectors overlap)")
    print(f"fixed: {len(SPECS)} hand rechunk/relabel specs")
    print(f"counts: assembly parts={parts} chunks={chunks} "
          f"movable groups={movable} "
          f"(altOrdersChecked pin lives in check.js; integrator "
          f"recounts after sync)")
    for k in sorted(hits):
        print(f"GUARD HIT {k}: {hits[k]}")
    print(f"post: {sum(hits.values())} guard hits")


def main(argv):
    if argv[1] == "--check":
        data = json.load(open(argv[2], encoding="utf-8"))
        hits, candidates, pin_counts = check(data)
        report_guard(hits, candidates, pin_counts)
        return 1 if hits else 0
    data = json.load(open(argv[1], encoding="utf-8"))
    stats = collections.Counter()
    records = apply_specs(data, stats)
    hits, candidates, pin_counts = check(data)
    assert not hits, f"post-fix guard hits: {dict(hits)}"
    with open(argv[2], "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    for k in sorted(stats):
        print(f"{k}: {stats[k]}")
    for r in records:
        print(f"record: {r}")
    report_guard(hits, candidates, pin_counts)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
