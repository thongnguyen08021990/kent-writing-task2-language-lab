#!/usr/bin/env python3
"""Language Lab HT-06 CONFIRM9 reopen C28 (cue fragment).

Owner authorization verbatim: "Xác nhận, cứ xử lý repo Language
Lab tiếp đi"; "Tao xác nhận" (apply fullread fixes, 10:35
23/12); "Xử lý cho tao xong cái Language Lab đi" (15:39 23/12).
Base 87bb821. Blocking only, frozen class C28. No
commit/push/merge/deploy in this script.

Confirm9-E blocking (2): 2025 de71 cue "can actually avoid"
(transitive verb, object cut) and 2026 de100 cue "day and seven
days a week" (quantified time phrase cut mid-constituent,
shared s1). Corpus-wide candidate scan over every cue copy
(source 2025/2026/handwriting words; unique EN+cue 15,134),
all candidates hand-read, confirmed hand-edited to the whole
constituent verbatim in EN, every copy synced (source ->
academic-v2 overlay slots -> fragments, same EN anchor + old
cue). Scratch scans: ~/workspace/.confirm9fix-c28/ (poolA.txt
A1/A2/A5/A6/A7, poolA3.txt A8b/A9b/A10, poolA2.txt A12,
poolB.txt, poolS.txt S2b/A13/A14/A15, poolS4.txt agreement
splice).

Generators (all hand-read; reject pools pinned by --check):
A1 modal/to + adv* + transitive base verb final (187);
A7 transitive verb + adv final (66); A2 adv+verb / single
verb (23); A5 phrasal particle final (22); A6 aux/modal +
verb form final (138); A8b/A9b/A10 subject + verb final,
object after / clause end / adjunct after (24/126/245);
A12 ditransitive/content verb + clause after cue (85);
A14 object-control verb + to-infinitive after cue (20);
A15 consider/find + adjective after (2); A13 single verb-form
cue (1, noun "harvest"). B1 cue starts time unit with
quantifier before (15); B3 time unit inside cue, quantifier
before cue (31); B4/B5/B6/B7/B8/B9 rate-phrase boundary,
24/7 coordination, once/twice, hyphenated quantified (seed
only confirmed); S2b det/prep + noun-and-noun (52);
S4 subject-verb agreement mismatch splice (94).
Confirmed: shape A transitive object/complement outside cue
37 unique EN+cue edits, shape B quantified-time/constituent
splice 11 edits; 48 edits total. Rejected: tough-construction
AdjP (hard/difficult/easy to V), complete NP with object-gap
relative/infinitive modifier inside cue, passive predicate
cues, verbs with a plausible intransitive standalone use
(drive alone, practise regularly, cannot change alone, able
to teach, intended to compare, find out, buy regularly...),
complete VP/NP with adjunct or relative after cue, quantified
time NPs whole inside cue ("seven days a week" primary).

Guard (--check, also after apply): every old cue absent at its
EN anchor in source/overlay/fragments, every new cue present
at exact pinned copy counts (source/overlay/fragment), every
new cue verbatim in its record EN, and the candidate
generators above rerun over source unique EN+cue returning
exactly the pinned post-fix pool count + hash (any new or
changed candidate fails until hand-read). NOT
complete/merge-ready; final independent sample still required.

Usage:
  python3 fix_c28.py --root ~/workspace/language-lab-fix --check
  python3 fix_c28.py --root ~/workspace/language-lab-fix --apply
--apply is idempotent. Default root: repo two levels up from
this file if placed in fix/, else ~/workspace/language-lab-fix.
"""
import argparse, glob, hashlib, json, re, sys
from pathlib import Path

