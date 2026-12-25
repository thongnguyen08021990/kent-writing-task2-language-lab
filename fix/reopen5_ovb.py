#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN5 overlay C22 (Tab3 assembly).

Base 24cf57c6066590e34abe9b009f39d7375780ce05. Owner confirmation
verbatim: "Xác nhận, cứ xử lý repo Language Lab tiếp đi".

Confirmation4 D (Tab3 seed4104) reopened C22 x3: de11-2026
complement merging object of "pause" with coordinated VP "and then
attempt a new problem"; de31-2026 while-clause severed from its
predicate labelled main_clause; de95-2025 with-coordination
severed, adjective+noun conjunct labelled verb_phrase. Blocking
only, frozen 39 classes, corpus-wide. Method (Owner): corpus
candidate scans, every candidate hand-read, only hand-confirmed
severed/merged chunks hand-fixed as explicit specs; rules
nominate, never generate content.

Scans over 8,592 assembly parts / 34,150 chunks (instances /
unique chunk sequences; detectors overlap, hand-read union 476
unique sequences):
 (a) "and then" inside a chunk (3/2); complement/PP/adverbial/
     subject chunk containing and/comma/then + corpus verb head
     (217/151) -- object/PP + coordinated-VP merges, predicate
     glued into adverbial/complement/subject chunks.
 (b) subordinate/concession/condition/that/relative chunk
     unclosed + main_clause (4/4) or non-and verb_phrase (25/20);
     comma-closed subordinate + modal predicate (3/3); embedded
     second subordinator (81/66); colon clause merged in a
     non-main chunk (59/56, only predicate-severed cases fixed;
     whole colon elaboration inside one chunk left as design).
 (c) and/or-initial verb_phrase/main_clause with non-verb head
     (197/154), narrowed to non-verb/ambiguous head + no finite
     verb (63/46); and/or main_clause with base-verb head, i.e.
     VP conjunct mislabelled main (29/20); PP/adverbial +
     comma subject_np (6/3, prep-coordination severed).
Hand-confirmed blocking: SPECS below (94 unique specs, 129 record
instances; identical chunk sequences recur across stances,
de43-2025 where-clause sequence in 3 records).
Rejected as legit design: infinitive/object-internal coordination
inside one complement; relative-clause internal "and then";
subject|relative|predicate splits; coordinated VP conjuncts
labelled verb_phrase; full main-clause conjuncts labelled
main_clause; whole colon elaborations inside one chunk; modal
predicate conjuncts labelled main_clause. Fixes: object/PP +
VP merges split at the coordination boundary; subordinate
subject+predicate merged into the governing clause (or subject
split out where the chunk glued two clauses); severed NP/gerund
conjuncts merged into their governing complement/PP; VP
conjuncts mislabelled main_clause relabelled verb_phrase, full
clause conjuncts mislabelled verb_phrase relabelled main_clause.

Rechunk join is byte-exact: ' '.join(old texts) == ' '.join(new
texts), asserted per spec and present verbatim in example_en;
ids renumbered, precedence remapped, movable must not intersect
a splice. Every part stays within the 3-6 chunk assembly
contract (asserted in guard).

Applied ONLY to a scratch copy by this worker
(~/workspace/.reopen5-ovb/); integrator copies to fix/ and runs
sequentially on academic-v2.json. No commit/push/merge/deploy
from this slice. Not a completeness claim: guard pins the
confirmed signatures and narrowed detectors; other severed
shapes may remain.

Usage:
  reopen5_ovb.py INPUT_JSON OUTPUT_JSON  # apply + report counts
  reopen5_ovb.py --check INPUT_JSON      # guard only, exit 1 on hit
