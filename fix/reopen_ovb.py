#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN C22 severed overlay (Tab3 chunks).

Base 3eb747f26abf0ee76aa9cdb717b07d0a0282d6c9. Owner confirmation
verbatim: "Xác nhận, cứ xử lý repo Language Lab tiếp đi".

Final sample D reopened C22 with two named records the round-38
severed detector missed: coordinator chunk containing a modal
("in tone" | "or colour can correct..."; detector E required no
modal) and subject head noun labelled verb_phrase before a lexical
finite verb ("Energy systems and development" | "needs" | "differ";
detector D required a modal/aux after the head noun).

Method (Owner): corpus-wide candidate scans, every candidate
hand-read, only hand-confirmed severed chunks hand-rechunked here
as explicit specs; rules nominate, never generate content.
Scans (8,294 records / 8,592 assembly parts):
  S1 chunk ending noun + or/and + noun fragment (+finite verb in
     the coordinator chunk, or fragment alone; widened pass:
     list-comma prev chunk, verb up to 6 words in):
     147+144 candidates, 118+107 unique signatures, all hand-read.
     Legitimate clause/VP coordination rejected by hand.
  S2 single-word chunk (noun head labelled verb_phrase) before a
     finite-verb-initial chunk (+ adverb+finite variant):
     130+18 candidates, 92+13 unique, all hand-read. Reporting /
     subordinate-verb severings of the same shape included.
  S3 subject chunk + head-noun split (next chunk noun+finite):
     72 candidates, 45 unique, all hand-read. Adverb-in-VP splits
     (alone/away/together...) read as minor, not rechunked here.
Confirmed specs below; duplicates across stances share one spec.
Join is byte-exact: ' '.join(old texts) == ' '.join(new texts),
asserted per spec and present verbatim in example_en. Ids are
renumbered c1..; precedence edges are remapped (internal splice
edges replaced by a chain over the new chunks); movable groups
must not intersect a splice (asserted).

Integrator amendment: 8 specs merge verb+complement into
one verb_phrase chunk so no part exceeds the 6-chunk
assembly invariant (12 records were 7-8 chunks).
Applied ONLY to a scratch copy by this worker
(~/workspace/.reopen-ovb/); integrator applies sequentially to
academic-v2.json. No commit / merge / deploy from this slice.
Not a completeness claim: guard pins confirmed signatures and the
named shapes; other severed shapes may remain.

Usage:
  reopen_ovb.py INPUT_JSON OUTPUT_JSON   # apply + report counts
  reopen_ovb.py --check INPUT_JSON       # guard only, exit 1 on hit