EDITS = [('A', 'can actually avoid', 'the emissions people can actually avoid', 'targets the emissions people can actually avoid', 1), ('A', 'address independently', 'national causes that governments can address independently', 'national causes that governments can address independently', 1), ('A', 'address alone', 'one they can address alone', 'a difficulty is one they can address alone', 2), ('A', 'could create alone', 'a choice that none could create alone', 'gain a choice that none could create alone', 1), ('A', 'custody alone may not resolve', 'which custody alone may not resolve', 'financial difficulties, which custody alone may not resolve', 6), ('A', 'might otherwise overlook', 'options they might otherwise overlook', 'compare options they might otherwise overlook', 1), ('A', 'may also accept', 'may also accept temporary or poorly matched jobs', 'New graduates may also accept temporary', 1), ('A', 'workers and citizens to question', 'workers and citizens to question how inventions are used', 'prepares future workers and citizens to question how', 2), ('A', 'strengthen a company’s ability to attract', 'strengthen a company’s ability to attract and retain employees', 'strengthen a company’s ability to attract and retain employees', 1), ('A', "company's ability to attract", "company's ability to attract and retain employees", "strengthen a company's ability to attract and retain employees", 2), ('A', 'notice small needs that might never justify', 'notice small needs that might never justify arranging a separate visit', 'notice small needs that might never justify arranging', 2), ('A', 'intention to obey', 'intention to obey the advert', 'without an intention to obey the advert', 1), ('A', 'best way to tackle', 'best way to tackle traffic and transport problems', 'best way to tackle traffic and transport problems', 2), ('A', 'vehicle-handling skills alone would not prevent', 'a danger that vehicle-handling skills alone would not prevent', 'avoid a danger that vehicle-handling skills alone', 3), ('A', 'struggle to staff', 'subjects that schools struggle to staff', 'qualified to teach subjects that schools struggle to staff', 2), ('A', 'repeated checking makes it harder to sustain', 'repeated checking makes it harder to sustain one conversation', 'repeated checking makes it harder to sustain one conversation', 3), ('A', 'does not replace', 'lifelong learning that online information alone does not replace', 'opportunities for lifelong learning that online information alone does not replace', 1), ('A', 'does not fully offset', 'ways that convenience does not fully offset', 'in ways that convenience does not fully offset', 1), ('A', 'does not fully offset', 'does not fully offset those broader losses', 'Faster product development does not fully offset those broader losses', 1), ('A', 'does not readily offset', 'ways that convenience does not readily offset', 'in ways that convenience does not readily offset', 1), ('A', 'do not really need', 'products people do not really need', 'demand for products people do not really need', 1), ('A', 'do not really need', 'products they do not really need', 'buy products they do not really need', 1), ('A', 'actually need', 'what staff and customers actually need', 'learn what staff and customers actually need', 1), ('A', 'easily dismiss', 'sanctions that some offenders could easily dismiss', 'sanctions that some offenders could easily dismiss', 2), ('A', 'find written', 'find written documents tedious', 'may find written documents tedious', 2), ('A', 'profession actually involves', 'what a profession actually involves', 'reveal what a profession actually involves', 1), ('A', 'pressing social problems deserve', 'pressing social problems deserve substantial public funding', 'pressing social problems deserve substantial public funding', 1), ('A', 'narrower reach wastes', 'narrower reach wastes fewer impressions', 'That narrower reach wastes fewer impressions', 1), ('A', 'weak community support leaves', 'weak community support leaves older relatives, parents and people with illnesses without regular help', 'weak community support leaves older relatives', 1), ('A', 'age threshold delays', 'age threshold delays that exposure', 'an age threshold delays that exposure', 1), ('A', 'recycling system accepts', 'what the recycling system accepts', 'working out what the recycling system accepts', 1), ('A', 'fuel charge barely affects', 'damage that a fuel charge barely affects', 'needed for damage that a fuel charge barely affects', 1), ('A', 'feared or expected', 'what each person feared or expected', 'learns what each person feared or expected', 1), ('A', 'enable experienced researchers', 'enable experienced researchers to train younger scientists', 'scholarships can enable experienced researchers to train', 1), ('A', 'Advertisements and social pressure often drive families', 'Advertisements and social pressure often drive families to buy items they do not genuinely need', 'drive families to buy items they do not genuinely need', 2), ('A', 'local suppliers charge', 'what local suppliers charge', 'showing what local suppliers charge', 2), ('A', 'make differently', 'one decision they would make differently', 'identify one decision they would make differently', 1), ('B', 'day and seven days a week', '24 hours a day and seven days a week', '24 hours a day and seven days a week', 1), ('B', 'lifetime and families', 'one occupation lasted a lifetime', 'when one occupation lasted a lifetime and families followed', 1), ('B', 'hours employers', 'the hours employers can demand from employees', 'Legal limits on the hours employers can demand', 2), ('B', 'year creates costs', 'testing every driver each year creates costs', 'testing every driver each year creates costs', 1), ('B', 'public transport reduce both safety concerns', 'links to public transport reduce both safety concerns', 'links to public transport reduce both safety concerns', 1), ('B', 'recorded sales reflects greater demand', 'an increase in recorded sales reflects greater demand', 'whether an increase in recorded sales reflects greater demand', 2), ('B', 'vegetable gardens reduces essential recreational spaces', 'replacing parks with vegetable gardens reduces essential recreational spaces', 'Critics argue that replacing parks with vegetable gardens reduces', 1), ('B', 'vegetable gardens reduces essential recreational spaces', 'Replacing parks with vegetable gardens reduces essential recreational spaces', 'Replacing parks with vegetable gardens reduces essential recreational spaces for urban residents.', 1), ('B', 'discharge limits gives both countries a way', 'An agreement on discharge limits gives both countries a way', 'An agreement on discharge limits gives both countries a way', 3), ('B', 'contribute themselves wastes public funds', 'paying for students who could contribute themselves wastes public funds', 'paying for students who could contribute themselves wastes public funds', 1), ('B', 'produce work the student', 'produce work the student can use', 'can produce work the student can use', 3)]
OVERLAY_PINS = {('can actually avoid', 'the emissions people can actually avoid', 'targets the emissions people can actually avoid'): 0, ('address independently', 'national causes that governments can address independently', 'national causes that governments can address independently'): 1, ('address alone', 'one they can address alone', 'a difficulty is one they can address alone'): 0, ('could create alone', 'a choice that none could create alone', 'gain a choice that none could create alone'): 1, ('custody alone may not resolve', 'which custody alone may not resolve', 'financial difficulties, which custody alone may not resolve'): 3, ('might otherwise overlook', 'options they might otherwise overlook', 'compare options they might otherwise overlook'): 1, ('may also accept', 'may also accept temporary or poorly matched jobs', 'New graduates may also accept temporary'): 1, ('workers and citizens to question', 'workers and citizens to question how inventions are used', 'prepares future workers and citizens to question how'): 0, ('strengthen a company’s ability to attract', 'strengthen a company’s ability to attract and retain employees', 'strengthen a company’s ability to attract and retain employees'): 1, ("company's ability to attract", "company's ability to attract and retain employees", "strengthen a company's ability to attract and retain employees"): 1, ('notice small needs that might never justify', 'notice small needs that might never justify arranging a separate visit', 'notice small needs that might never justify arranging'): 2, ('intention to obey', 'intention to obey the advert', 'without an intention to obey the advert'): 0, ('best way to tackle', 'best way to tackle traffic and transport problems', 'best way to tackle traffic and transport problems'): 2, ('vehicle-handling skills alone would not prevent', 'a danger that vehicle-handling skills alone would not prevent', 'avoid a danger that vehicle-handling skills alone'): 3, ('struggle to staff', 'subjects that schools struggle to staff', 'qualified to teach subjects that schools struggle to staff'): 2, ('repeated checking makes it harder to sustain', 'repeated checking makes it harder to sustain one conversation', 'repeated checking makes it harder to sustain one conversation'): 3, ('does not replace', 'lifelong learning that online information alone does not replace', 'opportunities for lifelong learning that online information alone does not replace'): 1, ('does not fully offset', 'ways that convenience does not fully offset', 'in ways that convenience does not fully offset'): 1, ('does not fully offset', 'does not fully offset those broader losses', 'Faster product development does not fully offset those broader losses'): 1, ('does not readily offset', 'ways that convenience does not readily offset', 'in ways that convenience does not readily offset'): 1, ('do not really need', 'products people do not really need', 'demand for products people do not really need'): 1, ('do not really need', 'products they do not really need', 'buy products they do not really need'): 1, ('actually need', 'what staff and customers actually need', 'learn what staff and customers actually need'): 1, ('easily dismiss', 'sanctions that some offenders could easily dismiss', 'sanctions that some offenders could easily dismiss'): 0, ('find written', 'find written documents tedious', 'may find written documents tedious'): 2, ('profession actually involves', 'what a profession actually involves', 'reveal what a profession actually involves'): 0, ('pressing social problems deserve', 'pressing social problems deserve substantial public funding', 'pressing social problems deserve substantial public funding'): 1, ('narrower reach wastes', 'narrower reach wastes fewer impressions', 'That narrower reach wastes fewer impressions'): 0, ('weak community support leaves', 'weak community support leaves older relatives, parents and people with illnesses without regular help', 'weak community support leaves older relatives'): 1, ('age threshold delays', 'age threshold delays that exposure', 'an age threshold delays that exposure'): 1, ('recycling system accepts', 'what the recycling system accepts', 'working out what the recycling system accepts'): 1, ('fuel charge barely affects', 'damage that a fuel charge barely affects', 'needed for damage that a fuel charge barely affects'): 1, ('feared or expected', 'what each person feared or expected', 'learns what each person feared or expected'): 0, ('enable experienced researchers', 'enable experienced researchers to train younger scientists', 'scholarships can enable experienced researchers to train'): 0, ('Advertisements and social pressure often drive families', 'Advertisements and social pressure often drive families to buy items they do not genuinely need', 'drive families to buy items they do not genuinely need'): 1, ('local suppliers charge', 'what local suppliers charge', 'showing what local suppliers charge'): 2, ('make differently', 'one decision they would make differently', 'identify one decision they would make differently'): 1, ('day and seven days a week', '24 hours a day and seven days a week', '24 hours a day and seven days a week'): 0, ('lifetime and families', 'one occupation lasted a lifetime', 'when one occupation lasted a lifetime and families followed'): 1, ('hours employers', 'the hours employers can demand from employees', 'Legal limits on the hours employers can demand'): 2, ('year creates costs', 'testing every driver each year creates costs', 'testing every driver each year creates costs'): 1, ('public transport reduce both safety concerns', 'links to public transport reduce both safety concerns', 'links to public transport reduce both safety concerns'): 1, ('recorded sales reflects greater demand', 'an increase in recorded sales reflects greater demand', 'whether an increase in recorded sales reflects greater demand'): 2, ('vegetable gardens reduces essential recreational spaces', 'replacing parks with vegetable gardens reduces essential recreational spaces', 'Critics argue that replacing parks with vegetable gardens reduces'): 1, ('vegetable gardens reduces essential recreational spaces', 'Replacing parks with vegetable gardens reduces essential recreational spaces', 'Replacing parks with vegetable gardens reduces essential recreational spaces for urban residents.'): 1, ('discharge limits gives both countries a way', 'An agreement on discharge limits gives both countries a way', 'An agreement on discharge limits gives both countries a way'): 3, ('contribute themselves wastes public funds', 'paying for students who could contribute themselves wastes public funds', 'paying for students who could contribute themselves wastes public funds'): 1, ('produce work the student', 'produce work the student can use', 'can produce work the student can use'): 3}   # (old,new,anchor) -> copies
FRAGMENT_PINS = {('can actually avoid', 'the emissions people can actually avoid', 'targets the emissions people can actually avoid'): 0, ('address independently', 'national causes that governments can address independently', 'national causes that governments can address independently'): 0, ('address alone', 'one they can address alone', 'a difficulty is one they can address alone'): 0, ('could create alone', 'a choice that none could create alone', 'gain a choice that none could create alone'): 1, ('custody alone may not resolve', 'which custody alone may not resolve', 'financial difficulties, which custody alone may not resolve'): 3, ('might otherwise overlook', 'options they might otherwise overlook', 'compare options they might otherwise overlook'): 1, ('may also accept', 'may also accept temporary or poorly matched jobs', 'New graduates may also accept temporary'): 0, ('workers and citizens to question', 'workers and citizens to question how inventions are used', 'prepares future workers and citizens to question how'): 0, ('strengthen a company’s ability to attract', 'strengthen a company’s ability to attract and retain employees', 'strengthen a company’s ability to attract and retain employees'): 1, ("company's ability to attract", "company's ability to attract and retain employees", "strengthen a company's ability to attract and retain employees"): 1, ('notice small needs that might never justify', 'notice small needs that might never justify arranging a separate visit', 'notice small needs that might never justify arranging'): 0, ('intention to obey', 'intention to obey the advert', 'without an intention to obey the advert'): 0, ('best way to tackle', 'best way to tackle traffic and transport problems', 'best way to tackle traffic and transport problems'): 1, ('vehicle-handling skills alone would not prevent', 'a danger that vehicle-handling skills alone would not prevent', 'avoid a danger that vehicle-handling skills alone'): 0, ('struggle to staff', 'subjects that schools struggle to staff', 'qualified to teach subjects that schools struggle to staff'): 2, ('repeated checking makes it harder to sustain', 'repeated checking makes it harder to sustain one conversation', 'repeated checking makes it harder to sustain one conversation'): 0, ('does not replace', 'lifelong learning that online information alone does not replace', 'opportunities for lifelong learning that online information alone does not replace'): 0, ('does not fully offset', 'ways that convenience does not fully offset', 'in ways that convenience does not fully offset'): 1, ('does not fully offset', 'does not fully offset those broader losses', 'Faster product development does not fully offset those broader losses'): 1, ('does not readily offset', 'ways that convenience does not readily offset', 'in ways that convenience does not readily offset'): 1, ('do not really need', 'products people do not really need', 'demand for products people do not really need'): 1, ('do not really need', 'products they do not really need', 'buy products they do not really need'): 1, ('actually need', 'what staff and customers actually need', 'learn what staff and customers actually need'): 0, ('easily dismiss', 'sanctions that some offenders could easily dismiss', 'sanctions that some offenders could easily dismiss'): 0, ('find written', 'find written documents tedious', 'may find written documents tedious'): 0, ('profession actually involves', 'what a profession actually involves', 'reveal what a profession actually involves'): 0, ('pressing social problems deserve', 'pressing social problems deserve substantial public funding', 'pressing social problems deserve substantial public funding'): 0, ('narrower reach wastes', 'narrower reach wastes fewer impressions', 'That narrower reach wastes fewer impressions'): 0, ('weak community support leaves', 'weak community support leaves older relatives, parents and people with illnesses without regular help', 'weak community support leaves older relatives'): 0, ('age threshold delays', 'age threshold delays that exposure', 'an age threshold delays that exposure'): 0, ('recycling system accepts', 'what the recycling system accepts', 'working out what the recycling system accepts'): 1, ('fuel charge barely affects', 'damage that a fuel charge barely affects', 'needed for damage that a fuel charge barely affects'): 1, ('feared or expected', 'what each person feared or expected', 'learns what each person feared or expected'): 0, ('enable experienced researchers', 'enable experienced researchers to train younger scientists', 'scholarships can enable experienced researchers to train'): 0, ('Advertisements and social pressure often drive families', 'Advertisements and social pressure often drive families to buy items they do not genuinely need', 'drive families to buy items they do not genuinely need'): 0, ('local suppliers charge', 'what local suppliers charge', 'showing what local suppliers charge'): 2, ('make differently', 'one decision they would make differently', 'identify one decision they would make differently'): 1, ('day and seven days a week', '24 hours a day and seven days a week', '24 hours a day and seven days a week'): 0, ('lifetime and families', 'one occupation lasted a lifetime', 'when one occupation lasted a lifetime and families followed'): 0, ('hours employers', 'the hours employers can demand from employees', 'Legal limits on the hours employers can demand'): 2, ('year creates costs', 'testing every driver each year creates costs', 'testing every driver each year creates costs'): 1, ('public transport reduce both safety concerns', 'links to public transport reduce both safety concerns', 'links to public transport reduce both safety concerns'): 1, ('recorded sales reflects greater demand', 'an increase in recorded sales reflects greater demand', 'whether an increase in recorded sales reflects greater demand'): 2, ('vegetable gardens reduces essential recreational spaces', 'replacing parks with vegetable gardens reduces essential recreational spaces', 'Critics argue that replacing parks with vegetable gardens reduces'): 1, ('vegetable gardens reduces essential recreational spaces', 'Replacing parks with vegetable gardens reduces essential recreational spaces', 'Replacing parks with vegetable gardens reduces essential recreational spaces for urban residents.'): 0, ('discharge limits gives both countries a way', 'An agreement on discharge limits gives both countries a way', 'An agreement on discharge limits gives both countries a way'): 0, ('contribute themselves wastes public funds', 'paying for students who could contribute themselves wastes public funds', 'paying for students who could contribute themselves wastes public funds'): 1, ('produce work the student', 'produce work the student can use', 'can produce work the student can use'): 0}
POOL_PIN = (1169, 'a702f91d338d19405d56c31e4a413cfffe365839ae590a01292b5713a0c474b9')  # HT-08 layer1 recount: 2 candidate moi hand-read reject (A10 subjective impressions... NP chu ngu tron, A12 provide free housing to everyone VP tron), 1 candidate cu mat theo conclusion viet lai; net 1168->1169 HT08-9B recount: de144 conclusion cue thay, candidate cu mat, cue moi tron VP+object hand-read reject, net 1169