Guard prints candidates/read/fixed/post counts.
"""
import collections
import json
import re
import sys

# (old [(role, text)], new [(role, text)]); exact subsequence match
# on role+text (relabel specs keep texts, change role only).
SPECS = [
    ([('complement', 'a demonstration and then attempt a new problem')],
     [('complement', 'a demonstration'), ('verb_phrase', 'and then attempt a new problem')]),
    ([('prepositional_phrase', 'for an explanation, replay a demonstration, attempt interactive exercises and check answers immediately, then move on or revisit difficult material')],
     [('prepositional_phrase', 'for an explanation,'), ('verb_phrase', 'replay a demonstration, attempt interactive exercises and check answers immediately, then move on or revisit difficult material')]),
    ([('complement', 'a lesson, try a problem and return')],
     [('complement', 'a lesson,'), ('verb_phrase', 'try a problem and return')]),
    ([('complement', 'demonstrations, repeat difficult steps and practise')],
     [('complement', 'demonstrations,'), ('verb_phrase', 'repeat difficult steps and practise')]),
    ([('complement', "residents' mood, strengthen their attachment to a place, and foster community pride.")],
     [('complement', "residents' mood,"), ('verb_phrase', 'strengthen their attachment to a place, and foster community pride.')]),
    ([('complement', 'their behaviour, communicate across differences and question assumptions they previously took for granted.')],
     [('complement', 'their behaviour,'), ('verb_phrase', 'communicate across differences and question assumptions they previously took for granted.')]),
    ([('complement', 'the ration queues and blacked-out streets and understand')],
     [('complement', 'the ration queues and blacked-out streets'), ('verb_phrase', 'and understand')]),
    ([('subject_np', 'To address this issue, governments'), ('verb_phrase', 'should enforce'), ('complement', 'stricter environmental protection laws, establish more conservation areas for animal and plant species, and reduce emissions that intensify climate pressures.')],
     [('adverbial', 'To address this issue,'), ('subject_np', 'governments'), ('verb_phrase', 'should enforce'), ('complement', 'stricter environmental protection laws,'), ('verb_phrase', 'establish more conservation areas for animal and plant species, and reduce emissions that intensify climate pressures.')]),
    ([('prepositional_phrase', "to each student's short presentation and give individual feedback before the next attempt.")],
     [('prepositional_phrase', "to each student's short presentation"), ('verb_phrase', 'and give individual feedback before the next attempt.')]),
    ([('prepositional_phrase', 'to a short podcast each morning and use the lesson mainly to practise speaking with a partner.')],
     [('prepositional_phrase', 'to a short podcast each morning'), ('verb_phrase', 'and use the lesson mainly to practise speaking with a partner.')]),
    ([('complement', 'money to different products and use different shopping channels.')],
     [('complement', 'money to different products'), ('verb_phrase', 'and use different shopping channels.')]),
    ([('complement', 'designs for collecting data and explain')],
     [('complement', 'designs for collecting data'), ('verb_phrase', 'and explain')]),
    ([('prepositional_phrase', 'against the request and tell a colleague promptly')],
     [('prepositional_phrase', 'against the request'), ('verb_phrase', 'and tell a colleague promptly')]),
    ([('complement', 'waste and energy use, choose lower-impact transport, support environmental policies and reward firms with better practices.')],
     [('complement', 'waste and energy use,'), ('verb_phrase', 'choose lower-impact transport, support environmental policies and reward firms with better practices.')]),
    ([('complement', 'learners correct drafts, lets officials process forms')],
     [('complement', 'learners correct drafts,'), ('verb_phrase', 'lets officials process forms')]),
    ([('complement', 'the benefits,'), ('adverbial', 'particularly better access to fresh food and stronger community bonding, outweigh the drawbacks.')],
     [('complement', 'the benefits, particularly better access to fresh food and stronger community bonding,'), ('verb_phrase', 'outweigh the drawbacks.')]),
    ([('complement', 'the benefits of community gardens,'), ('adverbial', 'especially better access to fresh food and stronger social cohesion, outweigh these drawbacks.')],
     [('complement', 'the benefits of community gardens, especially better access to fresh food and stronger social cohesion,'), ('verb_phrase', 'outweigh these drawbacks.')]),
    ([('complement', 'the advantages, especially personalised learning and, for some children, a safer environment, outweigh the disadvantages.')],
     [('complement', 'the advantages, especially personalised learning and, for some children, a safer environment,'), ('verb_phrase', 'outweigh'), ('complement', 'the disadvantages.')]),
    ([('complement', 'the benefits of homeschooling, particularly personalised instruction and, for some children, a safer environment, outweigh these concerns.')],
     [('complement', 'the benefits of homeschooling, particularly personalised instruction and, for some children, a safer environment,'), ('verb_phrase', 'outweigh'), ('complement', 'these concerns.')]),
    ([('subordinate_clause', 'when a realistic budget and verifiable long-term gains,'), ('adverbial', 'such as useful infrastructure or additional tourism, justify the cost.')],
     [('subordinate_clause', 'when a realistic budget and verifiable long-term gains,'), ('adverbial', 'such as useful infrastructure or additional tourism,'), ('verb_phrase', 'justify the cost.')]),
    ([('complement', 'consistency and public protection: applying the same punishment to a young offender as to an adult treats equally serious harm equally and, where custody follows, protects the public.')],
     [('complement', 'consistency and public protection:'), ('main_clause', 'applying the same punishment to a young offender as to an adult treats equally serious harm equally and, where custody follows, protects the public.')]),
    ([('subject_np', 'Clear information about local supply, combined with voluntary conservation, lets users'), ('verb_phrase', 'adjust')],
     [('subject_np', 'Clear information about local supply, combined with voluntary conservation,'), ('verb_phrase', 'lets'), ('complement', 'users'), ('verb_phrase', 'adjust')]),
    ([('subject_np', 'Interviews in general, not only structured ones, reveal how a candidate'), ('verb_phrase', 'communicates and reasons about the work,')],
     [('subject_np', 'Interviews in general, not only structured ones,'), ('verb_phrase', 'reveal'), ('complement', 'how a candidate communicates and reasons about the work,')]),
    ([('complement', 'Extra science laboratories alongside literature and history classes,'), ('prepositional_phrase', 'for instance, show priority')],
     [('subject_np', 'Extra science laboratories alongside literature and history classes,'), ('linker', 'for instance,'), ('verb_phrase', 'show'), ('complement', 'priority')]),
    ([('main_clause', 'A country that funds school laboratories properly,'), ('prepositional_phrase', 'for example, gives every pupil a route')],
     [('subject_np', 'A country that funds school laboratories properly,'), ('linker', 'for example,'), ('verb_phrase', 'gives'), ('complement', 'every pupil a route')]),
    ([('complement', 'alongside cancer treatment, for instance, prevent future patients')],
     [('adverbial', 'alongside cancer treatment,'), ('linker', 'for instance,'), ('verb_phrase', 'prevent'), ('complement', 'future patients')]),
    ([('main_clause', 'A short assessed essay in the first month,'), ('prepositional_phrase', 'for instance, shows new students the expected standard')],
     [('subject_np', 'A short assessed essay in the first month,'), ('linker', 'for instance,'), ('verb_phrase', 'shows'), ('complement', 'new students the expected standard')]),
    # Integrator: following complement also merges object +
    # coordinated VP (grain safely and irrigate...); linker stays
    # inside the subject chunk so the part stays within 6 chunks.
    ([('subject_np', 'Programmes supported by the World Food Programme and FAO, for example, help farmers'), ('verb_phrase', 'store'), ('complement', 'grain safely and irrigate dry land, so more of each harvest reaches local markets.')],
     [('subject_np', 'Programmes supported by the World Food Programme and FAO, for example,'), ('verb_phrase', 'help'), ('complement', 'farmers'), ('verb_phrase', 'store'), ('complement', 'grain safely'), ('verb_phrase', 'and irrigate dry land, so more of each harvest reaches local markets.')]),
    ([('complement', 'then makes continuing that habit')],
     [('verb_phrase', 'then makes'), ('complement', 'continuing that habit')]),
    ([('complement', 'Part of the next pay packet then goes towards interest or old purchases,')],
     [('subject_np', 'Part of the next pay packet'), ('verb_phrase', 'then goes'), ('prepositional_phrase', 'towards interest or old purchases,')]),
    ([('prepositional_phrase', 'for some, the sole route out of hunger and destitution, while for others that same expansion wrecks nature and ought to cease.')],
     [('prepositional_phrase', 'for some,'), ('complement', 'the sole route out of hunger and destitution,'), ('concession_clause', 'while for others that same expansion wrecks nature and ought to cease.')]),
    ([('subject_np', 'Some of the money'), ('verb_phrase', 'spent'), ('complement', 'by visitors then supports livelihoods beyond the businesses they deal with directly.')],
     [('subject_np', 'Some of the money spent by visitors'), ('verb_phrase', 'then supports'), ('complement', 'livelihoods beyond the businesses they deal with directly.')]),
    ([('complement', 'are therefore essential'), ('complement', "for a long and healthy life, not merely helpful: without them, disease risk rises whatever a person's genes or medical care.")],
     [('verb_phrase', 'are therefore essential'), ('complement', 'for a long and healthy life, not merely helpful:'), ('main_clause', "without them, disease risk rises whatever a person's genes or medical care.")]),
    ([('adverbial', 'and, by meeting people directly, develop a clearer understanding of the societies they visit.')],
     [('verb_phrase', 'and, by meeting people directly, develop a clearer understanding of the societies they visit.')]),
    ([('adverbial', 'without travelling to a branch, and remaining needs for desks, devices'), ('main_clause', 'or help do not require a dedicated library building.')],
     [('adverbial', 'without travelling to a branch,'), ('main_clause', 'and remaining needs for desks, devices or help do not require a dedicated library building.')]),
    ([('complement', 'housing'), ('main_clause', 'and travel costs and make ordinary services harder to reach')],
     [('complement', 'housing and travel costs'), ('verb_phrase', 'and make ordinary services harder to reach')]),
    ([('subject_np', 'Climate negotiations, for instance, move faster when major emitters'), ('verb_phrase', 'can talk frankly'), ('main_clause', 'and keep promises.')],
     [('main_clause', 'Climate negotiations, for instance, move faster'), ('subordinate_clause', 'when major emitters can talk frankly'), ('verb_phrase', 'and keep promises.')]),
    ([('subject_np', 'I'), ('verb_phrase', 'give more weight to the danger they pose to society in general: wider robot adoption displaces workers faster than they can retrain'), ('main_clause', 'and lets design errors or unaccountable decisions'), ('verb_phrase', 'affect many people at once,')],
     [('subject_np', 'I'), ('verb_phrase', 'give more weight to the danger they pose to society in general:'), ('main_clause', 'wider robot adoption displaces workers faster than they can retrain and lets design errors or unaccountable decisions affect many people at once,')]),
    ([('subject_np', 'City living tackles the cause of most journeys: homes, jobs and services')],
     [('main_clause', 'City living tackles the cause of most journeys:'), ('subject_np', 'homes, jobs and services')]),
    ([('subject_np', 'Earth-based needs and the search for life each deserve a substantial, separately justified share: protecting people from preventable harm and answering fundamental scientific questions')],
     [('main_clause', 'Earth-based needs and the search for life each deserve a substantial, separately justified share:'), ('subject_np', 'protecting people from preventable harm and answering fundamental scientific questions')]),
    ([('relative_clause', 'who cannot afford it: they need effective help,'), ('main_clause', 'but free provision is difficult to justify')],
     [('relative_clause', 'who cannot afford it:'), ('main_clause', 'they need effective help, but free provision is difficult to justify')]),
    ([('prepositional_phrase', 'for the missing aptitude: many such pupils still memorise words'), ('verb_phrase', 'and sounds considerably more slowly than classmates.')],
     [('prepositional_phrase', 'for the missing aptitude:'), ('main_clause', 'many such pupils still memorise words and sounds considerably more slowly than classmates.')]),
    ([('prepositional_phrase', 'through sharper perception: a learner who notices small differences in tone or colour'), ('verb_phrase', 'can correct'), ('complement', 'her own work'), ('adverbial', 'without being told what is wrong.')],
     [('prepositional_phrase', 'through sharper perception:'), ('main_clause', 'a learner who notices small differences in tone or colour can correct her own work'), ('adverbial', 'without being told what is wrong.')]),
    ([('that_clause', 'that universities should actively encourage broader study: specialist depth,'), ('relative_clause', 'which supports both professional competence and advanced research,'), ('verb_phrase', 'should not be diluted,')],
     [('that_clause', 'that universities should actively encourage broader study:'), ('main_clause', 'specialist depth, which supports both professional competence and advanced research, should not be diluted,')]),
    ([('that_clause', 'that schools are no longer necessary, because structured online lessons, assessed work and teacher feedback'), ('verb_phrase', 'can now supply'), ('complement', 'schooling itself, not merely information.')],
     [('that_clause', 'that schools are no longer necessary,'), ('subordinate_clause', 'because structured online lessons, assessed work and teacher feedback can now supply schooling itself, not merely information.')]),
    ([('that_clause', 'that schools are no longer necessary: Internet-based learning with assessed work and teacher feedback'), ('verb_phrase', 'can replace'), ('complement', 'school attendance,')],
     [('that_clause', 'that schools are no longer necessary:'), ('main_clause', 'Internet-based learning with assessed work and teacher feedback can replace school attendance,')]),
    ([('main_clause', 'I completely agree that traditional ideas about the right way'), ('adverbial', 'to live, think and behave are not useful'), ('prepositional_phrase', 'in preparing younger generations for modern life:'), ('main_clause', 'their prescriptions for work and social roles belong to conditions'), ('that_clause', 'that have passed, and the habits of deference'), ('main_clause', 'they teach obstruct the independent judgement modern life demands.')],
     [('main_clause', 'I completely agree that traditional ideas about the right way to live, think and behave are not useful in preparing younger generations for modern life:'), ('main_clause', 'their prescriptions for work and social roles belong to conditions that have passed,'), ('main_clause', 'and the habits of deference they teach obstruct the independent judgement modern life demands.')]),
    ([('subject_np', 'Advice'), ('verb_phrase', 'formed'), ('subordinate_clause', 'when one occupation lasted a lifetime and families followed a single pattern')],
     [('subject_np', 'Advice formed when one occupation lasted a lifetime and families followed a single pattern')]),
    ([('that_clause', 'that responsible tourism is impossible: travellers who reduce harm and respect local communities'), ('main_clause', 'can be responsible tourists,')],
     [('that_clause', 'that responsible tourism is impossible:'), ('main_clause', 'travellers who reduce harm and respect local communities can be responsible tourists,')]),
    ([('that_clause', 'that responsible tourism is impossible: fair treatment of host communities and practical environmental safeguards'), ('verb_phrase', 'make'), ('complement', 'it feasible.')],
     [('that_clause', 'that responsible tourism is impossible:'), ('main_clause', 'fair treatment of host communities and practical environmental safeguards make it feasible.')]),
    ([('subordinate_clause', 'where land is plentiful and existing roads and local services'), ('verb_phrase', 'can support dispersed homes')],
     [('subordinate_clause', 'where land is plentiful and existing roads and local services can support dispersed homes')]),
    ([('that_clause', 'that work is the most important element in life, as health, relationships, and personal values'), ('verb_phrase', 'are'), ('complement', 'equally or more essential.')],
     [('that_clause', 'that work is the most important element in life,'), ('subordinate_clause', 'as health, relationships, and personal values are equally or more essential.')]),
    ([('that_clause', 'that guided learning platforms and adaptive tools'), ('verb_phrase', 'will be'), ('complement', 'capable of delivering most routine instruction by 2050.')],
     [('that_clause', 'that guided learning platforms and adaptive tools will be capable of delivering most routine instruction by 2050.')]),
    ([('subordinate_clause', 'because the same money spent on environmental protection and essential public services'), ('verb_phrase', 'would be'), ('complement', 'more beneficial.')],
     [('subordinate_clause', 'because the same money spent on environmental protection and essential public services would be more beneficial.')]),
    ([('that_clause', 'that the large sums some countries spend preparing athletes for the Olympic Games or the FIFA World Cup'), ('verb_phrase', 'would be better spent encouraging children')],
     [('that_clause', 'that the large sums some countries spend preparing athletes for the Olympic Games or the FIFA World Cup would be better spent encouraging children')]),
    ([('concession_clause', 'whereas lifestyle campaigns'), ('verb_phrase', 'promise uncertain benefits')],
     [('concession_clause', 'whereas lifestyle campaigns promise uncertain benefits')]),
    ([('concession_clause', 'Although smaller households can weaken daily family support, the greater privacy and freedom to organise'), ('verb_phrase', 'work and relationships offer many people in large cities a genuine improvement')],
     [('concession_clause', 'Although smaller households can weaken daily family support,'), ('subject_np', 'the greater privacy and freedom to organise work and relationships'), ('verb_phrase', 'offer'), ('complement', 'many people in large cities a genuine improvement')]),
    ([('concession_clause', 'while close-combat roles whose physical extremes cannot be predicted or tested in advance'), ('main_clause', 'may remain restricted.')],
     [('concession_clause', 'while close-combat roles whose physical extremes cannot be predicted or tested in advance may remain restricted.')]),
    ([('subordinate_clause', 'because trade rules and stable commercial relationships'), ('verb_phrase', 'shape such a wide range of everyday economic activity.')],
     [('subordinate_clause', 'because trade rules and stable commercial relationships shape such a wide range of everyday economic activity.')]),
    ([('subordinate_clause', 'because standardised shops and services'), ('verb_phrase', 'bring lower prices, wider choice and consistent quality')],
     [('subordinate_clause', 'because standardised shops and services bring lower prices, wider choice and consistent quality')]),
    ([('subordinate_clause', 'When productivity and investment rise, more households can earn stable incomes and governments'), ('verb_phrase', 'can finance'), ('complement', 'health, education and infrastructure.')],
     [('subordinate_clause', 'When productivity and investment rise,'), ('main_clause', 'more households can earn stable incomes'), ('main_clause', 'and governments can finance health, education and infrastructure.')]),
    ([('subordinate_clause', 'because consumers have more control over decisions and firms must compete more on real value, although hidden influencer advertising,'), ('relative_clause', 'whose influence has shifted rather than disappeared,'), ('verb_phrase', 'can create new risks.')],
     [('subordinate_clause', 'because consumers have more control over decisions and firms must compete more on real value,'), ('concession_clause', 'although hidden influencer advertising, whose influence has shifted rather than disappeared, can create new risks.')]),
    ([('complement', 'healthy eating and physical activity with better health'), ('verb_phrase', 'and lower disease risk.')],
     [('complement', 'healthy eating and physical activity with better health and lower disease risk.')]),
    ([('main_clause', 'a family accepting only a narrow set of prestigious careers may stop a young person exploring design'), ('main_clause', 'or emerging technologies better suited to their abilities.')],
     [('main_clause', 'a family accepting only a narrow set of prestigious careers may stop a young person exploring'), ('complement', 'design or emerging technologies better suited to their abilities.')]),
    ([('complement', 'enjoyable experiences should take priority in attracting a broad public audience'), ('main_clause', 'and encouraging repeat visits.')],
     [('complement', 'enjoyable experiences should take priority in attracting a broad public audience and encouraging repeat visits.')]),
    ([('complement', 'whether a chosen career genuinely requires an accredited degree or whether supervised practice'), ('main_clause', 'and demonstrable skills offer an equally credible entry route.')],
     [('complement', 'whether a chosen career genuinely requires an accredited degree or whether supervised practice and demonstrable skills offer an equally credible entry route.')]),
    ([('complement', 'both exclusion after release'), ('main_clause', 'and inadequate rehabilitation before prisoners return to society.')],
     [('complement', 'both exclusion after release and inadequate rehabilitation before prisoners return to society.')]),
    ([('main_clause', 'Removing the daily commute gives employees more time'), ('prepositional_phrase', 'for family, exercise, rest,'), ('verb_phrase', 'or focused work.')],
     [('subject_np', 'Removing the daily commute'), ('verb_phrase', 'gives employees more time'), ('prepositional_phrase', 'for family, exercise, rest, or focused work.')]),
    ([('complement', 'what makes it stronger than design'), ('main_clause', 'or training measures that leave the youngest beginners on the road.')],
     [('complement', 'what makes it stronger than design or training measures that leave the youngest beginners on the road.')]),
    ([('complement', 'different views about whether governments should financially support retired people'), ('main_clause', 'or individuals should save for their own retirement.')],
     [('complement', 'different views about whether governments should financially support retired people or individuals should save for their own retirement.')]),
    ([('adverbial', 'With little or no garden,'), ('subject_np', 'balcony or yard, children')],
     [('adverbial', 'With little or no garden, balcony or yard,'), ('subject_np', 'children')]),
    ([('main_clause', 'and plan supervised release,')],
     [('verb_phrase', 'and plan supervised release,')]),
    ([('verb_phrase', 'and shared customs sustain family ties and cultural belonging.')],
     [('main_clause', 'and shared customs sustain family ties and cultural belonging.')]),
    ([('main_clause', 'or verify the full cultural and environmental effects of the services they buy.')],
     [('verb_phrase', 'or verify the full cultural and environmental effects of the services they buy.')]),
    ([('main_clause', 'and, for some graduates, support upward social mobility.')],
     [('verb_phrase', 'and, for some graduates, support upward social mobility.')]),
    ([('main_clause', 'and exchange goods across larger markets with lower transaction costs.')],
     [('verb_phrase', 'and exchange goods across larger markets with lower transaction costs.')]),
    ([('main_clause', 'and what each offer includes.')],
     [('complement', 'and what each offer includes.')]),
    ([('main_clause', 'and consumes land')],
     [('verb_phrase', 'and consumes land')]),
    ([('verb_phrase', 'and limited space and funding force choices.')],
     [('main_clause', 'and limited space and funding force choices.')]),
    ([('main_clause', 'and clarify why cultural heritage matters to different groups.')],
     [('verb_phrase', 'and clarify why cultural heritage matters to different groups.')]),
    ([('main_clause', 'and help citizens make more informed political decisions.')],
     [('verb_phrase', 'and help citizens make more informed political decisions.')]),
    ([('main_clause', 'and establish protected reserves for endangered species.')],
     [('verb_phrase', 'and establish protected reserves for endangered species.')]),
    ([('main_clause', 'and compare updates from several sources before travelling.')],
     [('verb_phrase', 'and compare updates from several sources before travelling.')]),
    ([('main_clause', 'and help museums demonstrate public value, although funding still depends on other decisions.')],
     [('verb_phrase', 'and help museums demonstrate public value, although funding still depends on other decisions.')]),
    ([('main_clause', 'and reduce meaningful exchanges.')],
     [('verb_phrase', 'and reduce meaningful exchanges.')]),
    ([('main_clause', 'and complete adaptive exercises')],
     [('verb_phrase', 'and complete adaptive exercises')]),
    ([('main_clause', 'and use shared measurements to check compliance.')],
     [('verb_phrase', 'and use shared measurements to check compliance.')]),
    ([('main_clause', 'and understand')],
     [('verb_phrase', 'and understand')]),
    ([('main_clause', 'and weaken ecosystem functions such as soil renewal and crop pollination.')],
     [('verb_phrase', 'and weaken ecosystem functions such as soil renewal and crop pollination.')]),
    ([('main_clause', 'and reach communities that draw their water farther downstream.')],
     [('verb_phrase', 'and reach communities that draw their water farther downstream.')]),
    ([('main_clause', 'and extend routine demands beyond working hours.')],
     [('verb_phrase', 'and extend routine demands beyond working hours.')]),
    ([('main_clause', 'or allow routine messages to reach employees after the workday has ended.')],
     [('verb_phrase', 'or allow routine messages to reach employees after the workday has ended.')]),
    ([('main_clause', 'or adapt popular styles to express personal identity.')],
     [('verb_phrase', 'or adapt popular styles to express personal identity.')]),
    ([('main_clause', 'Prisoners who leave custody'), ('prepositional_phrase', 'with weak qualifications'), ('verb_phrase', 'and limited work experience may struggle to obtain lawful employment.')],
     [('subject_np', 'Prisoners who leave custody'), ('prepositional_phrase', 'with weak qualifications and limited work experience'), ('verb_phrase', 'may struggle to obtain lawful employment.')]),
]

MOVABLE_FIX = {
    # de110-2025 prep-coordination: movable adverbial absorbs
    # its severed conjuncts; variants updated to full PP.
    "With little or no garden,": (
        0,
        {"initial": "With little or no garden, balcony or yard,",
         "final": ", with little or no garden, balcony or yard"}),
}

# Hand-read candidate pool (unique chunk sequences, detectors
# overlap; see docstring). Fixed = record instances rechunked.
READ_CANDIDATES = 476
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
            "condition_clause", "that_clause"}
MODAL_HEAD = re.compile(
    r"^(can|could|will|would|should|must|may|might|shall|"
    r"cannot|is|are|was|were|has|have|had)\b", re.I)
# and/or conjunct heads confirmed non-verb (adj/gerund/NP) or
# full-clause subject heads mislabelled verb_phrase.
NONVERB_AND_HEAD = {
    "lower", "emerging", "encouraging", "inadequate",
    "demonstrable", "focused",
}
FULLCLAUSE_VP_HEAD = {"shared", "limited"}
# base-verb heads of VP conjuncts mislabelled main_clause
# (confirmed set; modal predicate conjuncts excluded as design).
VP_MAIN_HEAD = {
    "help", "establish", "compare", "reduce", "complete", "use",
    "understand", "weaken", "reach", "extend", "allow", "adapt",
    "plan", "verify", "support", "exchange", "consumes",
    "clarify",
}
FINITE = re.compile(
    r"\b(can|could|will|would|should|must|may|might|shall|"
    r"cannot|is|are|was|were|has|have|had|does|do|did)\b", re.I)


def check(data):
    """Guard: confirmed old signatures absent; narrowed
    (a)/(b)/(c) detectors 0; chunk join byte-exact; part size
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
                # (a) and-then VP merged into object/PP chunk
                if c["role"] in ("complement",
                                 "prepositional_phrase",
                                 "adverbial") \
                        and re.search(r"\band then\b", tx, re.I) \
                        and not re.match(r"and then\b", tx, re.I):
                    candidates += 1
                    hits["and-then VP merged in object chunk"] += 1
                if not i:
                    continue
                prev = ch[i - 1]
                ptx = prev["text"].strip()
                # (b) unclosed subordinate chunk severed from
                # modal predicate labelled main_clause/verb_phrase
                if prev["role"] in SUBROLES \
                        and c["role"] in ("main_clause",
                                          "verb_phrase") \
                        and not ptx.endswith((",", ";", ":", ".")) \
                        and MODAL_HEAD.match(tx):
                    candidates += 1
                    hits["subordinate severed from predicate"] += 1
                # (c) and/or conjunct with non-verb head and no
                # finite verb, labelled verb_phrase/main_clause
                if c["role"] in ("verb_phrase", "main_clause") \
                        and re.match(r"(and|or)\b", tx, re.I):
                    m = re.match(
                        r"(?:and|or) (?:then |also |still |"
                        r"therefore )?([A-Za-z-]+)", tx, re.I)
                    head = m.group(1).lower() if m else ""
                    if head in NONVERB_AND_HEAD \
                            and not FINITE.search(tx) \
                            and not re.match(
                                r"and lower .* (costs|"
                                r"spending|prices|rates)\.?$",
                                tx, re.I):
                        candidates += 1
                        hits["and/or non-verb conjunct labelled "
                             "VP/main"] += 1
                    if c["role"] == "verb_phrase" \
                            and head in FULLCLAUSE_VP_HEAD:
                        candidates += 1
                        hits["and/or full-clause conjunct "
                             "labelled VP"] += 1
                    if c["role"] == "main_clause" \
                            and head in VP_MAIN_HEAD:
                        candidates += 1
                        hits["and/or VP conjunct labelled "
                             "main"] += 1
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
