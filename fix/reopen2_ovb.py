#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN2 overlay C21/C22 (Tab3).

Base 00b4d0c93623f91b468a73d03fd5142835bc33c2. Owner confirmation
verbatim: "Xác nhận, cứ xử lý repo Language Lab tiếp đi".

Confirmation sample D reopened C21 (generic [nội dung] wrong
masking) with behaviour long (2026/de90 largely_agree b1s1) and
top employee worth far (2026/de144 view_b_stronger b1s2), and C22
(severed assembly chunk) with housing and services | can expand.
(2026/de91 default conclusion). Blocking only, corpus-wide.

Method (Owner): corpus candidate scans, every candidate hand-read,
only hand-confirmed non-constituents hand-fixed as explicit specs;
rules nominate, never generate content.

C21 scan: formula aligned to example_en for all 8,294 records
(0 alignment failures); 23,280 generic [nội dung] fillers.
Candidates: multiword generic filler ending in an adverb /
particle / postmodifier token (long, far, now, then, alone, away,
today, well, again, elsewhere, altogether, apart, ahead, alike,
home, abroad, overnight, itself, enough, upstream, upfront,
halfway, nearby, forward, -ly) or containing worth: 169 filler
instances / 116 unique filler+formula signatures, all hand-read
in context. Worth scan: 10 instances; only top employee worth
far (x3) is NP+worth+adverb with the worth complement outside
the slot (worth / self-worth alone are complete fillers).
Hand-confirmed non-constituent NP+adverb (adverb modifies the
verb / comparative / following clause, or is a phrasal particle,
so an NP-only fill silently drops it): 52 signatures / 51 unique
formulas / 85 records. Fix exposes the adverb tail (worth far /
straight away where two words) outside the bracket in both
tab3 formula and the matching stance slot structure (verified
identical pre-fix on all 85), leaving an NP filler. Hand-read
and rejected as complete constituents (generic residual, not
blocking): NP+alone/itself subject or object postmodifier,
NP+abroad/upstream/ahead/apart/nearby locative postmodifier,
degree/task ahead, way home, trip abroad, danger elsewhere,
long/well enough AdvP, drift apart VP, low-demand overnight /
high upfront modifier stacks.

C22 scan: chunk containing than followed by a modal-initial
chunk: 8 instances / 8,592 assembly parts, all hand-read.
Legitimate (than phrase/clause complete inside subject NP, modal
is the main VP): rather than by brand | may reduce; faster than
they can retrain | may lose (x3); than for other workers | can
be justified (x2). Severed comparative than-NP | modal VP: 2 --
housing and services | can expand. (named) and faster than
authorities | can expand (2026/de119 positive b1s1). Broader
than-in-chunk | verb_phrase-next scan (20 instances) hand-read:
no further severed shape. Rechunk join is byte-exact:
' '.join(old) == ' '.join(new), asserted per spec and present
verbatim in example_en; ids renumbered, precedence remapped,
movable must not intersect a splice (asserted).

Applied ONLY to a scratch copy by this worker
(~/workspace/.reopen2-ovb/); integrator applies sequentially to
academic-v2.json. No commit / merge / deploy from this slice.
Not a completeness claim: guard pins the confirmed signatures;
other masking/severed shapes may remain.

Usage:
  reopen2_ovb.py INPUT_JSON OUTPUT_JSON  # apply + report counts
  reopen2_ovb.py --check INPUT_JSON      # guard only, exit 1 on hit