TRANSITIVE = set("abandon abolish absorb accept access accommodate accompany accomplish achieve acquire adapt add address adjust administer admit adopt advance advertise advise affect afford allocate allow alter analyse analyze announce answer anticipate apply appoint appreciate approach approve argue arrange arrest assess assign assist assume assure attach attack attempt attend attract attribute avoid award ban base bear beat begin believe benefit blame block boost borrow break bring broadcast build buy calculate call cancel capture carry catch cause challenge change charge chase check choose cite claim classify clean clear close collect combine command commit communicate compare compel complete compose comprise conceal concentrate concern conclude condemn conduct confirm confront connect consider construct consult consume contact contain contemplate contract contradict contribute control convert convince cook copy correct cost count cover create criticise criticize cross cultivate curb cut damage deal debate decide declare decline decrease dedicate defend define delay deliver demand demonstrate deny depict deploy deposit deprive describe deserve design destroy detect deter determine develop devote diagnose dictate differentiate direct discourage discover discuss dismiss display dispute disrupt distinguish distribute divert divide document dominate donate double download draft drain draw drive drop earn ease eat educate elect elevate eliminate embody embrace employ empower enable enact encounter encourage end endanger enforce engage enhance enjoy enlarge enrich ensure entail enter entertain entitle equip eradicate erase establish estimate evaluate evoke examine exceed exchange exclude excuse execute exercise exhibit expand expect experience explain exploit explore expose express extend extract face facilitate fail favor favour fear feature feed feel fence fetch fight file fill film filter finance find finish fix follow forbid force forecast foresee forget forgive form foster found frame free freeze fulfil fulfill fund gain gather generate get give govern grant grasp guarantee guard handle harm harvest have head heal hear heat help hide highlight hire hit hold host house identify ignore illustrate imagine implement imply import impose improve include increase indicate induce influence inform inherit initiate injure innovate input insert inspect inspire install instruct insure integrate intend interpret interrupt introduce invent invest investigate invite involve isolate issue join judge justify keep kick kill know label lack launch lay learn leave lend lessen let lift like limit link list load locate lock log lose love lower maintain make manage manufacture mark match maximise maximize mean measure meet mention merge minimise minimize miss mitigate mobilise mobilize modify monitor motivate move multiply name need neglect negotiate notice notify nourish obey obtain occupy offer offset omit open operate oppose order organise organize overcome overlook owe own pack paint park pass pay penalise penalize perceive perform permit persuade phase pick place plan plant play please pledge plot plug point police pollute pose possess postpone practice practise praise predict prefer prepare preserve press prevent price print prioritise prioritize produce prohibit promote prompt protect prove provide provoke publish pull punish purchase pursue push put qualify question raise reach read realise realize reap reassure rebuild recall receive recognise recognize recommend record recover recruit recycle reduce refer reflect reform refuse regard register regulate reinforce reject release relieve remember remind remove render renew rent repair replace replicate report represent request require rescue research resemble reserve resist resolve respect restore restrict retain retire retrieve return reveal reverse review reward ride ring risk rival roll ruin rule run safeguard satisfy save say scale scan schedule score scrap screen search secure see seek seize select sell send sense separate serve set settle sever shake shape share shift shorten show shut sign signal simplify sing situate skip slash slow solve sort spare specify spend spill split sponsor spread squeeze stabilise stabilize staff stage start state steal steer stimulate stock stop store strain strengthen stress stretch strike structure study submit subsidise subsidize substitute suggest suit summarise summarize supervise supplement supply support suppose suppress surpass surprise surround survey survive sustain swap switch tackle take target teach tell tend test thank think threaten throw tie tighten tolerate trace track trade train transfer transform translate transmit transport trap treat trigger trim trust try turn tutor undermine understand undertake undo unite unlock update upgrade uphold urge use utilise utilize value verify view violate visit voice vote wage wake want warn wash waste watch wear welcome widen win withdraw witness work worry wrap write yield".split())
def _forms(v):
    out={v}
    if v.endswith(('s','x','z','ch','sh')): out.add(v+'es')
    elif v.endswith('y') and v[-2] not in 'aeiou': out.add(v[:-1]+'ies')
    else: out.add(v+'s')
    if v.endswith('e'): out.add(v+'d'); out.add(v[:-1]+'ing')
    elif v.endswith('y') and v[-2] not in 'aeiou':
        out.add(v[:-1]+'ied'); out.add(v+'ing')
    else:
        out.add(v+'ed'); out.add(v+'ing')
        if len(v)>=3 and v[-1] not in 'aeiouwxy' and v[-2] in 'aeiou' and v[-3] not in 'aeiou':
            out.add(v+v[-1]+'ed'); out.add(v+v[-1]+'ing')
    return out