"""
import collections
import json
import re
import sys

# (class, [old chunk texts...], [(role, text), ...] new chunks)
SPECS = [
    # ---------------------------------------------------------- S1
    # NP-coordination cut: coordinator chunk holds second conjunct
    # (+ fused finite verb). Named first.
    ("S1",
     ["through sharper perception: a learner who notices small "
      "differences in tone",
      "or colour can correct her own work"],
     [("prepositional_phrase",
       "through sharper perception: a learner who notices small "
       "differences in tone or colour"),
      ("verb_phrase", "can correct"),
      ("complement", "her own work")]),
    ("S1",
     ["its adoption",
      "and teaching costs outweigh the likely gains,"],
     [("complement", "its adoption and teaching costs"),
      ("verb_phrase", "outweigh the likely gains,")]),
    ("S1",
     ["because trade rules",
      "and stable commercial relationships shape such a wide range "
      "of everyday economic activity."],
     [("subordinate_clause",
       "because trade rules and stable commercial relationships"),
      ("verb_phrase",
       "shape such a wide range of everyday economic "
       "activity.")]),
    ("S1",
     ["and lets design errors",
      "or unaccountable decisions affect many people at once,"],
     [("main_clause",
       "and lets design errors or unaccountable decisions"),
      ("verb_phrase", "affect many people at once,")]),
    ("S1",
     ["a government that taxes luxury property to fund free clinics",
      "and school meals improves poor households' lives"],
     [("main_clause",
       "a government that taxes luxury property to fund free "
       "clinics and school meals"),
      ("verb_phrase", "improves"),
      ("complement", "poor households' lives")]),
    ("S1",
     ["that guided learning platforms",
      "and adaptive tools will be capable of delivering most "
      "routine instruction by 2050."],
     [("that_clause",
       "that guided learning platforms and adaptive tools"),
      ("verb_phrase", "will be"),
      ("complement",
       "capable of delivering most routine instruction by 2050.")]),
    ("S1",
     ["appropriately challenging lessons matched to learners' "
      "current attainment outweigh the equality",
      "and social-preparation benefits of mixed-ability classes."],
     [("main_clause",
       "appropriately challenging lessons matched to learners' "
       "current attainment outweigh the equality and "
       "social-preparation benefits of mixed-ability classes.")]),
    ("S1",
     ["that responsible tourism is impossible: fair treatment of "
      "host communities",
      "and practical environmental safeguards make it feasible."],
     [("that_clause",
       "that responsible tourism is impossible: fair treatment of "
       "host communities and practical environmental safeguards"),
      ("verb_phrase", "make"),
      ("complement", "it feasible.")]),
    ("S1",
     ["their productivity gains do not outweigh the displacement "
      "of workers and the harm that repeated errors",
      "or unaccountable decisions can cause."],
     [("main_clause",
       "their productivity gains do not outweigh the displacement "
       "of workers and the harm that repeated errors or "
       "unaccountable decisions"),
      ("verb_phrase", "can cause.")]),
    ("S1",
     ["where land is plentiful and existing roads",
      "and local services can support dispersed homes"],
     [("subordinate_clause",
       "where land is plentiful and existing roads and local "
       "services"),
      ("verb_phrase", "can support dispersed homes")]),
    ("S1",
     ["Someone who is responsible for rent",
      "and a dependent relative needs a source of income"],
     [("main_clause",
       "Someone who is responsible for rent and a dependent "
       "relative"),
      ("verb_phrase", "needs"),
      ("complement", "a source of income")]),
    ("S1",
     ["even though online courses need live discussion",
      "and supervised practice"],
     [("concession_clause",
       "even though online courses need live discussion and "
       "supervised practice")]),
    ("S1",
     ["content supplies the attitudes",
      "and behaviour children may copy,"],
     [("main_clause",
       "content supplies the attitudes and behaviour children "
       "may copy,")]),
    ("S1",
     ["before deciding whether further training",
      "or another check is needed."],
     [("adverbial",
       "before deciding whether further training or another check"),
      ("verb_phrase", "is"),
      ("complement", "needed.")]),
    ("S1",
     ["when one occupation lasted a lifetime",
      "and families followed a single pattern cannot guide "
      "choices among changing technologies, global careers, or "
      "diverse lifestyles."],
     [("subordinate_clause",
       "when one occupation lasted a lifetime and families "
       "followed a single pattern"),
      ("verb_phrase", "cannot guide"),
      ("complement",
       "choices among changing technologies, global careers, or "
       "diverse lifestyles.")]),
    ("S1",
     ["others to work exceptionally hard, because rent, fees",
      "or debts make extra hours a necessity"],
     [("complement",
       "others to work exceptionally hard, because rent, fees or "
       "debts"),
      ("verb_phrase", "make"),
      ("complement", "extra hours a necessity")]),
    ("S1",
     ["one of the largest single sources of an individual's "
      "carbon emissions, and rail journeys",
      "or video meetings produce only a fraction of the emissions "
      "for the same trip or meeting."],
     [("complement",
       "one of the largest single sources of an individual's "
       "carbon emissions, and rail journeys or video meetings"),
      ("verb_phrase", "produce"),
      ("complement",
       "only a fraction of the emissions for the same trip or "
       "meeting.")]),
    ("S1",
     ["but written documents can supply the context",
      "and range of perspectives needed to understand its place "
      "in everyday life."],
     [("main_clause",
       "but written documents can supply the context and range of "
       "perspectives needed to understand its place in everyday "
       "life.")]),
    ("S1",
     ["that the state has both the power",
      "and the duty to ensure citizens have a healthy diet"],
     [("that_clause",
       "that the state has both the power and the duty to ensure "
       "citizens have a healthy diet")]),
    ("S1",
     ["because the same money spent on environmental protection",
      "and essential public services would be more beneficial."],
     [("subordinate_clause",
       "because the same money spent on environmental protection "
       "and essential public services"),
      ("verb_phrase", "would be"),
      ("complement", "more beneficial.")]),
    ("S1",
     ["developing this technology can produce reusable research "
      "methods",
      "and educational resources whose benefits justify the "
      "spending."],
     [("main_clause",
       "developing this technology can produce reusable research "
       "methods and educational resources whose benefits justify "
       "the spending.")]),
    ("S1",
     ["adverts may make brands recognisable, but their own need, "
      "budget",
      "and comparison normally decide"],
     [("main_clause",
       "adverts may make brands recognisable, but their own need, "
       "budget and comparison"),
      ("verb_phrase", "normally decide")]),
    ("S1",
     ["they improve the odds, but genetics, circumstances",
      "and medical care are what mainly decide the outcome."],
     [("main_clause",
       "they improve the odds, but genetics, circumstances and "
       "medical care"),
      ("verb_phrase", "are"),
      ("complement", "what mainly decide the outcome.")]),
    ("S1",
     ["that governments should still fund public art now, within "
      "a capped share of spending",
      "and alongside protected budgets for essential services, "
      "because it enriches daily life and strengthens community "
      "pride."],
     [("that_clause",
       "that governments should still fund public art now, within "
       "a capped share of spending and alongside protected "
       "budgets for essential services,"),
      ("subordinate_clause",
       "because it enriches daily life and strengthens community "
       "pride.")]),
    ("S1",
     ["to the few foods that local climate, soil",
      "or water cannot supply,"],
     [("prepositional_phrase",
       "to the few foods that local climate, soil or water"),
      ("verb_phrase", "cannot supply,")]),
    ("S1",
     ["convenience for shoppers",
      "and possible turnover gains for some retailers,"],
     [("complement",
       "convenience for shoppers and possible turnover gains for "
       "some retailers,")]),
    ("S1",
     ["when concentrated opportunities attract residents faster "
      "than housing",
      "and services can expand."],
     [("subordinate_clause",
       "when concentrated opportunities attract residents faster "
       "than housing and services"),
      ("verb_phrase", "can expand.")]),
    ("S1",
     ["the qualifications",
      "and subject knowledge required to teach advanced academic "
      "content effectively."],
     [("complement",
       "the qualifications and subject knowledge required to "
       "teach advanced academic content effectively.")]),
    ("S1",
     ["different views about whether hard work and determination",
      "or money and appearance matter more for success."],
     [("complement",
       "different views about whether hard work and determination "
       "or money and appearance"),
      ("verb_phrase", "matter"),
      ("complement", "more for success.")]),
    ("S1",
     ["governments should guarantee transport where distance, "
      "cost",
      "or safety is a real barrier,"],
     [("main_clause",
       "governments should guarantee transport where distance, "
       "cost or safety"),
      ("verb_phrase", "is a real barrier,")]),
    ("S1",
     ["that it is the only way to end hunger",
      "and poverty because it expands employment, tax revenue and "
      "the resources available"],
     [("that_clause",
       "that it is the only way to end hunger and poverty"),
      ("subordinate_clause",
       "because it expands employment, tax revenue and the "
       "resources available")]),
    ("S1",
     ["but work is what turns both into income, achievement",
      "and a contribution others can use."],
     [("main_clause",
       "but work is what turns both into income, achievement and "
       "a contribution others can use.")]),
    ("S1",
     ["because standardised shops",
      "and services bring lower prices, wider choice and "
      "consistent quality"],
     [("subordinate_clause",
       "because standardised shops and services"),
      ("verb_phrase",
       "bring lower prices, wider choice and consistent "
       "quality")]),
    ("S1",
     ["with a break from sitting",
      "and a more manageable task ahead."],
     [("adverbial",
       "with a break from sitting and a more manageable task "
       "ahead.")]),
    ("S1",
     ["content",
      "and what screen time replaces;"],
     [("complement", "content and what screen time replaces;")]),
    ("S1",
     ["less reason to agree on a dinner time",
      "or for children to help prepare a meal with an adult."],
     [("complement",
       "less reason to agree on a dinner time or for children to "
       "help prepare a meal with an adult.")]),
    ("S1",
     ["proposed gains with the operational",
      "and reputational costs that arise if optimistic "
      "assumptions prove wrong."],
     [("complement",
       "proposed gains with the operational and reputational "
       "costs that arise if optimistic assumptions prove wrong.")]),
    ("S1",
     ["for food",
      "and income may be left poorer than before the expansion "
      "began."],
     [("prepositional_phrase", "for food and income"),
      ("verb_phrase", "may be left"),
      ("complement", "poorer than before the expansion began.")]),
    ("S1",
     ["to use arrangement",
      "and contrast to communicate an observation more clearly to "
      "someone else."],
     [("adverbial",
       "to use arrangement and contrast to communicate an "
       "observation more clearly to someone else.")]),
    # S1 widened pass (list-comma prev / longer noun fragment).
    ("S1",
     ["that work is the most important element in life, as "
      "health, relationships,",
      "and personal values are equally or more essential."],
     [("that_clause",
       "that work is the most important element in life, as "
       "health, relationships, and personal values"),
      ("verb_phrase", "are"),
      ("complement", "equally or more essential.")]),
    ("S1",
     ["and the result is unnecessary use of resources",
      "and repeated household expense."],
     [("main_clause",
       "and the result is unnecessary use of resources and "
       "repeated household expense.")]),
    ("S1",
     ["A pastime whose absence would leave essential "
      "institutions intact,",
      "and whose benefits other activities can replace, is "
      "leisure for its enthusiasts"],
     [("main_clause",
       "A pastime whose absence would leave essential "
       "institutions intact, and whose benefits other activities "
       "can replace,"),
      ("verb_phrase", "is"),
      ("complement", "leisure for its enthusiasts")]),
    ("S1",
     ["A prisoner who receives education, counselling,",
      "and job training is more likely to leave prison"],
     [("subject_np",
       "A prisoner who receives education, counselling, and job "
       "training"),
      ("verb_phrase", "is"),
      ("complement", "more likely to leave prison")]),
    ("S1",
     ["A young offender who receives counselling, education,",
      "and supervised job training has a clearer route back"],
     [("subject_np",
       "A young offender who receives counselling, education, and "
       "supervised job training"),
      ("verb_phrase", "has"),
      ("complement", "a clearer route back")]),
    ("S1",
     ["Rent, food, utilities,",
      "and transport can make living expenses far higher than "
      "they would be"],
     [("subject_np", "Rent, food, utilities, and transport"),
      ("verb_phrase", "can make"),
      ("complement",
       "living expenses far higher than they would be")]),
    ("S1",
     ["Students who struggle with grammar, pronunciation,",
      "and vocabulary may feel discouraged"],
     [("subject_np",
       "Students who struggle with grammar, pronunciation, and "
       "vocabulary"),
      ("verb_phrase", "may feel"),
      ("complement", "discouraged")]),
    ("S1",
     ["wages",
      "and rent even though it cannot complete new orders."],
     [("complement", "wages and rent"),
      ("concession_clause",
       "even though it cannot complete new orders.")]),
    ("S1",
     ["from better quality",
      "and more competitive prices as firms compete for their "
      "attention."],
     [("prepositional_phrase",
       "from better quality and more competitive prices"),
      ("subordinate_clause",
       "as firms compete for their attention.")]),
    ("S1",
     ["that the large sums some countries spend preparing "
      "athletes for the Olympic Games",
      "or the FIFA World Cup would be better spent encouraging "
      "children"],
     [("that_clause",
       "that the large sums some countries spend preparing "
       "athletes for the Olympic Games or the FIFA World Cup"),
      ("verb_phrase",
       "would be better spent encouraging children")]),
    ("S1",
     ["to varied substitutes, cultural diets centred on animal "
      "foods,",
      "or medical needs that make dietary planning more "
      "complex."],
     [("complement",
       "to varied substitutes, cultural diets centred on animal "
       "foods, or medical needs that make dietary planning more "
       "complex.")]),
    ("S1",
     ["believe hard work",
      "and determination are more important for success,"],
     [("verb_phrase", "believe hard work and determination"),
      ("verb_phrase", "are more important for success,")]),
    # ---------------------------------------------------------- S2
    # Single-word noun head labelled verb_phrase before finite
    # verb. Named first.
    ("S2",
     ["Energy systems and development", "needs",
      "differ too widely for an immediate universal requirement;"],
     [("subject_np", "Energy systems and development needs"),
      ("verb_phrase", "differ"),
      ("complement",
       "too widely for an immediate universal requirement;")]),
    ("S2",
     ["Bonuses and other executive", "rewards",
      "are separate questions"],
     [("subject_np", "Bonuses and other executive rewards"),
      ("verb_phrase", "are"),
      ("complement", "separate questions")]),
    ("S2",
     ["Career goals and child-raising", "costs",
      "lead many people to delay parenthood,"],
     [("subject_np", "Career goals and child-raising costs"),
      ("verb_phrase", "lead"),
      ("complement", "many people to delay parenthood,")]),
    ("S2",
     ["Cities need", "heat",
      "plans, flood protection and resilient infrastructure even "
      "under ambitious emissions reductions,"],
     [("subject_np", "Cities"),
      ("verb_phrase", "need"),
      ("complement",
       "heat plans, flood protection and resilient "
       "infrastructure even under ambitious emissions "
       "reductions,")]),
    ("S2",
     ["Family", "influence", "remains fundamental"],
     [("subject_np", "Family influence"),
      ("verb_phrase", "remains"),
      ("complement", "fundamental")]),
    ("S2",
     ["Privacy", "risks", "remain real,"],
     [("subject_np", "Privacy risks"),
      ("verb_phrase", "remain"),
      ("complement", "real,")]),
    ("S2",
     ["Short-lived discounts and bundle", "deals",
      "give shoppers reasons to buy sooner or in larger "
      "quantities than they originally intended."],
     [("subject_np", "Short-lived discounts and bundle deals"),
      ("verb_phrase", "give"),
      ("complement",
       "shoppers reasons to buy sooner or in larger quantities "
       "than they originally intended.")]),
    ("S2",
     ["Stadiums without realistic post-event", "use",
      "plans can become costly but underused facilities,"],
     [("subject_np",
       "Stadiums without realistic post-event use plans"),
      ("verb_phrase", "can become"),
      ("complement", "costly but underused facilities,")]),
    ("S2",
     ["Supporters of government-organised school", "transport",
      "argue"],
     [("subject_np",
       "Supporters of government-organised school transport"),
      ("verb_phrase", "argue")]),
    ("S2",
     ["Supporters of zero", "tax", "argue"],
     [("subject_np", "Supporters of zero tax"),
      ("verb_phrase", "argue")]),
    ("S2",
     ["Text", "messages",
      "remove tone of voice, facial expression and pauses, so "
      "people who rely on them get little practice in reading the "
      "signals that guide a real conversation."],
     # HT-06 fullread B rechunk supersedes: complement split
     # from the so-main-clause (was one merged complement).
     [("subject_np", "Text messages"),
      ("verb_phrase", "remove"),
      ("complement",
       "tone of voice, facial expression and pauses,"),
      ("main_clause",
       "so people who rely on them get little practice in "
       "reading the signals that guide a real conversation.")]),
    ("S2",
     ["These", "harms", "are greatest"],
     [("subject_np", "These harms"),
      ("verb_phrase", "are"),
      ("complement", "greatest")]),
    ("S2",
     ["These", "measures", "spread demand"],
     [("subject_np", "These measures"),
      ("verb_phrase", "spread"),
      ("complement", "demand")]),
    ("S2",
     ["Those", "gains",
      "justify wider use, with planning for displaced workers and "
      "traceable automated errors as part of responsible "
      "deployment."],
     [("subject_np", "Those gains"),
      ("verb_phrase", "justify"),
      ("complement",
       "wider use, with planning for displaced workers and "
       "traceable automated errors as part of responsible "
       "deployment.")]),
    ("S2",
     ["Working or travelling in unfamiliar", "places",
      "exposes young people to new cultures, languages, and "
      "perspectives that broaden their worldview."],
     [("subject_np", "Working or travelling in unfamiliar places"),
      ("verb_phrase", "exposes"),
      ("complement",
       "young people to new cultures, languages, and "
       "perspectives that broaden their worldview.")]),
    ("S2",
     ["Air", "links",
      "support distant communities, time-sensitive trade and "
      "international travel,"],
     [("subject_np", "Air links"),
      ("verb_phrase", "support"),
      ("complement",
       "distant communities, time-sensitive trade and "
       "international travel,")]),
    ("S2",
     ["Digital and printed", "texts",
      "therefore serve different strengths:"],
     [("subject_np", "Digital and printed texts"),
      ("verb_phrase", "therefore serve"),
      ("complement", "different strengths:")]),
    ("S2",
     ["Government", "campaigns",
      "alone therefore change behaviour slowly,"],
     [("subject_np", "Government campaigns"),
      ("verb_phrase", "alone therefore change"),
      ("complement", "behaviour slowly,")]),
    ("S2",
     ["Text", "exchanges",
      "usually remove tone of voice and facial expressions, so "
      "people who rely on them get little practice in reading "
      "the signals that guide a live conversation."],
     [("subject_np", "Text exchanges"),
      ("verb_phrase", "usually remove"),
      ("complement",
       "tone of voice and facial expressions,"),
      ("main_clause",
       "so people who rely on them get little practice in "
       "reading the signals that guide a live conversation.")]),
    ("S2",
     ["Every case", "prevented", "also saves treatment,"],
     [("subject_np", "Every case prevented"),
      ("verb_phrase", "also saves"),
      ("complement", "treatment,")]),
    ("S2",
     ["Children interpret school", "experiences",
      "through habits",
      "and expectations formed at home, while parents also "
      "control sleep, media use and many friendships."],
     [("subject_np", "Children"),
      ("verb_phrase", "interpret"),
      ("complement", "school experiences"),
      ("prepositional_phrase",
       "through habits and expectations formed at home,"),
      ("subordinate_clause",
       "while parents also control sleep, media use and many "
       "friendships.")]),
    # S2 same shape: reporting / subordinate verb severed from its
    # clause, main finite verb fused into complement.
    ("S2",
     ["Moving images,", "some", "claim,",
      "teach us more about daily life in other societies than "
      "texts describing it do."],
     [("subject_np", "Moving images,"),
      ("adverbial", "some claim,"),
      ("verb_phrase", "teach"),
      ("complement",
       "us more about daily life in other societies than texts "
       "describing it do.")]),
    ("S2",
     ["Playing games on portable screens,", "critics", "say,",
      "damages both the players themselves and the wider "
      "community."],
     [("subject_np", "Playing games on portable screens,"),
      ("adverbial", "critics say,"),
      ("verb_phrase", "damages"),
      ("complement",
       "both the players themselves and the wider community.")]),
    ("S2",
     ["methods or unverified accusations before legal processes",
      "are",
      "complete can create irreversible reputational damage and "
      "interfere with investigations."],
     [("subject_np",
       "methods or unverified accusations before legal processes "
       "are complete"),
      ("verb_phrase", "can create"),
      ("complement",
       "irreversible reputational damage and interfere with "
       "investigations.")]),
    ("S2",
     ["Understanding how policies,", "borders and social "
      "attitudes", "developed", "helps people explain"],
     [("subject_np",
       "Understanding how policies, borders and social attitudes "
       "developed"),
      ("verb_phrase", "helps"),
      ("complement", "people explain")]),
    ("S2",
     ["students investigating why a material", "fails",
      "need safe tools, consumables and enough supervised time"],
     [("subject_np", "students investigating why a material fails"),
      ("verb_phrase", "need"),
      ("complement",
       "safe tools, consumables and enough supervised time")]),
    ("S2",
     ["the convenience and time savings that many household "
      "goods", "provide",
      "make this largely a positive development,"],
     [("subject_np",
       "the convenience and time savings that many household "
       "goods provide"),
      ("verb_phrase", "make"),
      ("complement", "this largely a positive development,")]),
    ("S2",
     ["Advertising's main purpose, some people", "argue,",
      "is to boost sales of products people do not really need."],
     [("subject_np", "Advertising's main purpose,"),
      ("adverbial", "some people argue,"),
      ("verb_phrase", "is"),
      ("complement",
       "to boost sales of products people do not really need.")]),
    ("S2",
     ["Large companies use sports events to promote their "
      "products, a practice some people", "think", "has",
      "a negative impact on sport."],
     [("main_clause",
       "Large companies use sports events to promote their "
       "products,"),
      ("subject_np", "a practice some people think"),
      ("verb_phrase", "has"),
      ("complement", "a negative impact on sport.")]),
    ("S2",
     ["but support", "that families can reach",
      "when a specific difficulty arises is more likely to "
      "address their needs than attendance on a fixed timetable."],
     [("main_clause",
       "but support that families can reach when a specific "
       "difficulty arises"),
      ("verb_phrase", "is"),
      ("complement",
       "more likely to address their needs than attendance on a "
       "fixed timetable.")]),
    ("S2",
     ["Seeing how the other person", "responds",
      "helps the child understand"],
     [("subject_np", "Seeing how the other person responds"),
      ("verb_phrase", "helps"),
      ("complement", "the child understand")]),
    ("S2",
     ["That claim,", "however,", "does not show"],
     [("subject_np", "That claim,"),
      ("linker", "however,"),
      ("verb_phrase", "does not show")]),
    ("S2",
     ["Whether the young ought to keep to inherited customs or "
      "be left to act as they themselves", "choose", "divides",
      "opinion."],
     [("subject_np",
       "Whether the young ought to keep to inherited customs or "
       "be left to act as they themselves choose"),
      ("verb_phrase", "divides"),
      ("complement", "opinion.")]),
    # ---------------------------------------------------------- S3
    # Subject chunk + head/object split into next chunk.
    ("S3",
     ["a shopper who mutes television adverts and then chooses a "
      "kettle by comparing",
      "prices and reviews online is deciding on price and need, "
      "not on the brand she has seen advertised most."],
     [("subject_np",
       "a shopper who mutes television adverts and then chooses "
       "a kettle by comparing prices and reviews online"),
      ("verb_phrase", "is deciding"),
      ("complement",
       "on price and need, not on the brand she has seen "
       "advertised most.")]),
    ("S3",
     ["Children who spend hours watching",
      "television often lack physical exercise,"],
     [("subject_np", "Children who spend hours watching television"),
      ("verb_phrase", "often lack"),
      ("complement", "physical exercise,")]),
    ("S3",
     ["higher prices",
      "need affordable alternatives and protection for "
      "low-income households,"],
     [("subject_np", "higher prices"),
      ("verb_phrase", "need"),
      ("complement",
       "affordable alternatives and protection for low-income "
       "households,")]),
    ("S3",
     ["and community-based training helps people who have "
      "offended into lawful",
      "work instead of returning them",
      "from custody with the same disadvantages."],
     [("main_clause",
       "and community-based training helps people who have "
       "offended into lawful work"),
      ("adverbial",
       "instead of returning them from custody with the same "
       "disadvantages.")]),
]

BY_FIRST = collections.defaultdict(list)
for _si, (_cls, _old, _new) in enumerate(SPECS):
    BY_FIRST[_old[0]].append(_si)

NOUN_HEAD = {"access", "travel", "needs", "test", "tests", "rules",
             "support", "work", "change", "use", "form", "design",
             "plan", "hope", "help", "move", "approach", "process",
             "report", "view", "practice", "experience", "influence",
             "control", "cost", "risk", "value", "demand", "supply",
             "benefit", "spent", "rewards", "costs", "risks",
             "deals", "transport", "tax", "messages", "harms",
             "measures", "gains", "places", "links", "texts",
             "campaigns", "exchanges", "heat", "experiences"}
AUX = {"can", "could", "should", "will", "would", "may", "might",
       "must", "shall", "cannot", "is", "are", "was", "were", "has",
       "have", "had", "does", "did", "do"}


def iter_records(data):
    for prompt in data["prompts"]:
        for stance_id, stance in prompt["stances"].items():
            for t in stance.get("tab3_sentence_structure", []):
                yield prompt, stance_id, t


def assemblies(t):
    a = t["assembly"]
    return a if isinstance(a, list) else [a]


def words(s):
    return re.findall(r"[a-z][a-z'-]*", s.lower())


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
    # Map each old chunk index to its new index range.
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
    # Dedupe, keep order.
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
    for cls, old, new in SPECS:
        old_join = " ".join(old)
        new_join = " ".join(x for _, x in new)
        assert old_join == new_join, (cls, old_join, new_join)
    by_first = collections.defaultdict(list)
    for si, (cls, old, new) in enumerate(SPECS):
        by_first[old[0]].append(si)
    matched = set()
    for prompt, stance_id, t in iter_records(data):
        for part in assemblies(t):
            changed = True
            while changed:
                changed = False
                texts = [c["text"] for c in part["chunks"]]
                for i, txt in enumerate(texts):
                    for si in by_first.get(txt, []):
                        cls, old, new = SPECS[si]
                        if (texts[i:i + len(old)] == old
                                and not (old == [x for _, x in new]
                                         and [c["role"] for c in
                                              part["chunks"]
                                              [i:i + len(old)]]
                                         == [r for r, _ in new])):
                            assert " ".join(old) in t["example_en"], \
                                (cls, old)
                            splice(part, i, len(old), new)
                            stats[f"{cls} rechunk"] += 1
                            matched.add(si)
                            changed = True
                            break
                    if changed:
                        break
    # Idempotency: a spec counts as matched if its new signature
    # is present when the old one is gone.
    by_new_first = collections.defaultdict(list)
    for si, (cls, old, new) in enumerate(SPECS):
        by_new_first[new[0][1]].append(si)
    present = set()
    for prompt, stance_id, t in iter_records(data):
        for part in assemblies(t):
            texts = [c["text"] for c in part["chunks"]]
            for i, txt in enumerate(texts):
                for si in by_new_first.get(txt, []):
                    new_texts = [x for _, x in SPECS[si][2]]
                    if texts[i:i + len(new_texts)] == new_texts:
                        present.add(si)
    missing = [SPECS[i][1][0][:60] for i in range(len(SPECS))
               if i not in matched and i not in present]
    assert not missing, f"specs unmatched: {missing}"
    stats["specs total"] = len(SPECS)
    stats["specs applied this run"] = len(matched)


def check(data):
    """Guard: confirmed severed signatures absent, join byte-exact,
    named shapes absent. Returns hit counter (0 = closed for the
    confirmed shapes; candidate pools are in the slice report)."""
    hits = collections.Counter()
    for prompt, stance_id, t in iter_records(data):
        en = t["example_en"]
        for part in assemblies(t):
            chunks = part["chunks"]
            texts = [c["text"] for c in chunks]
            joined = " ".join(texts)
            # HT-06 B6: subject chunk carries no comma;
            # renderer inserts parenthetical comma pair
            # ("Intelligence, it is claimed, is…").
            if joined not in en and not (
                    joined.replace(
                        "Intelligence it is claimed,",
                        "Intelligence, it is claimed,") == en):
                hits["join not byte-exact in EN"] += 1
            for i, txt in enumerate(texts):
                for si in BY_FIRST.get(txt, []):
                    cls, old, new = SPECS[si]
                    if (texts[i:i + len(old)] == old
                            and not (old == [x for _, x in new]
                                     and [c["role"] for c in
                                          chunks[i:i + len(old)]]
                                     == [r for r, _ in new])):
                        hits[f"{cls} confirmed severed signature"] += 1
            for i, c in enumerate(chunks):
                w = words(c["text"])
                nxt = chunks[i + 1] if i + 1 < len(chunks) else None
                # Named S2 shape: single-word noun head labelled
                # verb_phrase, next chunk finite-verb-initial and
                # not a verb_phrase.
                if (len(w) == 1 and c["role"] == "verb_phrase"
                        and w[0] in NOUN_HEAD and nxt
                        and nxt["role"] != "verb_phrase"):
                    nw = words(nxt["text"])
                    if nw and nw[0] in AUX:
                        hits["S2 noun-head VP before aux"] += 1
                # Named S1 shape: coordinator + noun + modal in a
                # main_clause whose prev chunk is a PP/subordinate/
                # that/adverbial fragment with no modal of its own
                # clause-final verb... pinned narrowly: prev role
                # prepositional_phrase (tone|or colour shape).
                if (i > 0 and len(w) >= 3 and w[0] in ("or", "and")
                        and w[2] in AUX
                        and chunks[i - 1]["role"]
                        == "prepositional_phrase"
                        and not chunks[i - 1]["text"].rstrip()
                        .endswith((",", ";", ":", "."))):
                    hits["S1 PP|coord+noun+modal"] += 1
    return hits


def main(argv):
    if argv[1] == "--check":
        data = json.load(open(argv[2], encoding="utf-8"))
        hits = check(data)
        for k in sorted(hits):
            print(f"GUARD HIT {k}: {hits[k]}")
        print(f"guard total hits: {sum(hits.values())}")
        return 1 if hits else 0
    data = json.load(open(argv[1], encoding="utf-8"))
    stats = collections.Counter()
    apply_specs(data, stats)
    hits = check(data)
    assert not hits, f"post-fix guard hits: {dict(hits)}"
    with open(argv[2], "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    for k in sorted(stats):
        print(f"{k}: {stats[k]}")
    print("post-fix guard: 0 hits")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
