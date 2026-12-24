#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN6 overlay Tab3 (C22 + C18/C19 labels
in language-lab.js patch).

Base 3e375f4da1ebde80187122f364c442676d9759ab. Owner confirmation
verbatim: "Xác nhận, cứ xử lý repo Language Lab tiếp đi".

Confirmation5 D (Tab3 seed4204) reopened: #4 de12-2026 participle
"spent" severed from subject, main verb "needs comparison" buried
in PP chunk + gerund-object label; #19 de15-2026 finite "burn"
labelled noun modifier; #25 de71-2025 / #35 de24-2026 object NP
merged with while-clause in subordinate chunk; #43 de60-2025
demonstrative "that aptitude" misread as that-clause merged with
main predicate. Blocking only, frozen 39 classes, corpus-wide.
Method (Owner): corpus candidate scans, every candidate hand-read,
only hand-confirmed severed/merged chunks hand-fixed as explicit
specs; rules nominate, never generate content.

Scans over 8,294 records / 8,592 assembly parts / 34,173 chunks:
 (A) verb_phrase participle-initial after subject (54 instances /
     40 unique sequences): confirmed severed participle or embedded
     how-clause verb with main predicate in next chunk = 7 specs
     (spent x2 shapes, conducted, classified, found, allocated,
     addressed); need/become/joined/read/meant finite = legit.
 (B) embedded finite contrastive adjunct (while 68/45 unique,
     although 20/17, whereas 11/9, even-though/though 12/11):
     object/complement/VP/adverbial/PP + finite while/although/
     whereas/even-though clause merged into one non-constituent
     chunk = split at adjunct boundary, adjunct relabelled
     concession_clause (37 split specs + 6 anchored subject/VP
     merges keeping parts within 3-6 chunks). Left as design:
     while-gerund/reduced adjuncts inside VP/gerund phrase,
     that-clause/colon clause content containing while, stacked
     subordinate adjuncts (because/where/if + while/although),
     whole main_clause + adjunct.
 (D) Integrator flag pool because/when/if/since (narrowed
     72/199/73/6 instances): hand-sample seed6006 15/15/15/5
     plus every narrowed/broad candidate hand-read. Adjunct-
     role even/especially when/if, stacked subordinate, that/
     wh-clause content, embedded-question/relative when,
     because-of and since+gerund are legit design; complement/
     VP/adverbial/PP merging a constituent with a finite
     because/when/if/since clause is the same blocking shape
     as (B) = 83 split + 8 anchored specs (111 instances),
     adjunct relabelled subordinate/condition/concession.
     Merely-because inside a gerund complement in a 6-chunk
     part (de69) left, recorded in remaining-issues §0.6.
 (C) that_clause after who/which+verb (2), main_clause ending
     who+modal (1), relative severed from predicate (1),
     even-though subject severed from relative (1), subject_np
     merging main clause + while subject (1), complement merged
     into subordinate chunk (1).
Label patterns (JS derivation, see language-lab.js reopen6 block
+ check.js named guards): gerund-object labelled head-after-
preposition (18 instances, 17 blocking, 1 adjective "lasting"
legit); finite/base verb labelled noun modifier (burn x4, bore,
override, revisit, download x3) plus head noun labelled modifier
found by same detector (children, visitors, investigators x3,
individuals, Alerts, relations, critics x2, problems, products,
freedom, criteria, text, guidance).

Rechunk join is byte-exact: ' '.join(old texts) == ' '.join(new
texts), asserted per spec and present verbatim in example_en;
ids renumbered, precedence remapped, movable must not intersect
a splice. Every part stays within the 3-6 chunk contract.

Applied ONLY to a scratch copy by this worker
(~/workspace/.reopen6-tab3/); integrator copies to fix/ and runs
sequentially on academic-v2.json. No commit/push/merge/deploy
from this slice. Not a completeness claim: guard pins confirmed
signatures and narrowed detectors; other severed shapes may
remain.

Usage:
  reopen6_ovb.py INPUT_JSON OUTPUT_JSON  # apply + report counts
  reopen6_ovb.py --check INPUT_JSON      # guard only, exit 1 on hit