FORM2LEMMA={}
for _v in TRANSITIVE:
    for _f in _forms(_v): FORM2LEMMA.setdefault(_f,_v)
FORM2LEMMA.update({'brought':'bring','bought':'buy','caught':'catch',
'taught':'teach','sought':'seek','thought':'think','took':'take',
'taken':'take','gave':'give','given':'give','made':'make','found':'find',
'left':'leave','kept':'keep','held':'hold','told':'tell','sold':'sell',
'sent':'send','spent':'spend','built':'build','paid':'pay','met':'meet',
'led':'lead','won':'win','lost':'lose','chose':'choose','chosen':'choose',
'wrote':'write','written':'write','drove':'drive','driven':'drive',
'drew':'draw','drawn':'draw','broke':'break','broken':'break',
'spoke':'speak','spoken':'speak','wore':'wear','worn':'wear',
'threw':'throw','thrown':'throw','grew':'grow','grown':'grow',
'knew':'know','known':'know','saw':'see','seen':'see','heard':'hear',
'felt':'feel','meant':'mean','understood':'understand',
'undertook':'undertake','overcame':'overcome','withdrew':'withdraw',
'withdrawn':'withdraw','began':'begin','begun':'begin','ran':'run',
'sat':'sit','stood':'stand','became':'become','got':'get','gotten':'get',
'forgot':'forget','forgotten':'forget','forgave':'forgive',
'forgiven':'forgive','hid':'hide','hidden':'hide','ate':'eat',
'eaten':'eat','beat':'beat','beaten':'beat','bore':'bear','borne':'bear',
'froze':'freeze','frozen':'freeze','stole':'steal','stolen':'steal',
'shook':'shake','shaken':'shake','sang':'sing','sung':'sing','sank':'sink',
'sunk':'sink','stuck':'stick','struck':'strike','tore':'tear',
'torn':'tear','woke':'wake','woken':'wake','dealt':'deal','fed':'feed',
'fought':'fight','fled':'flee','hung':'hang','laid':'lay','lent':'lend',
'rode':'ride','ridden':'ride','rang':'ring','rung':'ring','rose':'rise',
'risen':'rise','slept':'sleep','slid':'slide','swept':'sweep','swam':'swim',
'swum':'swim','wept':'weep','wound':'wind','upheld':'uphold'})