Guard prints candidates/read/fixed/post counts.
"""
import collections
import json
import re
import sys

# C21: (old formula, new formula); applied to tab3 formula and
# stance slot structure alike (exact match only).
C21_SPECS = [
    # 2025/de12/completely_agree/b2s4 filler 'purchase forward' -> 'purchase' + exposed 'forward'
    ('That [nội dung] may bring a discretionary [nội dung], increasing sales without demonstrating a new practical need.',
     'That [nội dung] may bring a discretionary [nội dung] forward, increasing sales without demonstrating a new practical need.'),
    # 2025/de13/largely_agree/intro2 filler 'art now' -> 'art' + exposed 'now'
    ('While I acknowledge that essential services and [nội dung] deserve [nội dung] when budgets are limited, I largely agree that governments should still fund public [nội dung], within a capped share of spending, because it contributes to the aesthetic appeal and cultural [nội dung] of towns and cities.',
     'While I acknowledge that essential services and [nội dung] deserve [nội dung] when budgets are limited, I largely agree that governments should still fund public [nội dung] now, within a capped share of spending, because it contributes to the aesthetic appeal and cultural [nội dung] of towns and cities.'),
    # 2025/de38/largely_disagree/b2s3 filler 'age alone' -> 'age' + exposed 'alone'
    ('By enforcing stricter traffic laws, improving [nội dung] training, and investing in better [nội dung], governments can save more lives than by raising the [nội dung].',
     'By enforcing stricter traffic laws, improving [nội dung] training, and investing in better [nội dung], governments can save more lives than by raising the [nội dung] alone.'),
    # 2025/de52/completely_agree/b2p2_de52_completely_agree_body2_primary_ill1 filler 'message halfway' -> 'message' + exposed 'halfway'
    ('For instance, a [nội dung] interrupted by a [nội dung] through a difficult [nội dung] may need to reread several lines of [nội dung] before the logic comes back.',
     'For instance, a [nội dung] interrupted by a [nội dung] halfway through a difficult [nội dung] may need to reread several lines of [nội dung] before the logic comes back.'),
    # 2025/de53/completely_disagree/b2s3 filler 'production altogether' -> 'production' + exposed 'altogether'
    ('When firms must pay for emissions and waste, they gain a direct incentive to redesign processes rather than abandon [nội dung].',
     'When firms must pay for emissions and waste, they gain a direct incentive to redesign processes rather than abandon [nội dung] altogether.'),
    # 2025/de87/default/b1s2 filler 'week alone' -> 'week' + exposed 'alone'
    ('Employees who spend most of the [nội dung] may feel disconnected from their [nội dung] and have fewer informal opportunities to exchange ideas.',
     'Employees who spend most of the [nội dung] alone may feel disconnected from their [nội dung] and have fewer informal opportunities to exchange ideas.'),
    # 2025/de93/largely_disagree/b2s1 filler 'good elsewhere' -> 'good' + exposed 'elsewhere'
    ('However, I largely disagree that developing [nội dung] is unjustified or that the same [nội dung] would generally do more [nội dung], as it drives scientific [nội dung] with far-reaching benefits.',
     'However, I largely disagree that developing [nội dung] is unjustified or that the same [nội dung] would generally do more [nội dung] elsewhere, as it drives scientific [nội dung] with far-reaching benefits.'),
    # 2025/de97/largely_agree/b1s4 filler 'education altogether' -> 'education' + exposed 'altogether'
    ('Students who stay engaged in this [nội dung] are more likely to complete a [nội dung] instead of leaving [nội dung].',
     'Students who stay engaged in this [nội dung] are more likely to complete a [nội dung] instead of leaving [nội dung] altogether.'),
    # 2025/de97/largely_agree/b1p2_de97_largely_agree_body1_primary_cons1 filler 'education altogether' -> 'education' + exposed 'altogether'
    ('When teenagers can learn through work they enjoy, they are more likely to complete their training and gain a [nội dung], rather than drifting out of [nội dung].',
     'When teenagers can learn through work they enjoy, they are more likely to complete their training and gain a [nội dung], rather than drifting out of [nội dung] altogether.'),
    # 2025/de113/largely_disagree/b2s5 filler 'risk now' -> 'risk' + exposed 'now'
    ('Treating [nội dung], for instance, is more important than a general [nội dung] campaign because it protects lives that are at [nội dung].',
     'Treating [nội dung], for instance, is more important than a general [nội dung] campaign because it protects lives that are at [nội dung] now.'),
    # 2025/de113/completely_agree/b2g7_n18_de113_completely_agree_b2_113_habit1_s3 filler 'people well' -> 'people' + exposed 'well'
    ('Public [nội dung] should therefore put [nội dung] first in [nội dung] and design services around keeping [nội dung].',
     'Public [nội dung] should therefore put [nội dung] first in [nội dung] and design services around keeping [nội dung] well.'),
    # 2026/de1/default/b2_six_p_detail filler 'time well' -> 'time' + exposed 'well'
    ('To use that limited [nội dung], the [nội dung] must decide which details help explain the event before writing them down.',
     'To use that limited [nội dung] well, the [nội dung] must decide which details help explain the event before writing them down.'),
    # 2026/de5/largely_agree/b1_six_p_result filler 'city then' -> 'city' + exposed 'then'
    ('Cleaner [nội dung] in that [nội dung] reduces a [nội dung] locally, even before other countries adopt the same measures.',
     'Cleaner [nội dung] in that [nội dung] then reduces a [nội dung] locally, even before other countries adopt the same measures.'),
    # 2026/de9/largely_agree/b2_six_p_branch filler 'health risk far' -> 'health risk' + exposed 'far'
    ('Reliable [nội dung] and basic medical treatment can make an ordinary [nội dung] easier for a [nội dung] to manage.',
     'Reliable [nội dung] and basic medical treatment can make an ordinary [nội dung] far easier for a [nội dung] to manage.'),
    # 2026/de10/largely_disagree/b2s1 filler 'behaviour long' -> 'behaviour' + exposed 'long'
    ('Family influence remains fundamental because parents shape values, language, emotional [nội dung] and [nội dung] before and outside [nội dung] hours.',
     'Family influence remains fundamental because parents shape values, language, emotional [nội dung] and [nội dung] long before and outside [nội dung] hours.'),
    # 2026/de10/largely_agree/b1s1 filler 'behaviour long' -> 'behaviour' + exposed 'long'
    ('Admittedly, family influence remains fundamental because parents shape values, language, emotional [nội dung] and [nội dung] before and outside [nội dung] hours.',
     'Admittedly, family influence remains fundamental because parents shape values, language, emotional [nội dung] and [nội dung] long before and outside [nội dung] hours.'),
    # 2026/de11/largely_agree/b2_six_p_detail filler 'problem straight away' -> 'problem' + exposed 'straight away'
    ('Interactive exercises can show immediately whether the answer is correct and let the [nội dung] try a similar [nội dung].',
     'Interactive exercises can show immediately whether the answer is correct and let the [nội dung] try a similar [nội dung] straight away.'),
    # 2026/de12/largely_agree/intro1 filler 'good elsewhere' -> 'good' + exposed 'elsewhere'
    ('[nội dung] contend that funding work on [nội dung] for exploring [nội dung] cannot be defended while the same resources could do more [nội dung].',
     '[nội dung] contend that funding work on [nội dung] for exploring [nội dung] cannot be defended while the same resources could do more [nội dung] elsewhere.'),
    # 2026/de17/largely_disagree/b2_six_p_result filler 'contact long' -> 'contact' + exposed 'long'
    ('Avoiding such [nội dung] was a vital [nội dung] to maintain [nội dung] before many of [nội dung] shared problems emerged.',
     'Avoiding such [nội dung] was a vital [nội dung] to maintain [nội dung] long before many of [nội dung] shared problems emerged.'),
    # 2026/de18/disadvantages_outweigh/b1_six_p_result filler 'revision now' -> 'revision' + exposed 'now'
    ('[nội dung] who might otherwise postpone [nội dung] has a [nội dung] to start early [nội dung] to contribute to the [nội dung].',
     '[nội dung] who might otherwise postpone [nội dung] now has a [nội dung] to start early [nội dung] to contribute to the [nội dung].'),
    # 2026/de19/view_a_stronger/b1_six_p_result filler 'custom then' -> 'custom' + exposed 'then'
    ('The [nội dung] who still know the [nội dung] have fewer opportunities to show newcomers how to use it outside a [nội dung].',
     'The [nội dung] who still know the [nội dung] then have fewer opportunities to show newcomers how to use it outside a [nội dung].'),
    # 2026/de31/view_b_stronger/b2s1 filler 'endurance then' -> 'endurance' + exposed 'then'
    ('[nội dung] are unsuitable for an equal [nội dung] in these forces because the [nội dung] cannot be divided in [nội dung] into [nội dung] duties and [nội dung] ones: a [nội dung] or [nội dung] who is fully deployable may have to carry [nội dung] equipment, [nội dung] a violent suspect or [nội dung] a [nội dung] without warning, and average biological differences in [nội dung] and [nội dung] affect the whole [nội dung], not only the individual.',
     '[nội dung] are unsuitable for an equal [nội dung] in these forces because the [nội dung] cannot be divided in [nội dung] into [nội dung] duties and [nội dung] ones: a [nội dung] or [nội dung] who is fully deployable may have to carry [nội dung] equipment, [nội dung] a violent suspect or [nội dung] a [nội dung] without warning, and average biological differences in [nội dung] and [nội dung] then affect the whole [nội dung], not only the individual.'),
    # 2026/de38/largely_agree/b1_six_p_branch filler 'time away' -> 'time' + exposed 'away'
    ('A [nội dung] can make a fixed waiting [nội dung] more enjoyable without taking [nội dung] from another [nội dung].',
     'A [nội dung] can make a fixed waiting [nội dung] more enjoyable without taking [nội dung] away from another [nội dung].'),
    # 2026/de38/largely_agree/b1_six_p_result filler 'device away' -> 'device' + exposed 'away'
    ('When the train arrives, the waiting [nội dung] has a natural end and the [nội dung] can put the [nội dung].',
     'When the train arrives, the waiting [nội dung] has a natural end and the [nội dung] can put the [nội dung] away.'),
    # 2026/de43/default/b1_six_p_detail filler 'task well' -> 'task' + exposed 'well'
    ('[nội dung] who performs a [nội dung] after a [nội dung] may still struggle to read an updated [nội dung] or record a [nội dung] clearly.',
     '[nội dung] who performs a [nội dung] well after a [nội dung] may still struggle to read an updated [nội dung] or record a [nội dung] clearly.'),
    # 2026/de46/largely_agree/b1_six_p_detail filler 'food long' -> 'food' + exposed 'long'
    ('[nội dung] who leaves without savings may have to cover rent and [nội dung] before a new [nội dung] makes an offer.',
     '[nội dung] who leaves without savings may have to cover rent and [nội dung] long before a new [nội dung] makes an offer.'),
    # 2026/de46/largely_agree/b2_six_p_branch filler 'worker home' -> 'worker' + exposed 'home'
    ('Temporary [nội dung] may pass after a change in tasks, but persistent [nội dung] can follow a [nội dung] every [nội dung].',
     'Temporary [nội dung] may pass after a change in tasks, but persistent [nội dung] can follow a [nội dung] home every [nội dung].'),
    # 2026/de62/integrated/intro1 filler 'university alike' -> 'university' + exposed 'alike'
    ('[nội dung] divides over whether the state should fund schooling and [nội dung] for [nội dung], or whether undergraduates [nội dung] to meet their own [nội dung] costs.',
     '[nội dung] divides over whether the state should fund schooling and [nội dung] alike for [nội dung], or whether undergraduates [nội dung] to meet their own [nội dung] costs.'),
    # 2026/de64/largely_agree/intro1 filler 'children away' -> 'children' + exposed 'away'
    ('Whether mothers and fathers [nội dung] to steer their [nội dung] from [nội dung] hours of [nội dung] towards more exercise and active play is disputed.',
     'Whether mothers and fathers [nội dung] to steer their [nội dung] away from [nội dung] hours of [nội dung] towards more exercise and active play is disputed.'),
    # 2026/de66/integrated/b1_six_p_detail filler 'car ownership today' -> 'car ownership' + exposed 'today'
    ('With higher [nội dung], [nội dung] might attract trips previously made at another [nội dung] or by another means.',
     'With higher [nội dung] today, [nội dung] might attract trips previously made at another [nội dung] or by another means.'),
    # 2026/de70/largely_disagree/b1s1 filler 'home then' -> 'home' + exposed 'then'
    ('Admittedly, the [nội dung] after [nội dung] creates intensive [nội dung] needs that should not fall entirely on mothers, and many fathers want to be at [nội dung].',
     'Admittedly, the [nội dung] after [nội dung] creates intensive [nội dung] needs that should not fall entirely on mothers, and many fathers want to be at [nội dung] then.'),
    # 2026/de71/disadvantages_outweigh/b2_six_p_detail filler 'packet then' -> 'packet' + exposed 'then'
    ('[nội dung] of the [nội dung] pay [nội dung] goes towards [nội dung] or old purchases, leaving less [nội dung] for current expenses.',
     '[nội dung] of the [nội dung] pay [nội dung] then goes towards [nội dung] or old purchases, leaving less [nội dung] for current expenses.'),
    # 2026/de71/disadvantages_outweigh/b2_six_p_result filler 'card again' -> 'card' + exposed 'again'
    ('The [nội dung] may use the [nội dung] to fill that [nội dung] and carry an even larger balance into the following [nội dung].',
     'The [nội dung] may use the [nội dung] again to fill that [nội dung] and carry an even larger balance into the following [nội dung].'),
    # 2026/de73/view_a_stronger/b2_six_p_result filler 'task then' -> 'task' + exposed 'then'
    ('A second sorting [nội dung] shows the [nội dung] which misconceptions still need to be addressed.',
     'A second sorting [nội dung] then shows the [nội dung] which misconceptions still need to be addressed.'),
    # 2026/de89/default/b1_six_p_result filler 'race then' -> 'race' + exposed 'then'
    ('A later [nội dung] offers a [nội dung] to check whether that specific change improved [nội dung].',
     'A later [nội dung] then offers a [nội dung] to check whether that specific change improved [nội dung].'),
    # 2026/de90/largely_agree/b1s1 filler 'behaviour long' -> 'behaviour' + exposed 'long'
    ('Admittedly, schools should not replace parental [nội dung] because families establish [nội dung] values and [nội dung] before formal schooling.',
     'Admittedly, schools should not replace parental [nội dung] because families establish [nội dung] values and [nội dung] long before formal schooling.'),
    # 2026/de90/largely_disagree/intro2 filler 'behaviour long' -> 'behaviour' + exposed 'long'
    ('I largely disagree that schools are responsible for teaching [nội dung] as well as providing formal [nội dung]. Schools do teach and maintain the conduct needed in a shared [nội dung], but families, who establish [nội dung] values and [nội dung] before formal schooling, carry the main [nội dung] for [nội dung] generally.',
     'I largely disagree that schools are responsible for teaching [nội dung] as well as providing formal [nội dung]. Schools do teach and maintain the conduct needed in a shared [nội dung], but families, who establish [nội dung] values and [nội dung] long before formal schooling, carry the main [nội dung] for [nội dung] generally.'),
    # 2026/de90/largely_disagree/b2s1 filler 'behaviour long' -> 'behaviour' + exposed 'long'
    ('Schools should not replace parental [nội dung] because families establish [nội dung] values and [nội dung] before formal schooling.',
     'Schools should not replace parental [nội dung] because families establish [nội dung] values and [nội dung] long before formal schooling.'),
    # 2026/de93/disadvantages_outweigh/b2_six_p_result filler 'misuse long' -> 'misuse' + exposed 'long'
    ('[nội dung] named in the records may have to deal with [nội dung] after the original [nội dung] has been closed.',
     '[nội dung] named in the records may have to deal with [nội dung] long after the original [nội dung] has been closed.'),
    # 2026/de94/view_a_stronger/b1_six_p_result filler 'visitor then' -> 'visitor' + exposed 'then'
    ('The [nội dung] has evidence to weigh instead of relying on a single account of what happened.',
     'The [nội dung] then has evidence to weigh instead of relying on a single account of what happened.'),
    # 2026/de96/integrated/conclusion filler 'protection now' -> 'protection' + exposed 'now'
    ('Neither [nội dung] wins outright: broader pressures must be tackled because they threaten many species at once, while a species facing imminent [nội dung] needs direct [nội dung], since that [nội dung] cannot be reversed; [nội dung] follows irreversibility and the [nội dung] left to act.',
     'Neither [nội dung] wins outright: broader pressures must be tackled because they threaten many species at once, while a species facing imminent [nội dung] needs direct [nội dung] now, since that [nội dung] cannot be reversed; [nội dung] follows irreversibility and the [nội dung] left to act.'),
    # 2026/de120/largely_disagree/b2s2 filler 'fee upfront' -> 'fee' + exposed 'upfront'
    ('[nội dung] benefits society when graduates provide needed services, and charging the full [nội dung] can also exclude capable applicants before they have any graduate [nội dung].',
     '[nội dung] benefits society when graduates provide needed services, and charging the full [nội dung] upfront can also exclude capable applicants before they have any graduate [nội dung].'),
    # 2026/de120/largely_disagree/conclusion filler 'fee upfront' -> 'fee' + exposed 'upfront'
    ('I largely disagree that students should pay the full cost of [nội dung]. A shared funding [nội dung] recognises that higher [nội dung] can benefit others and protects access for capable applicants who cannot afford the full [nội dung].',
     'I largely disagree that students should pay the full cost of [nội dung]. A shared funding [nội dung] recognises that higher [nội dung] can benefit others and protects access for capable applicants who cannot afford the full [nội dung] upfront.'),
    # 2026/de120/largely_agree/b2s2 filler 'fee upfront' -> 'fee' + exposed 'upfront'
    ('Requiring graduates to repay the full amount prevents that cost from falling on taxpayers who may not attend [nội dung], while income-linked repayment means nobody has to find the full [nội dung].',
     'Requiring graduates to repay the full amount prevents that cost from falling on taxpayers who may not attend [nội dung], while income-linked repayment means nobody has to find the full [nội dung] upfront.'),
    # 2026/de123/advantages_outweigh/b2_six_p_result filler 'life well' -> 'life' + exposed 'well'
    ('These choices can improve daily [nội dung] beyond the [nội dung] of buying something new.',
     'These choices can improve daily [nội dung] well beyond the [nội dung] of buying something new.'),
    # 2026/de125/integrated/intro1 filler 'life today' -> 'life' + exposed 'today'
    ('People have different views about whether growing old is entirely [nội dung] or whether older people enjoy a better [nội dung] than in the past.',
     'People have different views about whether growing old is entirely [nội dung] or whether older people enjoy a better [nội dung] today than in the past.'),
    # 2026/de136/default/intro1 filler 'role today' -> 'role' + exposed 'today'
    ('News plays a crucial [nội dung] and influences people more than it did in the past.',
     'News plays a crucial [nội dung] today and influences people more than it did in the past.'),
    # 2026/de144/integrated/b1s2 filler 'top employee worth far' -> 'top employee' + exposed 'worth far'
    ('[nội dung], [nội dung] for [tính từ bổ nghĩa] organisations and [nội dung] can make a [nội dung] more than an average [nội dung] to an [nội dung].',
     '[nội dung], [nội dung] for [tính từ bổ nghĩa] organisations and [nội dung] can make a [nội dung] worth far more than an average [nội dung] to an [nội dung].'),
    # 2026/de148/largely_agree/b2_six_p_result filler 'device then' -> 'device' + exposed 'then'
    ('Replacing the [nội dung] seems desirable even though the practical benefit is limited.',
     'Replacing the [nội dung] then seems desirable even though the practical benefit is limited.'),
    # 2026/de148/completely_agree/b2_six_p_detail filler 'attention away' -> 'attention' + exposed 'away'
    ('The lower [nội dung] per [nội dung] can draw [nội dung] from whether the [nội dung] will use all [nội dung].',
     'The lower [nội dung] per [nội dung] can draw [nội dung] away from whether the [nội dung] will use all [nội dung].'),
    # 2026/de154/disadvantages_outweigh/b1_six_p_branch filler 'household far' -> 'household' + exposed 'far'
    ('A [nội dung] from a [nội dung] shop can store several days of perishable groceries if it has a [nội dung].',
     'A [nội dung] far from a [nội dung] shop can store several days of perishable groceries if it has a [nội dung].'),
]

# C22: (old chunk texts, [(role, text), ...] new chunks)
C22_SPECS = [
    (["when concentrated opportunities attract residents faster "
      "than housing and services",
      "can expand."],
     [("subordinate_clause",
       "when concentrated opportunities attract residents faster "
       "than housing and services can expand.")]),
    (["growth at this scale often overwhelms housing, transport "
      "and environmental systems faster than authorities",
      "can expand",
      "them."],
     [("subject_np", "growth at this scale"),
      ("verb_phrase", "often overwhelms"),
      ("complement",
       "housing, transport and environmental systems faster than "
       "authorities can expand them.")]),
]

CANDIDATE_TAILS = {
    "long", "far", "now", "then", "alone", "away", "today",
    "well", "again", "elsewhere", "altogether", "apart", "ahead",
    "alike", "home", "abroad", "overnight", "itself", "enough",
    "upstream", "upfront", "together", "back", "forth", "aside",
    "there", "here", "everywhere", "somewhere", "anywhere",
    "nowhere", "instead", "otherwise", "hence", "thus", "too",
    "indeed", "perhaps", "probably", "certainly", "already",
    "still", "also", "just", "even", "only", "really", "very",
    "quite", "rather", "much", "often", "always", "never",
    "soon", "early", "late", "fast", "hard", "easily", "quickly",
    "slowly", "fully", "partly", "mainly", "largely", "widely",
    "highly", "deeply", "strongly", "clearly", "simply",
    "merely", "hardly", "nearly", "almost", "especially",
    "particularly", "generally", "usually", "normally",
    "typically", "frequently", "rarely", "sometimes",
    "eventually", "finally", "initially", "currently",
    "recently", "directly", "effectively", "properly",
    "carefully", "seriously", "significantly", "substantially",
    "considerably", "greatly", "heavily", "closely", "firmly",
    "freely", "openly", "actively", "constantly", "gradually",
    "rapidly", "steadily", "sharply", "relatively",
    "increasingly", "inevitably", "naturally", "obviously",
    "truly", "genuinely", "actually", "basically", "essentially",
    "fundamentally", "ultimately", "moreover", "furthermore",
    "nevertheless", "meanwhile", "consequently", "besides",
    "possibly", "definitely", "surely", "likely", "halfway",
    "nearby", "forward",
}
# Hand-read pool at base: 169 instances / 116 signatures (C21)
# + 8 than|modal instances (C22). Fixed: 85 records / 51
# formulas (C21) + 2 rechunks (C22).
READ_CANDIDATES = 169 + 8
FIXED_RECORDS = 85 + 2


def iter_stances(data):
    for prompt in data["prompts"]:
        for stance_id, stance in prompt["stances"].items():
            yield prompt, stance_id, stance


def iter_records(data):
    for prompt, stance_id, stance in iter_stances(data):
        for t in stance.get("tab3_sentence_structure", []):
            yield prompt, stance_id, stance, t


def assemblies(t):
    a = t["assembly"]
    return a if isinstance(a, list) else [a]


def fillers(formula, en):
    """Align bracket slots in formula to en; None if misaligned."""
    parts = re.split(r"(\[[^\]]+\])", formula)
    pos, out = 0, []
    for i, p in enumerate(parts):
        if p.startswith("["):
            nxt = parts[i + 1] if i + 1 < len(parts) else ""
            if nxt == "":
                out.append((p, en[pos:]))
                pos = len(en)
            else:
                idx = en.find(nxt, pos)
                if idx < 0:
                    return None
                out.append((p, en[pos:idx]))
                pos = idx
        else:
            if not en.startswith(p, pos):
                return None
            pos += len(p)
    return out if pos == len(en) else None


def splice(part, start, old_len, new_chunks):
    """Replace chunks[start:start+old_len] with new_chunks,
    renumber ids, remap precedence. Movable must not intersect."""
    chunks = part["chunks"]
    old_ids = [c["id"] for c in chunks]
    splice_ids = set(old_ids[start:start + old_len])
    for group in part.get("movable", []):
        assert not (set(group["ids"]) & splice_ids), \
            f"movable intersects splice: {group}"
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
        group["ids"] = [f"c{new_index[i] + 1}" for i in group["ids"]]
        if "variants" in group:
            group["variants"] = {
                f"c{new_index[k] + 1}": v
                for k, v in group["variants"].items()}


def apply_specs(data, stats):
    formula_map = dict(C21_SPECS)
    assert len(formula_map) == len(C21_SPECS)
    for prompt, stance_id, stance in iter_stances(data):
        for slot in stance.get("slots", []):
            if slot.get("structure") in formula_map:
                slot["structure"] = formula_map[slot["structure"]]
                stats["C21 slot structure fixed"] += 1
        for t in stance.get("tab3_sentence_structure", []):
            if t["formula"] in formula_map:
                t["formula"] = formula_map[t["formula"]]
                stats["C21 formula fixed"] += 1
    # Every C21 spec present post-fix (idempotency).
    present = {t["formula"] for _, _, _, t in iter_records(data)}
    missing = [new[:60] for _, new in C21_SPECS
               if new not in present]
    assert not missing, f"C21 specs unmatched: {missing}"
    for old, new in C22_SPECS:
        assert " ".join(old) == " ".join(x for _, x in new), old
    by_first = collections.defaultdict(list)
    for si, (old, new) in enumerate(C22_SPECS):
        by_first[old[0]].append(si)
    matched = set()
    for prompt, stance_id, stance, t in iter_records(data):
        for part in assemblies(t):
            changed = True
            while changed:
                changed = False
                texts = [c["text"] for c in part["chunks"]]
                for i, txt in enumerate(texts):
                    for si in by_first.get(txt, []):
                        old, new = C22_SPECS[si]
                        if texts[i:i + len(old)] == old:
                            assert " ".join(old) in t["example_en"]
                            splice(part, i, len(old), new)
                            stats["C22 rechunk"] += 1
                            matched.add(si)
                            changed = True
                            break
                    if changed:
                        break
    by_new_first = collections.defaultdict(list)
    for si, (old, new) in enumerate(C22_SPECS):
        by_new_first[new[0][1]].append(si)
    present_chunks = set()
    for prompt, stance_id, stance, t in iter_records(data):
        for part in assemblies(t):
            texts = [c["text"] for c in part["chunks"]]
            for i, txt in enumerate(texts):
                for si in by_new_first.get(txt, []):
                    new_texts = [x for _, x in C22_SPECS[si][1]]
                    if texts[i:i + len(new_texts)] == new_texts:
                        present_chunks.add(si)
    missing = [C22_SPECS[i][0][0][:60]
               for i in range(len(C22_SPECS))
               if i not in matched and i not in present_chunks]
    assert not missing, f"C22 specs unmatched: {missing}"
    stats["C21 specs total"] = len(C21_SPECS)
    stats["C22 specs total"] = len(C22_SPECS)


def check(data):
    """Guard: confirmed old signatures absent; alignment and
    chunk join byte-exact. Returns (hits, candidate_count)."""
    hits = collections.Counter()
    candidates = 0
    old_formulas = {old for old, _ in C21_SPECS}
    for prompt, stance_id, stance in iter_stances(data):
        for slot in stance.get("slots", []):
            if slot.get("structure") in old_formulas:
                hits["C21 old slot structure"] += 1
    for prompt, stance_id, stance, t in iter_records(data):
        if t["formula"] in old_formulas:
            hits["C21 old formula"] += 1
        aligned = fillers(t["formula"], t["example_en"])
        if aligned is None:
            hits["formula/en misalignment"] += 1
        else:
            for label, filler in aligned:
                if label != "[nội dung]":
                    continue
                w = re.findall(r"[A-Za-z][A-Za-z'-]*", filler)
                if len(w) >= 2 and (w[-1].lower()
                                    in CANDIDATE_TAILS
                                    or w[-1].lower().endswith("ly")
                                    or "worth" in
                                    [x.lower() for x in w]):
                    candidates += 1
        for part in assemblies(t):
            texts = [c["text"] for c in part["chunks"]]
            if " ".join(texts) not in t["example_en"] and \
                    " ".join(texts).replace(
                        "Intelligence it is claimed,",
                        "Intelligence, it is claimed,") \
                    not in t["example_en"]:
                # HT-06 B6 parenthetical comma renderer-inserted
                hits["chunk join not byte-exact in EN"] += 1
            for old, new in C22_SPECS:
                for i in range(len(texts) - len(old) + 1):
                    if texts[i:i + len(old)] == old:
                        hits["C22 confirmed severed signature"] += 1
    return hits, candidates


def report_guard(hits, candidates):
    print(f"candidates: {candidates} current generic "
          f"NP+adverb/worth filler instances "
          f"(+ than|modal scan in slice report)")
    print(f"read: {READ_CANDIDATES} candidate instances "
          f"hand-read at base (169 C21 + 8 C22)")
    print(f"fixed: {FIXED_RECORDS} records "
          f"(85 C21 formula+structure, 2 C22 rechunk)")
    for k in sorted(hits):
        print(f"GUARD HIT {k}: {hits[k]}")
    print(f"post: {sum(hits.values())} guard hits")


def main(argv):
    if argv[1] == "--check":
        data = json.load(open(argv[2], encoding="utf-8"))
        hits, candidates = check(data)
        report_guard(hits, candidates)
        return 1 if hits else 0
    data = json.load(open(argv[1], encoding="utf-8"))
    stats = collections.Counter()
    apply_specs(data, stats)
    hits, candidates = check(data)
    assert not hits, f"post-fix guard hits: {dict(hits)}"
    with open(argv[2], "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    for k in sorted(stats):
        print(f"{k}: {stats[k]}")
    report_guard(hits, candidates)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