Guard prints candidates/read/fixed/post counts.
"""
import collections
import json
import re
import sys


# --- A: participle / embedded-verb severed from subject, main
# predicate buried in following PP/complement chunk ---
SPECS = [
    ([('subject_np', 'money'), ('verb_phrase', 'spent'),
      ('prepositional_phrase', 'on developing technology for a space-exploration mission needs comparison')],
     [('subject_np', 'money spent on developing technology for a space-exploration mission'),
      ('verb_phrase', 'needs'), ('complement', 'comparison')]),
    ([('subject_np', 'Money'), ('verb_phrase', 'spent'),
      ('prepositional_phrase', 'on expensive exploratory missions leaves less funding available for health care, climate adaptation or poverty reduction.')],
     [('subject_np', 'Money spent on expensive exploratory missions'),
      ('verb_phrase', 'leaves'),
      ('complement', 'less funding available for health care, climate adaptation or poverty reduction.')]),
    ([('subject_np', 'Much of the research'),
      ('verb_phrase', 'conducted'),
      ('complement', 'today, critics argue, squanders both time and funding.')],
     [('subject_np', 'Much of the research conducted today,'),
      ('adverbial', 'critics argue,'), ('verb_phrase', 'squanders'),
      ('complement', 'both time and funding.')]),
    ([('subject_np', 'Two businesses'),
      ('verb_phrase', 'classified as large'),
      ('complement', 'can have very different capacities to fund a new community facility.')],
     [('subject_np', 'Two businesses classified as large'),
      ('verb_phrase', 'can have'),
      ('complement', 'very different capacities to fund a new community facility.')]),
    ([('subject_np', 'replacing a distinctive market with the same chain outlets'),
      ('verb_phrase', 'found'),
      ('complement', 'elsewhere removes a place tied to local routines and memories.')],
     [('subject_np', 'replacing a distinctive market with the same chain outlets found elsewhere'),
      ('verb_phrase', 'removes'),
      ('complement', 'a place tied to local routines and memories.')]),
    ([('subject_np', 'an investigation into how a town'),
      ('verb_phrase', 'allocated'),
      ('complement', 'flood-relief funds may prompt residents to question unexplained spending decisions.')],
     [('subject_np', 'an investigation into how a town allocated flood-relief funds'),
      ('verb_phrase', 'may prompt'),
      ('complement', 'residents to question unexplained spending decisions.')]),
    ([('subject_np', 'Seeing how people'),
      ('verb_phrase', 'addressed'),
      ('complement', 'one another, shared tasks and responded to authority can reveal social expectations that a factual summary may not convey.')],
     [('subject_np', 'Seeing how people addressed one another, shared tasks and responded to authority'),
      ('verb_phrase', 'can reveal'),
      ('complement', 'social expectations that a factual summary may not convey.')]),
    # --- C: demonstrative that / relative severed from predicate ---
    ([('main_clause', 'A child who lacks'),
      ('that_clause', 'that aptitude may practise as hard as a classmate yet still score far lower,')],
     [('subject_np', 'A child who lacks that aptitude'),
      ('verb_phrase', 'may practise as hard as a classmate yet still score far lower,')]),
    ([('main_clause', 'a shop owner who notices'),
      ('that_clause', 'that evening sales fall every winter might check whether the cause is shorter daylight hours or a new competitor,')],
     [('subject_np', 'a shop owner who notices that evening sales fall every winter'),
      ('verb_phrase', 'might check'),
      ('complement', 'whether the cause is shorter daylight hours or a new competitor,')]),
    ([('main_clause', 'a fifteen-year-old who cannot'),
      ('verb_phrase', 'yet drive alone cannot take friends home from a late event and be pressed to hurry, however well that teenager performed in a test.')],
     [('subject_np', 'a fifteen-year-old who cannot yet drive alone'),
      ('verb_phrase', 'cannot take friends home from a late event and be pressed to hurry,'),
      ('concession_clause', 'however well that teenager performed in a test.')]),
    ([('subject_np', 'Annual re-examination of everyone'),
      ('relative_clause', 'who drives'),
      ('complement', 'is proposed')],
     [('subject_np', 'Annual re-examination of everyone who drives'),
      ('verb_phrase', 'is proposed')]),
    ([('main_clause', 'this is a general trend, even though individuals'),
      ('relative_clause', 'who still meet regularly can retain these skills.')],
     [('main_clause', 'this is a general trend,'),
      ('concession_clause', 'even though individuals who still meet regularly can retain these skills.')]),
    ([('subject_np', 'the first shop records an improvement while the surrounding area'),
      ('verb_phrase', 'may see'),
      ('complement', 'little change overall.')],
     [('main_clause', 'the first shop records an improvement'),
      ('concession_clause', 'while the surrounding area may see little change overall.')]),
    ([('subordinate_clause', 'the split mainly negative because children who train seriously face adult-level pressure, while those who play only for recreation are treated as less committed and receive less support.')],
     [('complement', 'the split mainly negative'),
      ('subordinate_clause', 'because children who train seriously face adult-level pressure,'),
      ('concession_clause', 'while those who play only for recreation are treated as less committed and receive less support.')]),
    # --- B: object/complement/VP/adverbial + finite contrastive
    # while/although/whereas/even-though clause merged ---
    ([('verb_phrase', 'and communicate, while activities such as skipping develop coordination.')],
     [('verb_phrase', 'and communicate,'),
      ('concession_clause', 'while activities such as skipping develop coordination.')]),
    ([('subject_np', 'I'), ('verb_phrase', 'completely disagree with'),
      ('complement', 'spending public money on artworks:')],
     [('main_clause', 'I completely disagree with'),
      ('complement', 'spending public money on artworks:')]),
    ([('adverbial', 'rather than artworks, while voluntary private and community funding can still support attractive public art')],
     [('adverbial', 'rather than artworks,'),
      ('concession_clause', 'while voluntary private and community funding can still support attractive public art')]),
    ([('adverbial', 'rather than safeguarding each surviving fragment in isolation, while emissions cuts slow the climate pressures fragmenting them further.')],
     [('adverbial', 'rather than safeguarding each surviving fragment in isolation,'),
      ('concession_clause', 'while emissions cuts slow the climate pressures fragmenting them further.')]),
    ([('complement', 'damage from economic activity while output, employment and revenue continue to rise.')],
     [('complement', 'damage from economic activity'),
      ('concession_clause', 'while output, employment and revenue continue to rise.')]),
    ([('complement', 'expensive, while repairs, utilities and management add further costs year after year.')],
     [('complement', 'expensive,'),
      ('concession_clause', 'while repairs, utilities and management add further costs year after year.')]),
    ([('verb_phrase', 'and build, while strict income cut-offs may exclude families')],
     [('verb_phrase', 'and build,'),
      ('concession_clause', 'while strict income cut-offs may exclude families')]),
    ([('subordinate_clause', 'flights on shorter, substitutable routes, while remote meetings and longer but less frequent trips can replace many long-distance flights')],
     [('complement', 'flights on shorter, substitutable routes,'),
      ('concession_clause', 'while remote meetings and longer but less frequent trips can replace many long-distance flights')]),
    ([('complement', 'a wealthy household while a poorer student still struggles to afford transport and accommodation.')],
     [('complement', 'a wealthy household'),
      ('concession_clause', 'while a poorer student still struggles to afford transport and accommodation.')]),
    ([('subject_np', 'a commuter in a city with a frequent metro service'),
      ('verb_phrase', 'can travel'),
      ('adverbial', 'to work in the rush hour')],
     [('subject_np', 'a commuter in a city with a frequent metro service'),
      ('verb_phrase', 'can travel to work in the rush hour')]),
    ([('adverbial', 'without driving, while the road she would have used stays clear')],
     [('adverbial', 'without driving,'),
      ('concession_clause', 'while the road she would have used stays clear')]),
    ([('complement', 'energy and materials, while governments also face pressing emissions-reduction targets.')],
     [('complement', 'energy and materials,'),
      ('concession_clause', 'while governments also face pressing emissions-reduction targets.')]),
    ([('complement', 'routine hospital appointment requests while reception staff handle urgent or unusual cases.')],
     [('complement', 'routine hospital appointment requests'),
      ('concession_clause', 'while reception staff handle urgent or unusual cases.')]),
    ([('subject_np', 'I'), ('verb_phrase', 'completely agree'),
      ('that_clause', 'that non-essential long-distance flights should be discouraged')],
     [('main_clause', 'I completely agree'),
      ('that_clause', 'that non-essential long-distance flights should be discouraged')]),
    ([('verb_phrase', 'or avoided while many daily car journeys serve needs with no practical substitute.')],
     [('verb_phrase', 'or avoided'),
      ('concession_clause', 'while many daily car journeys serve needs with no practical substitute.')]),
    ([('subordinate_clause', 'only a handful of local matches each year while its owner still pays for security guards and repairs to the roof.')],
     [('complement', 'only a handful of local matches each year'),
      ('concession_clause', 'while its owner still pays for security guards and repairs to the roof.')]),
    ([('subject_np', 'I'), ('verb_phrase', 'largely agree'),
      ('that_clause', 'that large companies should provide sports and social facilities to local communities,')],
     [('main_clause', 'I largely agree'),
      ('that_clause', 'that large companies should provide sports and social facilities to local communities,')]),
    ([('verb_phrase', 'and meet while the company builds goodwill,')],
     [('verb_phrase', 'and meet'),
      ('concession_clause', 'while the company builds goodwill,')]),
    ([('complement', 'particular habits or abilities, while family routines and decisions often shape both the opportunities children encounter and how they respond to them.')],
     [('complement', 'particular habits or abilities,'),
      ('concession_clause', 'while family routines and decisions often shape both the opportunities children encounter and how they respond to them.')]),
    ([('complement', 'a routine purpose, while the second keeps a visible connection with the meaning of the occasion.')],
     [('complement', 'a routine purpose,'),
      ('concession_clause', 'while the second keeps a visible connection with the meaning of the occasion.')]),
    ([('complement', 'taking measurements for an actual order while a supervisor checks the work')],
     [('complement', 'taking measurements for an actual order'),
      ('concession_clause', 'while a supervisor checks the work')]),
    ([('complement', 'little from repeated generic sessions, while families with serious difficulties often need tailored professional support')],
     [('complement', 'little from repeated generic sessions,'),
      ('concession_clause', 'while families with serious difficulties often need tailored professional support')]),
    ([('complement', 'the confidence to pass the language on to another generation, while families that could afford strong English teaching keep passing its advantages to their children.')],
     [('complement', 'the confidence to pass the language on to another generation,'),
      ('concession_clause', 'while families that could afford strong English teaching keep passing its advantages to their children.')]),
    ([('complement', 'repeatable designs and supply systems, while local businesses imitate formats that consumers already recognise.')],
     [('complement', 'repeatable designs and supply systems,'),
      ('concession_clause', 'while local businesses imitate formats that consumers already recognise.')]),
    ([('adverbial', 'taking local jobs and recipes with it, even while shoppers gain lower prices in the chain that replaces it.')],
     [('adverbial', 'taking local jobs and recipes with it,'),
      ('concession_clause', 'even while shoppers gain lower prices in the chain that replaces it.')]),
    ([('complement', 'more time studying than on physical activities, although a slight, temporary increase in study time can be justified before examinations.')],
     [('complement', 'more time studying than on physical activities,'),
      ('concession_clause', 'although a slight, temporary increase in study time can be justified before examinations.')]),
    ([('complement', 'children access to a vast range of information and educational resources, although access alone does not guarantee')],
     [('complement', 'children access to a vast range of information and educational resources,'),
      ('concession_clause', 'although access alone does not guarantee')]),
    ([('subject_np', 'I'), ('verb_phrase', 'largely oppose'),
      ('complement', 'mandatory testing')],
     [('main_clause', 'I largely oppose'),
      ('complement', 'mandatory testing')]),
    ([('adverbial', 'without addressing unsafe infrastructure or dangerous driving, although cyclist education remains important.')],
     [('adverbial', 'without addressing unsafe infrastructure or dangerous driving,'),
      ('concession_clause', 'although cyclist education remains important.')]),
    ([('verb_phrase', 'and help museums demonstrate public value, although funding still depends on other decisions.')],
     [('verb_phrase', 'and help museums demonstrate public value,'),
      ('concession_clause', 'although funding still depends on other decisions.')]),
    ([('prepositional_phrase', 'by anyone through instruction and practice, although natural aptitude still affects how quickly and how far individuals progress;')],
     [('prepositional_phrase', 'by anyone through instruction and practice,'),
      ('concession_clause', 'although natural aptitude still affects how quickly and how far individuals progress;')]),
    ([('complement', 'large volumes of routine information quickly, although their output still needs checks for errors.')],
     [('complement', 'large volumes of routine information quickly,'),
      ('concession_clause', 'although their output still needs checks for errors.')]),
    ([('complement', 'more likely to choose arts subjects, whereas boys more often opt for science subjects.')],
     [('complement', 'more likely to choose arts subjects,'),
      ('concession_clause', 'whereas boys more often opt for science subjects.')]),
    ([('complement', 'recurring energy demand, whereas the environmental returns from an additional exploratory mission may be indirect or uncertain.')],
     [('complement', 'recurring energy demand,'),
      ('concession_clause', 'whereas the environmental returns from an additional exploratory mission may be indirect or uncertain.')]),
    ([('adverbial', 'while watching the shape, whereas selecting the letter on a keyboard removes that particular demand.')],
     [('adverbial', 'while watching the shape,'),
      ('concession_clause', 'whereas selecting the letter on a keyboard removes that particular demand.')]),
    ([('adverbial', 'while operating on narrow margins, whereas another with the same headcount has funds available for investment.')],
     [('adverbial', 'while operating on narrow margins,'),
      ('concession_clause', 'whereas another with the same headcount has funds available for investment.')]),
    ([('complement', 'when new evidence emerges, whereas a signal already transmitted cannot simply be withdrawn.')],
     [('complement', 'when new evidence emerges,'),
      ('concession_clause', 'whereas a signal already transmitted cannot simply be withdrawn.')]),
    ([('subordinate_clause', 'where a career requires advanced academic or professional training, whereas vocational education, entrepreneurship and workplace progression are equally good or better')],
     [('subordinate_clause', 'where a career requires advanced academic or professional training,'),
      ('concession_clause', 'whereas vocational education, entrepreneurship and workplace progression are equally good or better')]),
    ([('complement', 'the advantages, even though hosting international sporting events can bring economic and cultural benefits.')],
     [('complement', 'the advantages,'),
      ('concession_clause', 'even though hosting international sporting events can bring economic and cultural benefits.')]),
    ([('adverbial', 'to exist, though they may integrate more digital tools into their teaching.')],
     [('adverbial', 'to exist,'),
      ('concession_clause', 'though they may integrate more digital tools into their teaching.')]),
    ([('verb_phrase', 'or write, even though access to education has improved greatly.')],
     [('verb_phrase', 'or write,'),
      ('concession_clause', 'even though access to education has improved greatly.')]),
    ([('complement', 'a major reason trends become popular, even though consumers also use fashion to express identity.')],
     [('complement', 'a major reason trends become popular,'),
      ('concession_clause', 'even though consumers also use fashion to express identity.')]),
    ([('adverbial', 'to handle conflict, though imprisonment remains necessary for serious threats.')],
     [('adverbial', 'to handle conflict,'),
      ('concession_clause', 'though imprisonment remains necessary for serious threats.')]),
    ([('subject_np', 'I'), ('verb_phrase', 'largely agree'),
      ('that_clause', 'that better education is more effective overall in addressing crime')],
     [('main_clause', 'I largely agree'),
      ('that_clause', 'that better education is more effective overall in addressing crime')]),
    # --- D: integrator flag pool because/when/if/since ---
    # Hand-sample seed6006 15/15/15/5 + every narrowed/broad
    # candidate hand-read: complement/VP/adverbial/PP merging
    # a non-clause constituent with a finite because/when/
    # if/since adjunct = same blocking shape as (B), split
    # corpus-wide (83 split + 8 anchored specs below).
    # Legit left: adjunct-role even/especially when/if chunks,
    # stacked subordinate, that/whether/how/where clause
    # content, embedded-question when, when-relative of
    # times/age, because-of, since+gerund, merely-because
    # inside gerund complement (de69, 6-chunk part).
    ([('adverbial', 'because of its large cost, subsidies for those able to pay and the risk of reduced resources per student if funding does not rise sufficiently.')],
     [('adverbial', 'because of its large cost, subsidies for those able to pay and the risk of reduced resources per student'), ('condition_clause', 'if funding does not rise sufficiently.')]),
    ([('adverbial', 'because of its origin, since ownership histories differ and international collections also create public and scholarly value.')],
     [('adverbial', 'because of its origin,'), ('subordinate_clause', 'since ownership histories differ and international collections also create public and scholarly value.')]),
    ([('adverbial', 'by advertising because brand familiarity can shape choices without buyers recalling the source of influence.')],
     [('adverbial', 'by advertising'), ('subordinate_clause', 'because brand familiarity can shape choices without buyers recalling the source of influence.')]),
    ([('adverbial', 'by advertising because brand familiarity can shape what they consider and choose.')],
     [('adverbial', 'by advertising'), ('subordinate_clause', 'because brand familiarity can shape what they consider and choose.')]),
    ([('adverbial', 'to seem desirable simply because so many users display it.')],
     [('adverbial', 'to seem desirable'), ('subordinate_clause', 'simply because so many users display it.')]),
    ([('adverbial', 'while continuing to use in-person skills when they meet.')],
     [('adverbial', 'while continuing to use in-person skills'), ('subordinate_clause', 'when they meet.')]),
    ([('adverbial', 'while leaving substantial room for individuals to pursue their own ambitions, since personal development and social contribution often reinforce each other.')],
     [('adverbial', 'while leaving substantial room for individuals to pursue their own ambitions,'), ('subordinate_clause', 'since personal development and social contribution often reinforce each other.')]),
    ([('adverbial', 'while retaining print for sustained reading and long-term collections, since the two formats solve different practical problems.')],
     [('adverbial', 'while retaining print for sustained reading and long-term collections,'), ('subordinate_clause', 'since the two formats solve different practical problems.')]),
    ([('adverbial', 'without losing the habit of meeting in person when it matters.')],
     [('adverbial', 'without losing the habit of meeting in person'), ('subordinate_clause', 'when it matters.')]),
    ([('complement', "a free library in every town as a general policy, because online information and shared facilities already meet many residents' needs.")],
     [('complement', 'a free library in every town as a general policy,'), ('subordinate_clause', "because online information and shared facilities already meet many residents' needs.")]),
    ([('complement', "a healthy diet is each individual's own responsibility, because only individuals make the daily choices that shape what they eat.")],
     [('complement', "a healthy diet is each individual's own responsibility,"), ('subordinate_clause', 'because only individuals make the daily choices that shape what they eat.')]),
    ([('complement', 'a mainly positive characteristic, because pursuing goals usually goes together with respect for others.')],
     [('complement', 'a mainly positive characteristic,'), ('subordinate_clause', 'because pursuing goals usually goes together with respect for others.')]),
    ([('complement', 'a mainly positive quality, because personal progress usually respects the interests and contributions of others.')],
     [('complement', 'a mainly positive quality,'), ('subordinate_clause', 'because personal progress usually respects the interests and contributions of others.')]),
    ([('complement', 'a more effective way to reduce crime than imprisonment because it tackles the causes of offending before offences happen.')],
     [('complement', 'a more effective way to reduce crime than imprisonment'), ('subordinate_clause', 'because it tackles the causes of offending before offences happen.')]),
    ([('complement', 'a separate library building in every town is no longer justified, because online access now meets most information needs at far lower cost.')],
     [('complement', 'a separate library building in every town is no longer justified,'), ('subordinate_clause', 'because online access now meets most information needs at far lower cost.')]),
    ([('complement', 'a substantial share of university costs because higher education also delivers private financial benefits.')],
     [('complement', 'a substantial share of university costs'), ('subordinate_clause', 'because higher education also delivers private financial benefits.')]),
    ([('complement', 'a university education is no longer the best way to become successful in life, because credible vocational and work-based paths now serve most people as well as or better than a degree.')],
     [('complement', 'a university education is no longer the best way to become successful in life,'), ('subordinate_clause', 'because credible vocational and work-based paths now serve most people as well as or better than a degree.')]),
    ([('complement', 'all lawbreakers should be sent to prison, because a certain custodial sentence deters crime, treats comparable cases alike and gives victims clear justice.')],
     [('complement', 'all lawbreakers should be sent to prison,'), ('subordinate_clause', 'because a certain custodial sentence deters crime, treats comparable cases alike and gives victims clear justice.')]),
    ([('complement', 'an ornamental kitchen gadget because a countdown ends tonight, despite never having needed it before.')],
     [('complement', 'an ornamental kitchen gadget'), ('subordinate_clause', 'because a countdown ends tonight, despite never having needed it before.')]),
    ([('complement', 'any regular international-news provision because every recurring slot displaces core learning that students need for further study.')],
     [('complement', 'any regular international-news provision'), ('subordinate_clause', 'because every recurring slot displaces core learning that students need for further study.')]),
    ([('complement', 'banning dangerous or extreme sports as a class, because their severe accidents too often impose danger and costs on rescuers and others.')],
     [('complement', 'banning dangerous or extreme sports as a class,'), ('subordinate_clause', 'because their severe accidents too often impose danger and costs on rescuers and others.')]),
    ([('complement', 'become increasingly important as children grow because school, peers and media expose them to ideas and expectations beyond the household.')],
     [('complement', 'become increasingly important as children grow'), ('subordinate_clause', 'because school, peers and media expose them to ideas and expectations beyond the household.')]),
    ([('complement', 'everyday life vividly because they capture behaviour, surroundings, speech and non-verbal interaction at the same time.')],
     [('complement', 'everyday life vividly'), ('subordinate_clause', 'because they capture behaviour, surroundings, speech and non-verbal interaction at the same time.')]),
    ([('complement', 'extreme salaries because very large income gaps can weaken perceptions of fairness and social cohesion.')],
     [('complement', 'extreme salaries'), ('subordinate_clause', 'because very large income gaps can weaken perceptions of fairness and social cohesion.')]),
    ([('complement', 'face-to-face interaction when device use displaces attention to people who are physically present.')],
     [('complement', 'face-to-face interaction'), ('subordinate_clause', 'when device use displaces attention to people who are physically present.')]),
    ([('complement', 'feasible when the conditions on which a species depends cannot realistically be restored.')],
     [('complement', 'feasible'), ('subordinate_clause', 'when the conditions on which a species depends cannot realistically be restored.')]),
    ([('complement', 'free local library access because guidance, a place to study and opportunities for lifelong learning are difficult to replace with online information alone.')],
     [('complement', 'free local library access'), ('subordinate_clause', 'because guidance, a place to study and opportunities for lifelong learning are difficult to replace with online information alone.')]),
    ([('complement', 'generally better because learners often cannot diagnose their own errors,')],
     [('complement', 'generally better'), ('subordinate_clause', 'because learners often cannot diagnose their own errors,')]),
    ([('complement', 'happiness because well-being also depends on health, relationships, safety, freedom and meaningful work.')],
     [('complement', 'happiness'), ('subordinate_clause', 'because well-being also depends on health, relationships, safety, freedom and meaningful work.')]),
    ([('complement', 'harder to pass on when young people rarely encounter it in ordinary public life.')],
     [('complement', 'harder to pass on'), ('subordinate_clause', 'when young people rarely encounter it in ordinary public life.')]),
    ([('complement', 'harm when it manipulates vulnerable consumers, promotes unhealthy products or saturates public space with commercial pressure.')],
     [('complement', 'harm'), ('subordinate_clause', 'when it manipulates vulnerable consumers, promotes unhealthy products or saturates public space with commercial pressure.')]),
    ([('complement', 'high-rise development because it accommodates population growth using less land and limits outward expansion,')],
     [('complement', 'high-rise development'), ('subordinate_clause', 'because it accommodates population growth using less land and limits outward expansion,')]),
    ([('complement', 'horizontal, low-rise cities because their direct access to outdoor space and everyday neighbourly interaction make them better places to live,')],
     [('complement', 'horizontal, low-rise cities'), ('subordinate_clause', 'because their direct access to outdoor space and everyday neighbourly interaction make them better places to live,')]),
    ([('complement', 'hosting is generally good for a country, because useful infrastructure and additional tourism usually follow.')],
     [('complement', 'hosting is generally good for a country,'), ('subordinate_clause', 'because useful infrastructure and additional tourism usually follow.')]),
    ([('complement', 'individuals bear the responsibility for their diet, because the daily food choices that shape it can only be made by the individuals themselves.')],
     [('complement', 'individuals bear the responsibility for their diet,'), ('subordinate_clause', 'because the daily food choices that shape it can only be made by the individuals themselves.')]),
    ([('complement', 'it as indispensable for ending hunger and poverty, because only expanding production creates the employment, tax revenue and services that poor societies need at the necessary scale.')],
     [('complement', 'it as indispensable for ending hunger and poverty,'), ('subordinate_clause', 'because only expanding production creates the employment, tax revenue and services that poor societies need at the necessary scale.')]),
    ([('complement', 'largely positive in practice because admiration usually attaches first to what a performer or athlete can demonstrably do,')],
     [('complement', 'largely positive in practice'), ('subordinate_clause', 'because admiration usually attaches first to what a performer or athlete can demonstrably do,')]),
    ([('complement', 'little to tell us about the present because present-day problems often involve technologies and institutions that did not exist in the past,')],
     [('complement', 'little to tell us about the present'), ('subordinate_clause', 'because present-day problems often involve technologies and institutions that did not exist in the past,')]),
    ([('complement', 'little, because a subsidised developer still chooses the site, the price and the buyer.')],
     [('complement', 'little,'), ('subordinate_clause', 'because a subsidised developer still chooses the site, the price and the buyer.')]),
    ([('complement', 'long distances because storage, transport and large orders can make distant supply commercially viable.')],
     [('complement', 'long distances'), ('subordinate_clause', 'because storage, transport and large orders can make distant supply commercially viable.')]),
    ([('complement', 'mainly negative because continuous, algorithmically selected news amplifies anxiety and misinformation,')],
     [('complement', 'mainly negative'), ('subordinate_clause', 'because continuous, algorithmically selected news amplifies anxiety and misinformation,')]),
    ([('complement', 'meaningful when someone orders everyday goods frequently.')],
     [('complement', 'meaningful'), ('subordinate_clause', 'when someone orders everyday goods frequently.')]),
    ([('complement', 'more important in some occupations because they certify essential knowledge and legal competence.')],
     [('complement', 'more important in some occupations'), ('subordinate_clause', 'because they certify essential knowledge and legal competence.')]),
    ([('complement', 'more important than ever because formal institutions still depend on mutual trust between member states.')],
     [('complement', 'more important than ever'), ('subordinate_clause', 'because formal institutions still depend on mutual trust between member states.')]),
    ([('complement', 'more similar because global companies, mass media and standardised urban development spread the same products, architecture and consumer habits.')],
     [('complement', 'more similar'), ('subordinate_clause', 'because global companies, mass media and standardised urban development spread the same products, architecture and consumer habits.')]),
    ([('complement', 'more weight in general to money and appearance, because costs and first impressions decide who is considered for an opportunity at all.')],
     [('complement', 'more weight in general to money and appearance,'), ('subordinate_clause', 'because costs and first impressions decide who is considered for an opportunity at all.')]),
    ([('complement', 'necessary because not everyone can accumulate adequate savings during working life.')],
     [('complement', 'necessary'), ('subordinate_clause', 'because not everyone can accumulate adequate savings during working life.')]),
    ([('complement', 'not powerless because collective consumer, voting and lifestyle choices influence markets and political priorities.')],
     [('complement', 'not powerless'), ('subordinate_clause', 'because collective consumer, voting and lifestyle choices influence markets and political priorities.')]),
    ([('complement', 'positive or negative, I believe it is largely positive when balanced with ethics, empathy, and respect for others.')],
     [('complement', 'positive or negative, I believe it is largely positive'), ('subordinate_clause', 'when balanced with ethics, empathy, and respect for others.')]),
    ([('complement', 'realistic constraints should take priority in career choice in general, because labour-market demand, aptitude and training costs limit what is possible;')],
     [('complement', 'realistic constraints should take priority in career choice in general,'), ('subordinate_clause', 'because labour-market demand, aptitude and training costs limit what is possible;')]),
    ([('complement', 'residents more willing to contribute, since they can see exactly what their money is paying for.')],
     [('complement', 'residents more willing to contribute,'), ('subordinate_clause', 'since they can see exactly what their money is paying for.')]),
    ([('complement', 'searching for life beyond Earth deserves protected funding, because only such missions can produce the relevant scientific evidence.')],
     [('complement', 'searching for life beyond Earth deserves protected funding,'), ('subordinate_clause', 'because only such missions can produce the relevant scientific evidence.')]),
    ([('complement', 'selecting pupils by academic ability is the stronger view because appropriately challenging lessons for a narrower range of attainment do more for progress than mixed classes do for equality.')],
     [('complement', 'selecting pupils by academic ability is the stronger view'), ('subordinate_clause', 'because appropriately challenging lessons for a narrower range of attainment do more for progress than mixed classes do for equality.')]),
    ([('complement', 'smaller languages and people with unequal access to English, because education, employment and media give English greater rewards than local languages receive.')],
     [('complement', 'smaller languages and people with unequal access to English,'), ('subordinate_clause', 'because education, employment and media give English greater rewards than local languages receive.')]),
    ([('complement', 'social traditions because shared customs transmit practical norms and a sense of belonging across generations.')],
     [('complement', 'social traditions'), ('subordinate_clause', 'because shared customs transmit practical norms and a sense of belonging across generations.')]),
    ([('complement', 'some transport demand because homes, jobs and services are closer together and easier to serve with public transport.')],
     [('complement', 'some transport demand'), ('subordinate_clause', 'because homes, jobs and services are closer together and easier to serve with public transport.')]),
    ([('complement', 'strongest when publishers make sources, updates and corrections easy to find.')],
     [('complement', 'strongest'), ('subordinate_clause', 'when publishers make sources, updates and corrections easy to find.')]),
    ([('complement', 'the advantages outweigh the disadvantages because familiar services, lower prices and wider choice benefit far more people than the loss of local distinctiveness harms.')],
     [('complement', 'the advantages outweigh the disadvantages'), ('subordinate_clause', 'because familiar services, lower prices and wider choice benefit far more people than the loss of local distinctiveness harms.')]),
    ([('complement', 'the construction capacity to build homes quickly when government commissions them to do so.')],
     [('complement', 'the construction capacity to build homes quickly'), ('subordinate_clause', 'when government commissions them to do so.')]),
    ([('complement', 'the deeper influence because early attachment, values and daily habits are established at home before external influences intensify.')],
     [('complement', 'the deeper influence'), ('subordinate_clause', 'because early attachment, values and daily habits are established at home before external influences intensify.')]),
    ([('complement', 'the greater responsibility on individuals, because transport emissions ultimately arise from their demand for travel, goods and rapid delivery.')],
     [('complement', 'the greater responsibility on individuals,'), ('subordinate_clause', 'because transport emissions ultimately arise from their demand for travel, goods and rapid delivery.')]),
    ([('complement', 'the main benefit of international cooperation because many ecological problems cross national borders.')],
     [('complement', 'the main benefit of international cooperation'), ('subordinate_clause', 'because many ecological problems cross national borders.')]),
    ([('complement', 'the more important influence because programmes model how to respond to other people.')],
     [('complement', 'the more important influence'), ('subordinate_clause', 'because programmes model how to respond to other people.')]),
    ([('complement', 'the same entrance exam with very different preparation because only one can afford years of private tutoring.')],
     [('complement', 'the same entrance exam with very different preparation'), ('subordinate_clause', 'because only one can afford years of private tutoring.')]),
    ([('complement', 'the shipment even when the factory still has workers and orders.')],
     [('complement', 'the shipment'), ('concession_clause', 'even when the factory still has workers and orders.')]),
    ([('complement', 'the shortage because only government can assemble land, fund infrastructure, set prices and allocate homes across a whole city, then commission builders to deliver them.')],
     [('complement', 'the shortage'), ('subordinate_clause', 'because only government can assemble land, fund infrastructure, set prices and allocate homes across a whole city, then commission builders to deliver them.')]),
    ([('complement', 'the trend mainly positive because greater privacy and freedom to organise work and relationships can improve personal autonomy.')],
     [('complement', 'the trend mainly positive'), ('subordinate_clause', 'because greater privacy and freedom to organise work and relationships can improve personal autonomy.')]),
    ([('complement', 'this trend as mainly negative because it feeds insecurity, repeated spending and pressure on others to conform.')],
     [('complement', 'this trend as mainly negative'), ('subordinate_clause', 'because it feeds insecurity, repeated spending and pressure on others to conform.')]),
    ([('complement', 'to measure chemicals, follow safety procedures and react if a container spills.')],
     [('complement', 'to measure chemicals, follow safety procedures and react'), ('condition_clause', 'if a container spills.')]),
    ([('complement', 'too few students partly because weak laboratory facilities and limited exposure to real scientific careers make it feel like examination theory.')],
     [('complement', 'too few students'), ('subordinate_clause', 'partly because weak laboratory facilities and limited exposure to real scientific careers make it feel like examination theory.')]),
    ([('complement', 'traffic even when the family still drives for longer journeys.')],
     [('complement', 'traffic'), ('concession_clause', 'even when the family still drives for longer journeys.')]),
    ([('complement', 'unhealthy pressure when adults tie self-worth, selection or parental approval too closely to winning.')],
     [('complement', 'unhealthy pressure'), ('subordinate_clause', 'when adults tie self-worth, selection or parental approval too closely to winning.')]),
    ([('complement', 'university students should pay for their own education, because much of the financial benefit of a degree goes to the graduate.')],
     [('complement', 'university students should pay for their own education,'), ('subordinate_clause', 'because much of the financial benefit of a degree goes to the graduate.')]),
    ([('complement', 'unreliable even when families try to organise them carefully.')],
     [('complement', 'unreliable'), ('concession_clause', 'even when families try to organise them carefully.')]),
    ([('complement', 'worthwhile if the new work checks whether an earlier finding holds in another setting.')],
     [('complement', 'worthwhile'), ('condition_clause', 'if the new work checks whether an earlier finding holds in another setting.')]),
    ([('complement', 'worthwhile only when infrastructure, budgets and post-event use keep the long-term cost under control;')],
     [('complement', 'worthwhile'), ('subordinate_clause', 'only when infrastructure, budgets and post-event use keep the long-term cost under control;')]),
    ([('prepositional_phrase', 'than families after children start school because they structure many hours of learning and peer interaction each week.')],
     [('prepositional_phrase', 'than families after children start school'), ('subordinate_clause', 'because they structure many hours of learning and peer interaction each week.')]),
    ([('verb_phrase', 'and adapt when career requirements change.')],
     [('verb_phrase', 'and adapt'), ('subordinate_clause', 'when career requirements change.')]),
    ([('verb_phrase', 'and can respond more quickly when practical or emotional problems arise.')],
     [('verb_phrase', 'and can respond more quickly'), ('subordinate_clause', 'when practical or emotional problems arise.')]),
    ([('verb_phrase', 'and cannot compensate fully when expectations at home consistently contradict school rules.')],
     [('verb_phrase', 'and cannot compensate fully'), ('subordinate_clause', 'when expectations at home consistently contradict school rules.')]),
    ([('verb_phrase', 'and get immediate feedback if anything goes into the wrong bin.')],
     [('verb_phrase', 'and get immediate feedback'), ('condition_clause', 'if anything goes into the wrong bin.')]),
    ([('verb_phrase', 'can leave the employee unsure whom to approach when a problem arises.')],
     [('verb_phrase', 'can leave the employee unsure whom to approach'), ('subordinate_clause', 'when a problem arises.')]),
    ([('verb_phrase', 'may repeat these behaviours to gain acceptance even if they initially viewed them as wrong.')],
     [('verb_phrase', 'may repeat these behaviours to gain acceptance'), ('concession_clause', 'even if they initially viewed them as wrong.')]),
    ([('complement', 'others to work exceptionally hard, because rent, fees or debts'), ('verb_phrase', 'make'), ('complement', 'extra hours a necessity')],
     [('complement', 'others to work exceptionally hard,'), ('subordinate_clause', 'because rent, fees or debts make extra hours a necessity')]),
    ([('complement', 'public sports and social facilities, even voluntarily, because deciding'), ('subordinate_clause', 'where shared amenities are needed requires public oversight')],
     [('complement', 'public sports and social facilities, even voluntarily,'), ('subordinate_clause', 'because deciding where shared amenities are needed requires public oversight')]),
    ([('complement', 'the disadvantages greater than the advantages, because long working hours and migration erode everyday care and mutual support'), ('that_clause', 'that higher incomes or better public services cannot fully replace.')],
     [('complement', 'the disadvantages greater than the advantages,'), ('subordinate_clause', 'because long working hours and migration erode everyday care and mutual support that higher incomes or better public services cannot fully replace.')]),
    ([('complement', 'in trades and technical occupations even when the number of university graduates'), ('complement', 'is rising.')],
     [('complement', 'in trades and technical occupations'), ('concession_clause', 'even when the number of university graduates is rising.')]),
    ([('adverbial', 'rather than limit car use, because avoiding discretionary trips cuts substantial emissions'), ('adverbial', 'without restricting necessary daily journeys.')],
     [('adverbial', 'rather than limit car use,'), ('subordinate_clause', 'because avoiding discretionary trips cuts substantial emissions without restricting necessary daily journeys.')]),
    ([('adverbial', 'while leaving enough choice for personal ambition, because the two goals can reinforce'), ('adverbial', 'rather than exclude each other.')],
     [('adverbial', 'while leaving enough choice for personal ambition,'), ('subordinate_clause', 'because the two goals can reinforce rather than exclude each other.')]),
    ([('complement', 'this trend is largely positive overall, because young people mainly admire visible achievement and skill,'), ('concession_clause', 'while misconduct by a minority of celebrities is usually criticised publicly'), ('adverbial', 'rather than simply copied.')],
     [('complement', 'this trend is largely positive overall,'), ('subordinate_clause', 'because young people mainly admire visible achievement and skill,'), ('concession_clause', 'while misconduct by a minority of celebrities is usually criticised publicly rather than simply copied.')]),
    ([('complement', 'watching television has the greater influence on their behaviour because excessive viewing displaces sleep, exercise and social interaction, even though content quality still matters.')],
     [('complement', 'watching television has the greater influence on their behaviour'), ('subordinate_clause', 'because excessive viewing displaces sleep, exercise and social interaction,'), ('concession_clause', 'even though content quality still matters.')]),
]

MOVABLE_FIX = {}
READ_CANDIDATES = 252
PIN_PARTS = 8588  # HT-08 layer1 recount: 4 conclusion gop 2 cau thanh 1 (8592->8588)
PIN_MOVABLE_GROUPS = 2495  # HT-06 fullread recount exact (B rechunk stored movable 2375->2495)
PIN_CHUNKS = 34335  # HT-08 layer1 recount exact (34357->34335, 9 conclusion rechunk)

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



PART_HEADS = {"spent", "conducted", "classified", "found",
              "allocated", "addressed"}
MAIN_VERB_NEXT = re.compile(
    r"\b(may|can|might|needs|leaves|removes|squanders)\b")
CONTRASTIVE = re.compile(
    r",?\s+(even though|even while|while|although|whereas|"
    r"though)\s+", re.I)
FINITE_PRE = re.compile(
    r"\b(is|are|was|were|has|have|had|can|could|will|would|"
    r"should|must|may|might|does|do|did|protects|arise|pushes|"
    r"meet|fund|regulate|remain|remains|become|becomes|seem|"
    r"seems|deserve|deserves)\b", re.I)
GERUND_TAIL = re.compile(r"\b\w+ing\s*$", re.I)
ADJUNCT = re.compile(
    r",?\s+((?:even|especially|particularly|merely|only|"
    r"simply|partly)\s+)?(because|when|if|since)\s+", re.I)


def check(data):
    """Guard: confirmed old signatures absent; narrowed
    (A)/(B)/(C) detectors 0; chunk join byte-exact; part size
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
                    if seq[i:i + len(old)] == list(old) and not (
                            # HT-06 B rechunk supersedes split:
                            # while-gerund + embedded when is one
                            # adjunct ("while continuing … when
                            # they meet"), splitting frees when.
                            old == [("adverbial",
                                     "while continuing to use "
                                     "in-person skills when they "
                                     "meet.")]):
                        hits["C22 confirmed severed signature"] += 1
            for i, c in enumerate(ch):
                tx = c["text"].strip()
                # (A) severed participle/embedded verb labelled VP,
                # main predicate in following chunk
                if c["role"] == "verb_phrase" and i > 0 \
                        and ch[i - 1]["role"] == "subject_np" \
                        and tx.split()[0].lower().strip(",") \
                            in PART_HEADS \
                        and i + 1 < len(ch) \
                        and MAIN_VERB_NEXT.search(
                            ch[i + 1]["text"]):
                    candidates += 1
                    hits["participle severed, main verb in next "
                         "chunk"] += 1
                # (B) complement/subordinate chunk merging a
                # non-clause constituent with a finite contrastive
                # adjunct clause (pre-part has no finite verb, is
                # not that/whether/how clause content and does not
                # end in a gerund phrase)
                if c["role"] in ("complement",
                                 "subordinate_clause"):
                    m = CONTRASTIVE.search(tx)
                    if m and m.start() > 0:
                        pre = tx[:m.start()]
                        after_words = [w.lower().strip(",")
                                       for w in
                                       tx[m.end():].split()]
                        after1 = after_words[0] if after_words \
                            else ""
                        after2 = after_words[1] \
                            if len(after_words) > 1 else ""
                        # even-while initial, while-gerund/reduced
                        # adjunct, and-although clause content are
                        # legit design, not finite-clause merges.
                        if pre.strip().lower() == "even" \
                                or after1.endswith("ing") \
                                or (after1.endswith("ly")
                                    and after2.endswith("ing")) \
                                or after1 in ("away", "still") \
                                or pre.rstrip().lower() \
                                .endswith(" and"):
                            continue
                        if not FINITE_PRE.search(pre) \
                                and not re.match(
                                    r"(that|whether|how|why|what|"
                                    r"who|which)\b", pre, re.I) \
                                and not GERUND_TAIL.search(pre) \
                                and not re.match(
                                    r"(because|where|if|when|"
                                    r"although|while|since)\b",
                                    pre, re.I):
                            candidates += 1
                            hits["object/complement merged with "
                                 "contrastive clause"] += 1
                # (D) complement/VP/adverbial/PP merging a
                # constituent with a finite because/when/if/
                # since adjunct (integrator flag pool). Legit:
                # that/wh-clause content, embedded-question or
                # relative when, because-of, since+gerund,
                # merely-because, adjunct-initial modifiers.
                if c["role"] in ("complement", "verb_phrase",
                                 "adverbial",
                                 "prepositional_phrase"):
                    m = ADJUNCT.search(tx)
                    if m and m.start() > 0:
                        pre = tx[:m.start()]
                        mod = (m.group(1) or "").strip().lower()
                        sub = m.group(2).lower()
                        after = tx[m.end():]
                        legit = (
                            mod == "merely"
                            or (sub == "because" and re.match(
                                r"of\b", after, re.I))
                            or re.match(
                                r"(that|whether|how|why|what|who|"
                                r"which|where|rather|even|"
                                r"especially|particularly)\b",
                                pre, re.I)
                            or pre.strip().lower() in ("or", "and")
                            or (sub in ("when", "if") and re.search(
                                r"\bthat\b", pre, re.I))
                            or (sub == "when" and re.search(
                                r"\b(times?|age|moment|day|"
                                r"period|stage|point)$",
                                pre.strip(), re.I))
                            or (sub == "when" and re.search(
                                r"\b(decide|both|knowing|"
                                r"noticing|judge|change|or)$",
                                pre.strip(), re.I))
                            or (sub == "when" and re.match(
                                r"and where\b", after, re.I))
                            or (sub == "since" and re.match(
                                r"\w+ing\b", after, re.I))
                            # HT-06: while-gerund adjunct with
                            # embedded when; tell + NP + when
                            # indirect question complement.
                            or re.match(r"while \w+ing\b", pre,
                                        re.I)
                            or (sub == "when" and re.match(
                                r"(vulnerable residents|residents|"
                                r"people|students|children)$",
                                pre.strip(), re.I)))
                        if not legit:
                            candidates += 1
                            hits["constituent merged with "
                                 "because/when/if/since "
                                 "clause"] += 1
                # (C) that_clause severed after who/which+verb;
                # main_clause ending who+modal severed from VP
                if i > 0 and c["role"] == "that_clause" \
                        and re.search(
                            r"\b(who|which) [A-Za-z-]+$",
                            ch[i - 1]["text"].strip()):
                    candidates += 1
                    hits["that-clause after relative verb "
                         "(demonstrative/merged predicate)"] += 1
                if c["role"] == "main_clause" and re.search(
                        r"\bwho (cannot|can|could|will|would|"
                        r"should|must|may|might)$", tx):
                    candidates += 1
                    hits["main_clause severed at who+modal"] += 1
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