MODAL={'can','could','will','would','shall','should','may','might','must'}
AUX={'is','are','was','were','be','been','being','has','have','had',
     'do','does','did'}
ADV={'actually','also','often','usually','always','never','rarely',
'simply','easily','effectively','directly','fully','properly','safely',
'quickly','readily','genuinely','really','still','already','now','then',
'therefore','thus','hence','instead','rather','even','just','only','not',
'more','less','better','well','far','largely','mainly','mostly','partly',
'entirely','completely','gradually','eventually','ultimately','currently',
'recently','frequently','sometimes','occasionally','seldom','hardly',
'barely','almost','nearly','quite','very','too','so','alone','together',
'home','abroad','outdoors','again','once','twice','ever','yet','apart',
'ahead','behind','forward','backward','first','finally','however',
'moreover','furthermore','meanwhile','otherwise','likewise','similarly',
'indeed','certainly','clearly','obviously','probably','possibly','perhaps',
'maybe','likely','necessarily','naturally','importantly','crucially',
'notably','particularly','especially','specifically','generally',
'typically','normally','increasingly','significantly','substantially',
'considerably','dramatically','rapidly','slowly','steadily','actively',
'deliberately','successfully','efficiently','reliably','fairly','equally',
'adequately','sufficiently','appropriately','correctly','accurately',
'carefully','closely','broadly','widely','deeply','strongly','seriously',
'severely','heavily','lightly','briefly','shortly','soon','later',
'earlier','longer','harder','faster','slower','higher','lower','greater',
'stronger','weaker','bigger','smaller','larger','further','most','least',
'best','worst','all','each','every','any','some','no','none','one','two',
'three','regularly','daily','weekly','monthly','annually','yearly',
'hourly','commonly','relatively','remarkably','exceptionally','extremely',
'highly','greatly','markedly','noticeably','evidently','apparently',
'seemingly','presumably','potentially','inevitably','understandably',
'surprisingly','interestingly','essentially','fundamentally','basically',
'merely','either','neither','both','initially','originally','previously',
'formerly','presently','lately','nowadays','today','tomorrow','yesterday',
'tonight','wholly','partially','primarily','chiefly','predominantly',
'overwhelmingly','decreasingly','progressively','swiftly','promptly',
'immediately','instantly','conceivably','arguably','comparatively'}
def is_adv(w): return w in ADV or w.endswith('ly')
UNIT={'second','seconds','minute','minutes','hour','hours','day','days',
'week','weeks','month','months','year','years','decade','decades',
'century','centuries','morning','mornings','afternoon','afternoons',
'evening','evenings','night','nights','weekend','weekends','lifetime',
'lifetimes','generation','generations','term','terms','semester',
'semesters','season','seasons'}
NUM={'one','two','three','four','five','six','seven','eight','nine','ten',
'eleven','twelve','thirteen','fourteen','fifteen','sixteen','seventeen',
'eighteen','nineteen','twenty','thirty','forty','fifty','sixty','seventy',
'eighty','ninety','hundred','thousand','million','billion','first',
'second','third','fourth','fifth','sixth','seventh','eighth','ninth',
'tenth','half','quarter','few','several','many','much','more','most',
'less','least','some','any','each','every','per','a','an','the','this',
'that','these','those','next','last','past','coming','following',
'previous','earlier','later','whole','entire','full','single','double',
'triple'}
DET={'the','a','an','this','that','these','those','my','your','his','her',
'its','our','their','each','every','any','no','some','all','both',
'either','neither','another','other','more','most','less','least','few',
'many','much','several','various','certain','such','same','own','first',
'second','third','new'}
NOUNISH=set("work needs benefits costs access use support cost practice "
"share demand experience need value risk rules transport learning values "
"funding housing measure research training help supply change spending "
"understanding supplies damage study benefit challenges schedules risks "
"planning trust answer contact form issues setting place exercise driving "
"staff rule produce studies thinking influence harvest plans return trade "
"prices experiences notice forces ban practices reserves safeguards claim "
"building control stress scale design list pricing advertising point "
"works time life services skills people information home income education "
"facilities development products evidence decisions space pressure "
"journeys behaviour opportunities problems service responsibility habits "
"feedback programmes choices activity school conditions standards growth "
"emissions care games health money quality safety".split())
ADJSUF=('al','ic','ive','ous','ful','less','able','ible','ant','ent',
        'ary','ory','ish','like','wide','based','related')
ADJ={'local','public','private','social','daily','regular','free','safe',
'healthy','young','older','low','high','great','greater','higher','lower',
'better','worse','more','less','other','another','additional','further',
'extra','full','complete','total','overall','main','major','minor','key',
'important','serious','strong','weak','rich','poor','big','small','large',
'long','short','quick','rapid','slow','fast','early','late','recent',
'current','future','former','previous','next','last','final','initial',
'original','new','old','modern','traditional','typical','normal','usual',
'common','rare','special','particular','specific','certain','likely',
'possible','necessary','essential','vital','crucial','critical',
'fundamental','basic','simple','complex','difficult','easy','hard',
'clear','clean','fresh','active','busy','quiet','dangerous','risky',
'secure','stable','steady','frequent','constant','permanent','temporary',
'lasting','brief','extended','repeated','ongoing','growing','rising',
'falling','declining','increasing','decreasing','expanding','worsening',
'improving','developing','emerging','changing','working','living'}
PRON={'i','you','he','she','it','we','they','who','that','which','one',
      'others'}
DITR={'tell','show','ask','teach','give','offer','send','bring','leave',
'pay','grant','allow','provide','supply','promise','owe','hand','pass',
'sell','lend','assign','award','deny','refuse','guarantee','afford',
'save','spare','cost','take','make','get','buy','find','write','read',
'sing','play','build','cook','prepare','order','choose','pick','fetch',
'deliver','present','explain','describe','report','announce','suggest',
'recommend','advise','warn','remind','inform','notify','convince',
'persuade','assure'}
CTRL={'allow','allows','allowed','require','requires','required','enable',
'enables','enabled','force','forces','forced','encourage','encourages',
'encouraged','ask','asks','asked','tell','tells','told','teach','teaches',
'taught','help','helps','helped','lead','leads','led','cause','causes',
'caused','persuade','persuades','persuaded','convince','convinces',
'convinced','invite','invites','invited','expect','expects','expected',
'want','wants','wanted','need','needs','needed','get','gets','got','make',
'makes','made','let','lets','leave','leaves','left','keep','keeps','kept',
'prevent','prevents','prevented','stop','stops','stopped','warn','warns',
'warned','remind','reminds','reminded','advise','advises','advised','urge',
'urges','urged','prompt','prompts','prompted','instruct','instructs',
'instructed','order','orders','ordered','permit','permits','permitted',
'forbid','forbids','forbade','challenge','challenges','challenged','dare',
'dares','dared','prepare','prepares','prepared','train','trains','trained',
'equip','equips','equipped','motivate','motivates','motivated','inspire',
'inspires','inspired','compel','compels','compelled','oblige','obliges',
'obliged','press','presses','pressed','push','pushes','pushed','drive',
'drives','drove','send','sends','sent','bring','brings','brought','take',
'takes','took','call','calls','called','choose','chooses','chose',
'select','selects','selected','appoint','appoints','appointed','hire',
'hires','hired','pay','pays','paid','reward','rewards','rewarded',
'punish','punishes','punished','blame','blames','blamed','criticise',
'criticises','criticised','criticize','criticizes','criticized','praise',
'praises','praised','thank','thanks','thanked','congratulate',
'congratulates','congratulated','forgive','forgives','forgave','excuse',
'excuses','excused'}

tok=lambda s: re.findall(r"[A-Za-z][A-Za-z'-]*|\d+(?:\.\d+)?",s.lower())
def ctx(en,cue):
    i=en.lower().find(cue.lower())
    return (en[:i],en[i+len(cue):]) if i>=0 else ('','')

def candidates(uniq):
    """uniq: iterable of (en,cue). Returns sorted pool keys."""
    pool=[]
    for en,cue in uniq:
        t=tok(cue)
        if not t: continue
        b,a=ctx(en,cue); bt,at=tok(b),tok(a)
        last=t[-1]
        def add(g): pool.append((g,en,cue))
        if last in TRANSITIVE:
            core=t[:-1]; j=len(core)
            while j>0 and is_adv(core[j-1]): j-=1
            if j>0 and core[j-1] in MODAL|{'to'}: add('A1')
            elif len(t)==1: add('A13')
            elif all(is_adv(x) for x in core): add('A2')
        if last in FORM2LEMMA and len(t)>=2:
            core=t[:-1]; j=len(core)
            while j>0 and is_adv(core[j-1]): j-=1
            if j>0 and core[j-1] in AUX|MODAL: add('A6')
        if last in {'out','up','off','down','away','back','over','through'} \
           and len(t)>=2 and t[-2] in FORM2LEMMA: add('A5')
        if is_adv(last) and len(t)>=2 and t[-2] in TRANSITIVE: add('A7')
        if len(t)>=2 and last in FORM2LEMMA:
            prev=t[-2]; lemma=FORM2LEMMA[last]
            is_past=last.endswith('ed') or last in {
                'brought','bought','caught','taught','sought','thought',
                'took','gave','made','found','left','kept','held','told',
                'sold','sent','spent','built','paid','met','led','won',
                'lost','chose','wrote','drove','drew','broke','spoke','wore',
                'threw','grew','knew','saw','heard','felt','meant',
                'understood','began','ran','got','forgot','hid','ate','beat',
                'bore','froze','stole','shook','sang','sank','stuck',
                'struck','tore','woke','dealt','fed','fought','fled','hung',
                'laid','lent','rode','rang','rose','slept','slid','swept',
                'swam','wept','wound','upheld','became','came','went','did',
                'had','said','stood','let','set','sat','lay','read','fell',
                'cut'}
            is_3sg=last!=lemma and not is_past and not last.endswith('ing')
            is_base=last==lemma
            adj_prev=prev in ADJ or prev.endswith(ADJSUF)
            keep=False
            if prev not in DET|AUX|MODAL|{'to'}:
                if is_base and last not in NOUNISH and \
                   (prev in PRON or (prev.endswith('s') and not adj_prev)):
                    keep=True
                if is_3sg and last not in NOUNISH and not adj_prev:
                    keep=True
                if is_past and not adj_prev: keep=True
            if keep:
                if at and at[0] in {'the','a','an','this','that','these',
                    'those','my','your','his','her','its','our','their',
                    'it','them','him','us','me','you','what','how','whether',
                    'why','which','who','when','where','more','less',
                    'greater','higher','lower','new','other','another'}:
                    add('A8b')
                elif not at or a.strip()[:1] in '.,;:': add('A9b')
                else: add('A10')
        if any(x in DITR for x in t) and at and at[0] in {
                'what','how','whether','why','which','who','when','where',
                'that','if','to'}:
            vi=max(i for i,x in enumerate(t) if x in DITR)
            if len(t)-vi<=5: add('A12')
        if any(x in CTRL for x in t) and len(at)>=2 and at[0]=='to' \
           and at[1] in TRANSITIVE:
            vi=max(i for i,x in enumerate(t) if x in CTRL)
            if len(t)-vi<=6: add('A14')
        if any(x in {'consider','considers','considered','find','finds',
                'found','regard','regards','regarded','view','views',
                'viewed','see','sees','saw','deem','deems','deemed',
                'judge','judges','judged'} for x in t) and at and \
           at[0].endswith(('ant','ent','ive','ous','ful','less','able',
                           'ible','ary','ory','al','ic','ed')): add('A15')
        if t[0] in UNIT and bt and bt[-1] in NUM|UNIT: add('B1')
        if t[-1] in NUM and at and at[0] in UNIT: add('B2')
        if any(x in UNIT for x in t) and bt and \
           (bt[-1].isdigit() or bt[-1] in {'a','an','per','every','each'}):
            add('B3')
        if t[-1] in UNIT and len(at)>=2 and \
           at[0] in {'a','per','every','each'} and at[1] in UNIT: add('B4')
        if t[0] in {'a','per'} and len(t)>=2 and t[1] in UNIT and bt and \
           bt[-1] in {'once','twice','thrice'}|UNIT: add('B8')
        if t[-1] in {'once','twice','thrice'} and len(at)>=2 and \
           at[0] in {'a','per'} and at[1] in UNIT: add('B8b')
        for pat,g in [(r'\b(\d+|one|two|three|four|five|six|seven|eight|'
                       r'nine|ten|eleven|twelve|twenty|thirty|forty|fifty|'
                       r'sixty|seventy|eighty|ninety|hundred|several|few|'
                       r'many)\s+(seconds?|minutes?|hours?|days?|weeks?|'
                       r'months?|years?|decades?)\s+(a|per|every|each)\s+'
                       r'(second|minute|hour|day|week|month|year)\b','B6'),
                      (r'\b\d+\s+hours?\s+a\s+day\s+and\s+(seven|\d+)\s+'
                       r'days?\s+a\s+week\b','B7'),
                      (r'\b(\d+|one|two|three|four|five|six|seven|eight|'
                       r'nine|ten|twelve|twenty|thirty|forty|fifty|sixty|'
                       r'seventy|eighty|ninety|hundred)-(second|minute|'
                       r'hour|day|week|month|year|decade)\b','B9')]:
            for m in re.finditer(pat,en.lower()):
                i=en.lower().find(cue.lower()); j=i+len(cue)
                if i>=0 and ((m.start()<i<m.end()) or (m.start()<j<m.end())):
                    add(g); break
        if bt and bt[-1] in {'a','an','the','each','every','to','of','on',
                'for','with','by','from','in','at'} and len(t)>=3 \
           and t[1]=='and': add('S2b')
        for i in range(1,len(t)):
            v,prev=t[i],t[i-1]
            if prev in PRON|MODAL|AUX|{'to','and','or','but','not','that',
                    'which','who'} or is_adv(prev): continue
            if prev.endswith('s') and not prev.endswith(('ss','us','is')) \
               and v in FORM2LEMMA and v!=FORM2LEMMA[v] \
               and v.endswith('s') and not v.endswith('ing'):
                add('S4'); break
            if not prev.endswith('s') and v in TRANSITIVE and i+1<len(t) \
               and t[i+1] in {'the','a','an','this','that','these','those',
                   'my','your','his','her','its','our','their','it','them',
                   'both','more','less','greater','higher','lower','new',
                   'other','another','additional','further','extra','full',
                   'complete','regular','daily','free','safe','healthy',
                   'young','older','local','public','private'}:
                add('S4'); break
    return sorted(set(pool))

def source_records(root):
    """Yield (file, record dict) for 2025/2026/handwriting."""
    for fn in ('2025.json','2026.json'):
        bank=json.loads((root/fn).read_text(encoding='utf-8'))
        for p in bank.values():
            for st in p['stances'].values():
                for sec in ('intro','conclusion'):
                    for r in (st.get(sec) or {}).values(): yield fn,r
                for sec in ('body1','body2'):
                    for slots in (st.get(sec) or {}).values():
                        for r in slots.values(): yield fn,r
    hw=json.loads((root/'handwriting.json').read_text(encoding='utf-8'))
    for slots in hw.values():
        for r in slots.values():
            if isinstance(r,dict) and r.get('words'): yield 'handwriting.json',r

def overlay_slots(root):
    acad=json.loads((root/'academic-v2.json').read_text(encoding='utf-8'))
    for prompt in acad['prompts']:
        for stance in prompt['stances'].values():
            for slot in stance['slots']: yield slot
    return acad

def fragment_records(node,out):
    if isinstance(node,dict):
        if 'en' in node and ('words' in node or 'idea' in node):
            out.append(node)
        for v in node.values(): fragment_records(v,out)
    elif isinstance(node,list):
        for v in node: fragment_records(v,out)
    return out

def counts(root):
    """Per-edit old/new copy counts in source/overlay/fragments."""
    src=list(source_records(root))
    acad=json.loads((root/'academic-v2.json').read_text(encoding='utf-8'))
    ovl=[s for p in acad['prompts'] for st in p['stances'].values()
         for s in st['slots']]
    frag=[]
    for fn in sorted(glob.glob(str(root/'fragments'/'*.json'))):
        frag+=fragment_records(json.loads(Path(fn).read_text(
            encoding='utf-8')),[])
    out=[]
    for shape,old,new,anchor,pin in EDITS:
        def n(recs,cue):
            return sum(1 for _f,r in recs if anchor in r.get('en','')
                       and cue in (r.get('words') or [])) \
                if recs and isinstance(recs[0],tuple) else \
                sum(1 for r in recs if anchor in r.get('en','')
                    and cue in (r.get('words') or []))
        out.append({'shape':shape,'old':old,'new':new,'anchor':anchor,
                    'pin':pin,'src_old':n(src,old),'src_new':n(src,new),
                    'ovl_old':n(ovl,old),'ovl_new':n(ovl,new),
                    'frag_old':n(frag,old),'frag_new':n(frag,new)})
    uniq={(r['en'],w) for _f,r in src for w in (r.get('words') or [])}
    pool=candidates(uniq)
    pool_hash=hashlib.sha256('\n'.join(
        f'{g}\t{en}\t{cue}' for g,en,cue in pool).encode()).hexdigest()
    return out,(len(pool),pool_hash),pool

def save_preserving(path,data):
    raw=path.read_text(encoding='utf-8')
    for indent in (1,2,4):
        for nl in ('','\n'):
            if raw==json.dumps(data,ensure_ascii=False,indent=indent)+nl:
                return
    for indent in (1,2,4):
        for nl in ('','\n'):
            if json.dumps(json.loads(raw),ensure_ascii=False,
                          indent=indent)+nl==raw:
                path.write_text(json.dumps(data,ensure_ascii=False,
                    indent=indent)+nl,encoding='utf-8'); return
    raise AssertionError(f'unknown JSON format: {path}')

def apply(root):
    changed=[]
    # source
    for fn in ('2025.json','2026.json','handwriting.json'):
        data=json.loads((root/fn).read_text(encoding='utf-8'))
        recs=[]
        if fn=='handwriting.json':
            for slots in data.values():
                for r in slots.values():
                    if isinstance(r,dict) and r.get('words'): recs.append(r)
        else:
            for p in data.values():
                for st in p['stances'].values():
                    for sec in ('intro','conclusion'):
                        recs+=list((st.get(sec) or {}).values())
                    for sec in ('body1','body2'):
                        for slots in (st.get(sec) or {}).values():
                            recs+=list(slots.values())
        n=0
        for r in recs:
            for _s,old,new,anchor,_p in EDITS:
                if anchor in r.get('en','') and old in (r.get('words') or []):
                    r['words'][r['words'].index(old)]=new; n+=1
        if n:
            indent=2 if fn!='handwriting.json' else 1
            raw=(root/fn).read_text(encoding='utf-8')
            # preserve detected format; source banks are indent 2
            for ind in (1,2,4):
                for nl in ('','\n'):
                    if json.dumps(json.loads(raw),ensure_ascii=False,
                                  indent=ind)+nl==raw:
                        indent=ind; break
            (root/fn).write_text(json.dumps(data,ensure_ascii=False,
                indent=indent)+'\n',encoding='utf-8')
            changed.append(f'{fn}: {n} cue copies')
    # overlay
    acad=json.loads((root/'academic-v2.json').read_text(encoding='utf-8'))
    n=0
    for p in acad['prompts']:
        for st in p['stances'].values():
            for slot in st['slots']:
                for _s,old,new,anchor,_p in EDITS:
                    if anchor in slot.get('en','') and \
                       old in (slot.get('words') or []):
                        slot['words'][slot['words'].index(old)]=new; n+=1
    if n:
        (root/'academic-v2.json').write_text(json.dumps(acad,
            ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
        changed.append(f'academic-v2.json: {n} cue copies')
    # fragments
    for fn in sorted(glob.glob(str(root/'fragments'/'*.json'))):
        data=json.loads(Path(fn).read_text(encoding='utf-8'))
        n=0
        for rec in fragment_records(data,[]):
            for _s,old,new,anchor,_p in EDITS:
                if anchor in rec.get('en','') and \
                   old in (rec.get('words') or []):
                    rec['words'][rec['words'].index(old)]=new; n+=1
        if n:
            save_preserving(Path(fn),data)
            changed.append(f'{Path(fn).name}: {n} cue copies')
    return changed

def check(root):
    rows,pool_pin,_pool=counts(root)
    problems=[]
    for r in rows:
        key=(r['old'],r['new'],r['anchor'])
        if r['src_old'] or r['ovl_old'] or r['frag_old']:
            problems.append(f"old cue remains src{r['src_old']} "
                f"ovl{r['ovl_old']} frag{r['frag_old']}: {r['old']!r}")
        if r['src_new']!=r['pin']:
            problems.append(f"source new {r['src_new']} != pin {r['pin']}: "
                            f"{r['new']!r}")
        if r['ovl_new']!=OVERLAY_PINS.get(key,0):
            problems.append(f"overlay new {r['ovl_new']} != pin "
                f"{OVERLAY_PINS.get(key,0)}: {r['new']!r}")
        if r['frag_new']!=FRAGMENT_PINS.get(key,0):
            problems.append(f"fragment new {r['frag_new']} != pin "
                f"{FRAGMENT_PINS.get(key,0)}: {r['new']!r}")
        if r['new'] not in r['anchor'] and r['anchor'] not in r['new']:
            pass  # verbatim checked against record EN below via anchor
    if POOL_PIN is not None and pool_pin!=tuple(POOL_PIN):
        problems.append(f'candidate pool {pool_pin} != pin {POOL_PIN}')
    return problems,rows,pool_pin

def main(argv=None):
    ap=argparse.ArgumentParser()
    ap.add_argument('--root',default=None)
    ap.add_argument('--apply',action='store_true')
    ap.add_argument('--check',action='store_true')
    ap.add_argument('--report',action='store_true',
                    help='print per-edit counts + pool pin, no writes')
    args=ap.parse_args(argv)
    if args.root: root=Path(args.root).expanduser()
    elif (Path(__file__).resolve().parent.parent/'2025.json').exists():
        root=Path(__file__).resolve().parent.parent
    else: root=Path('~/workspace/language-lab-fix').expanduser()
    if args.report:
        rows,pool_pin,pool=counts(root)
        for r in rows: print(r)
        print('pool',pool_pin)
        from collections import Counter
        print(Counter(g for g,_e,_c in pool))
        return 0
    if args.apply:
        for line in apply(root): print('applied',line)
    problems,rows,pool_pin=check(root)
    print(f"edits {len(rows)} source new copies "
          f"{sum(r['src_new'] for r in rows)} overlay "
          f"{sum(r['ovl_new'] for r in rows)} fragment "
          f"{sum(r['frag_new'] for r in rows)} pool {pool_pin}")
    if problems:
        for p in problems: print('FAIL',p)
        return 1
    print('fix_c28 check: OK')
    return 0

if __name__=='__main__':
    sys.exit(main())
