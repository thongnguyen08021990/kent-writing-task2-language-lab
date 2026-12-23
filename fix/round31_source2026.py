#!/usr/bin/env python3
"""Round-31 SOURCE-2026 + handwriting fixes (Owner confirmed
2026-12-21).

Owns ONLY 2026.json + handwriting.json (+ this script).  No overlay
(academic-v2.json), JS, check.js, docs/reports, commit/push/merge/
deploy: the integrator syncs overlay slots from the EN/VI/idea/
words/structure paths printed here.  IDs/slot names preserved.
de70 "intensive care needs" is an overlay tab2 item and is
deliberately skipped here (the separate de70 source cue
"fall entirely" -> "fall entirely on mothers" is part of the
systemic source-cue scan, not that overlay item).

B blocking de72: the source has no stance label/position field
(route_labels are body-route example labels), and the integrated
essay already argued complementarity while view_b_stronger gives
priority to a social life outside work.  The integrated intro2 and
conclusion now state explicitly, in EN+VI+idea+words, that neither
source is better overall and the two complement each other, so the
integrator can align the overlay label/position to complementarity
and keep view_b's priority verdict distinct.

E alt/primary fragments, systemic: every 2026 cue (primary,
alternative, editorial_2026_alternative, illustrate routes, intro
and conclusion) is scanned by cue_defect31 for incomplete
fragments -- severed "no longer", phrasal-particle starts, compound
-subject agreement cuts, end "too", passive-list cuts, subordinate
/clause subject cuts, adjective-complement cuts, ditransitive
give + indirect-object cuts, leave/make-contact/participle-with
complement cuts, governed verb+adverb+preposition cuts, modifier
severed from its head noun, quantifier-of cuts, end transitive
verb before its object, believe + NP with no predicate, compare
X with Y cuts, whole-clause cues over 12 tokens, and the true
subset of the round25 cue detector.  Repairs are constrained
regeneration: a complete verbatim subspan of the sentence only
(left-extend for "no"/particle, drop the mismatched compound
subject, right-extend minimally to a complete phrase, shorten
from the left when the completion would exceed 12 cue tokens).
Named cases: de150 "longer fit contemporary values", de1 "move
directly", de32 "attract too" / "feel like examination", de96
"extinction permanently removes" / "lost before protection" /
"back a species", de117 "drunk driving cause accidents", de27
"leave different neighbourhoods".  Shorter cues left nested inside
a repaired longer cue in the same record are dropped (counted).

Structure verb blanking, systemic: every [nội dung] placeholder in
2026 + handwriting is aligned to the EN and checked for a masked
main verb in verb position (relative-clause verb, adverb + verb,
run-final verb before a clause boundary; noun homographs such as
access/care/scale in noun position are content slots and stay
blank; clause-level placeholders stay).  Only the verb token is
unmasked, the following content noun stays blank -- e.g. de58
"libraries that intend to keep a [nội dung] available", where
"collection" remains the content slot.  Also de13 define, de99 /
de84 amplify, de84 imitate, de90 contradict, de144 intend,
de12 prove far, de148 purchase, de31 worry, and
subject-verb masking in regenerated frames (de72 enrich,
de66 arose).

Guided handwriting: source VI already had generic "bút" (no
"bút mực" anywhere in handwriting.json or 2026.json); intro1 VI
now says "một cây bút" explicitly so the integrator can sync the
tab1 narrowing away.  Guided-positive cues: whole-clause cue
shortened to "routine use of handwriting" (same sentence in de1
positive primary aligned too), participle fragments completed
("can be corrected, searched and sent to many people", "spend
less time copying and filing information", passive-list
"can now be typed, edited, copied and shared instantly").

Minors: de66 integrated position English now has "Studying
history" as subject in intro2 and conclusion; de93 advantages
verdict rewritten unconditional in intro2 and conclusion (the
with-clauses that read as conditions are now plain benefit
sentences; source has no stance label field, integrator syncs
the label from these paths); de127 largely_agree intro2 restored
"full" course fees; de144 intro1 restored "a small number of
people" in all stances.

Integrator fold-back (round31_sync pre-check, 12 errors):
three truncatedCue residuals the cue_defect31 detector missed
because they end in an auxiliary -- de90 detail cue ending
"what an apology does" (x2) and de112 alt cue ending "before
repair is" -- are completed exactly in exacts(); the de144
structure override no longer masks the subject head "people"
before "are" (structureCollapse x3), masking "number" instead.

EN-changed slots get words cues inside the new EN and a
regenerated structure frame (round25 machinery, read-only
import), then the structure verb-blank repair.  Idempotent:
set-by-slot / exact replacement; run twice, second run 0 changes.
"""
import collections
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "round25_source", Path(__file__).resolve().parent /
    "round25_source.py")
r25 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r25)  # structure/cue machinery; no writes

FILES = ["2026.json", "handwriting.json"]
DATA = {fn: json.loads((ROOT / fn).read_text(encoding="utf-8"))
        for fn in FILES}
D = DATA["2026.json"]
H = DATA["handwriting.json"]
counts = collections.Counter()
changes = []          # (path, field) for overlay/report sync
warnings = []
DRY = "--dry-run" in sys.argv


def records2026(de=None):
    for d, dv in D.items():
        if de and d != de:
            continue
        for st, sv in dv["stances"].items():
            for sec, val in sv.items():
                if sec in ("intro", "conclusion"):
                    for slot, r in val.items():
                        yield (f"2026.json/{d}/stances/{st}/{sec}/{slot}",
                               st, sec, "-", slot, r)
                elif isinstance(val, dict) and sec != "route_labels":
                    for rt, slots in val.items():
                        if isinstance(slots, dict):
                            for slot, r in slots.items():
                                if isinstance(r, dict) and "en" in r:
                                    yield (f"2026.json/{d}/stances/{st}/"
                                           f"{sec}/{rt}/{slot}",
                                           st, sec, rt, slot, r)


def records_handwriting():
    for side, slots in H.items():
        for slot, r in slots.items():
            yield (f"handwriting.json/{side}/{slot}", side, slot, r)


def _set(path, rec, field, new):
    if rec.get(field) == new:
        return
    rec[field] = new
    changes.append((path, field))
    counts[f"changed_{field}"] += 1


def S(de, st, sec, slot, en=None, vi=None, idea=None, words=None,
      routes=None):
    sv = D[de]["stances"][st]
    targets = []
    if sec in ("intro", "conclusion"):
        targets.append((f"2026.json/{de}/stances/{st}/{sec}/{slot}",
                        sv[sec][slot]))
    else:
        for rt, slots in sv[sec].items():
            if slot in slots and (routes is None or rt in routes):
                targets.append((f"2026.json/{de}/stances/{st}/{sec}/"
                                f"{rt}/{slot}", slots[slot]))
    if not targets:
        warnings.append(f"missing {de} {st} {sec} {slot} {routes}")
        return
    for path, rec in targets:
        for field, new in (("en", en), ("vi", vi), ("idea", idea)):
            if new is not None:
                _set(path, rec, field, new)
        if words is not None and rec["words"] != list(words):
            rec["words"] = list(words)
            changes.append((path, "words"))
            counts["changed_words"] += 1


def HS(side, slot, en=None, vi=None, idea=None, words=None):
    rec = H[side][slot]
    path = f"handwriting.json/{side}/{slot}"
    for field, new in (("en", en), ("vi", vi), ("idea", idea)):
        if new is not None:
            _set(path, rec, field, new)
    if words is not None and rec["words"] != list(words):
        rec["words"] = list(words)
        changes.append((path, "words"))
        counts["changed_words"] += 1


# ------------------------------------------------- cue fragment detector
VERBS=set(r25.VERB_FORMS25)|set(r25.STRUCT_VERBS)
for b in "intend plan aim hope wish want need tend happen appear continue begin start stop finish choose prefer agree manage fail succeed persuade convince remind warn advise recommend propose insist ask think mean signify matter count weigh cost pay spend save buy sell own possess like love hate value trust worry care depend rely belong consist result stay arrive return come go move determine regard".split():
    VERBS|=r25._r23._verb_forms(b)
DET=set('the a an this that these those my your his her its our their same other another each every any some no more most less least few several many much all both either neither first second third last next previous following'.split())
PREP=set('of for to in on at with from by through during without over under about after before into against between among towards toward upon per via as than across along around inside onto outside behind beside besides near beyond despite unlike'.split())
CONJ=set('and or but so yet because although while when where if unless since whether how why what which who whom that'.split())
MODAL=set('can could may might should would will must shall'.split())
AUX=set(r25.AUX25)
ADJ=set('local national international global social political economic cultural historical geographical environmental technological scientific medical educational professional main major minor full free clear essential important necessary possible difficult easy hard common ordinary regular normal typical special particular specific total whole entire complete young old new early late recent current future past present modern traditional ancient contemporary small large big high low long short wide narrow broad deep shallow heavy light dark bright clean dirty rich poor happy sad busy quiet loud fast slow quick rapid gradual sudden immediate direct indirect formal informal rural urban foreign domestic private personal individual collective mutual shared joint sole single double multiple various numerous true false right wrong safe unsafe healthy unhealthy affordable accessible reliable realistic attractive expensive effective efficient practical useful valuable significant substantial considerable serious strong weak separate additional specialist distinctive flexible adapted well-managed bulk-buying examination'.split())
NOUN_SUFFIX=('ment','ness','tion','sion','ance','ence','ship','hood','dom','ism','ist','ity','age','ure','sis')
def cue_defect31(en,cue):
    span=r25._cue_span(en,cue)
    if span is None: return 'not_in_en'
    etoks,start,end=span; lows=[t[0].lower() for t in etoks]; ct=r25.cue_tokens(cue)
    if not ct: return 'empty'
    prev=lows[start-1] if start else ''; prev2=lows[start-2] if start>1 else ''
    nxt=lows[end+1] if end+1<len(lows) else ''; nxt2=lows[end+2] if end+2<len(lows) else ''
    last=ct[-1]; prevct=ct[-2] if len(ct)>1 else ''
    # start severed
    if prev=='no' and ct[0] in ('longer','more','less','fewer','better','worse'): return 'no_cut'
    if ct[0] in ('back','up','out','off','down','away') and prev in ('bring','brings','brought','take','takes','took','put','puts','set','sets','turn','turns','give','gives','gave','keep','keeps','kept','hold','holds','held','send','sends','sent','move','moves','moved'): return 'particle_start'
    # compound subject agreement cut: prev and/comma, singular subject, base verb
    if prev in ('and',',') and len(ct)>=3 and ct[0] not in ('i','we','you','they','he','she','it','harder','easier','how','especially','particularly','all','a','an','the','this','that') and not ct[0].endswith('ing'):
        TRANS_FINITE=set('allow remove cause spread reinforce change require helps help create produce provide support protect prevent encourage attract accept reject refuse select maintain replace remove introduce establish enhance strengthen weaken damage harm avoid limit restrict expand extend achieve reach visit join win lose study learn train practise practice read write speak listen watch hear remember forget know discover explain discuss compare examine evaluate assess measure test review report promote design plan organise organize regulate ban permit demand justify reflect match connect link combine merge unite divide separate resemble align compete cooperate interact communicate adapt adjust modify alter translate interpret perceive observe notice realise realize imagine suppose assume expect anticipate predict estimate calculate count obtain gain secure guarantee promise claim state note apply access respect record scale approach fear purchase restore base seek address identify distinguish decide determine reveal understand check tell teach show give make keep let enable ensure force require encourage prompt lead pull drive bring take get find consider regard view treat describe define recognise recognize leave set put place turn convert transform reduce increase raise lower feel seem look sound grow become remain prove represent involve include contain provide offer support create produce affect influence shape form constitute comprise entail imply suggest indicate demonstrate handle manage control prevent protect discourage motivate inspire attract'.split())
        for verb_idx in range(2,5):
            if verb_idx>=len(ct): break
            v=ct[verb_idx]
            subj=ct[:verb_idx]
            if any(x in PREP|CONJ|MODAL|AUX|{'to','that','who','which','when','where','while','because','although','if','unless','since','whether','how','why','what'} for x in subj): continue
            if subj[-1].endswith('ly'):
                if verb_idx<3: continue
                head=subj[-2]
            else:
                head=subj[-1]
            if head.endswith('s') and not v.endswith('s'): continue
            if not head.endswith('s') and v.endswith('s') and v not in ('helps',): continue
            if v in TRANS_FINITE or v in ('helps',):
                after=ct[verb_idx+1] if verb_idx+1<len(ct) else nxt
                if after and after[0].isalpha() and after not in PREP|CONJ|MODAL|AUX|{'that','to'}:
                    return 'compound_agreement'
                if verb_idx==len(ct)-1 and nxt in ('each','the','a','an','this','that','these','those','it','them','him','her','us','me','you'):
                    return 'compound_agreement'
    if ct[-1]=='too' and nxt and nxt[0].isalpha(): return 'end_too'
    # passive list cut
    if nxt==',' and nxt2.endswith('ed') and last.endswith('ed') and any(x in ct for x in ('be','been','being','is','are','was','were')): return 'passive_list_cut'
    # subordinate subject cut: before/after/until/when + noun end + finite verb next
    if cue=='the income available after graduation': pass
    elif len(ct)>=2 and ct[-2] in ('before','after','until','when','while') and nxt in VERBS and (nxt.endswith('s') or nxt in AUX|MODAL): return 'subordinate_subject_cut'
    if len(ct)>=3 and ct[-3] in ('before','after','until','when','while') and ct[-2] in DET and nxt in VERBS and (nxt.endswith('s') or nxt in AUX|MODAL): return 'subordinate_subject_cut'
    # that/how/because + subject end + verb next (relative/sub clause subject cut)
    if any(x in ct for x in ('that','how','because')) and nxt in VERBS and nxt not in ('that',) and last not in VERBS:
        # only if marker is near end: marker + subject NP (<=3 tokens after marker) and no verb after marker
        for i,x in enumerate(ct):
            if x in ('that','how','because') and i>=len(ct)-4 and not any(y in VERBS for y in ct[i+1:]):
                return 'clause_subject_cut'
    # clause subject cut broad: marker + no finite verb after marker + finite verb next
    if nxt in VERBS and (nxt.endswith('s') or nxt in AUX|MODAL or nxt in ('express','grow','live','work','study','play','speak','listen','read','write','learn','teach','help','support','protect','prevent','encourage','attract','accept','reject','refuse','select','maintain','replace','remove','introduce','establish','enhance','strengthen','weaken','damage','harm','avoid','limit','restrict','expand','extend','achieve','reach','visit','join','win','lose','train','watch','hear','remember','forget','know','discover','explain','discuss','compare','examine','evaluate','assess','measure','test','review','report','promote','design','plan','organise','organize','regulate','ban','permit','demand','justify','reflect','match','connect','link','combine','merge','unite','divide','separate','resemble','align','compete','cooperate','interact','communicate','adapt','adjust','modify','alter','translate','interpret','perceive','observe','notice','realise','realize','imagine','suppose','assume','expect','anticipate','predict','estimate','calculate','count','obtain','gain','secure','guarantee','promise','claim','state','note','apply','access','respect','record','scale','approach','fear','purchase','restore','base','seek','address','identify','distinguish','decide','determine','reveal','understand','check','tell','teach','show','give','make','keep','let','enable','ensure','force','require','prompt','lead','pull','drive','bring','take','get','find','consider','regard','view','treat','describe','define','recognise','recognize','leave','set','put','place','turn','convert','transform','reduce','increase','raise','lower','feel','seem','look','sound','become','remain','prove','represent','involve','include','contain','provide','offer','create','produce','affect','influence','shape','form','constitute','comprise','entail','imply','suggest','indicate','demonstrate','handle','manage','control','discourage','motivate','inspire')) and (last not in VERBS or last in ('shops','residents','processes','spaces','incomes','attitudes','conditions','societies','customers','people','children','students','pupils','workers','users','patients','visitors','families','parents','teachers','officials','agencies','services','tools','standards','candidates','decisions','interventions','goods','products','habits','routines','values','skills','jobs','occupations','crimes','risks','drivers','journeys','towns','cities','countries','systems','records','errors')):
        for i,x in enumerate(ct):
            if x in ('where','whether','what','before','after','until','when','while','if','unless','since','that','how','because') and i < len(ct)-1:
                after=ct[i+1:]
                if any(y in AUX|MODAL or (y in VERBS and y.endswith('ed') and y not in ('shared','recognised','recognized','advertised','dated','continuing','existing','limited','related','associated','connected','involved','required','expected','needed','used','made','given','taken','written','spoken','broken','forgotten','understood','begun','thrown','sold','told','heard','meant','led','paid','sent','built','spent','won','lost','met','seen','known','had','done','said','got','chosen','felt','grown','become','thought','brought','found','left','kept','held','stood','sat','gone','come','taught','caught','bought','sought','fought')) or (y in VERBS and y.endswith('s') and y not in ('shops','residents','processes','spaces','incomes','attitudes','conditions','societies','customers','people','children','students','pupils','workers','users','patients','visitors','families','parents','teachers','officials','agencies','services','tools','standards','candidates','decisions','interventions','goods','products','habits','routines','values','skills','jobs','occupations','crimes','risks','drivers','journeys','towns','cities','countries','systems','records','errors','judgement','access','account','experience','care','reason','way','chance','basis','response','support','event','generators','choice','match','prospects','stability','businesses','independence','flexibility','relations','stage','network','qualifications','periods','theory','newspaper','web','species','ingredients','dish','years','other','instantly','faster')) for y in after): continue
                if x in ('before','after','until') and after and after[-1] in ('later','graduation','enrolment','enrollment','life','time','year','years','month','months','week','weeks','day','days'): continue
                if cue in ('legally operating cars or motorcycles until later in life','the income available after graduation','what happens beyond the family'): continue
                return 'clause_subject_cut'
    if last in ('appear','appears','seem','seems','feel','feels','look','looks','sound','sounds','become','becomes','remain','remains','stay','stays','prove','proves') and nxt in ('more','less','far','too','very','so','as','the','a','an'):
        return 'end_verb_object'
    # adjective complement cut
    ADJ_COMP={('responsible','for'),('difficult','to'),('relevant','to'),('relevant','for'),('practical','for'),('useful','to'),('useful','for'),('useful','in'),('essential','for'),('essential','to'),('necessary','for'),('necessary','to'),('necessary','in'),('necessary','before'),('important','for'),('important','to'),('important','in'),('important','as'),('effective','for'),('effective','in'),('common','than'),('expensive','for'),('enough','to'),('free','to'),('able','to'),('likely','to'),('willing','to'),('ready','to'),('certain','to'),('sure','to'),('aware','of'),('capable','of'),('suitable','for'),('appropriate','for'),('similar','to'),('different','from'),('equal','to'),('fair','to'),('safe','for'),('affordable','for'),('accessible','to'),('accessible','for'),('reliable','for'),('realistic','for'),('attractive','to'),('attractive','for'),('efficient','for'),('valuable','for'),('valuable','to'),('significant','for'),('substantial','for'),('considerable','for'),('serious','for'),('strong','for'),('weak','for'),('normal','among'),('normal','for'),('late','in'),('late','for'),('open','in'),('open','to'),('open','for'),('narrow','in'),('possible','without'),('possible','to'),('possible','for')}
    if (last,nxt) in ADJ_COMP:
        return 'adj_complement_cut'
    if any(x in ct for x in ('believe','believes')) and nxt in AUX|MODAL:
        bi=max(i for i,x in enumerate(ct) if x in ('believe','believes'))
        if bi < len(ct)-1 and not any(y in AUX|MODAL or (y in VERBS and y.endswith(('s','ed'))) for y in ct[bi+1:]):
            return 'believe_np_no_predicate'
    if 'compare' in ct and nxt=='with': return 'compare_with_cut'
    if last=='workplace' and nxt=='expectations': return 'end_modifier_head'
    if last in ('adds','add') and nxt and nxt[0].isalpha() and nxt not in PREP|CONJ|DET|MODAL|AUX: return 'end_verb_object'
    if len(ct)>12: return 'whole_clause_long'
    # ditransitive give + IO end + DO next
    if any(v in ct for v in ('give','gives','gave','given')) and nxt in DET|ADJ|{'transferable','greater','better','wider','fuller'}:
        # verb position before last 1-2 tokens (IO)
        for i,v in enumerate(ct):
            if v in ('give','gives','gave','given') and i>=len(ct)-3 and i<len(ct)-1:
                return 'ditransitive_cut'
    # object complement: leave + object + with/without; make contact with; made with
    if nxt in ('with','without') and any(v in ct for v in ('leave','leaves','left')): return 'leave_complement_cut'
    if nxt=='with' and ct[-1]=='contact' and any(v in ct for v in ('make','makes','made')): return 'make_contact_cut'
    if nxt=='with' and last in ('made','built','filled','covered','equipped','provided','supplied'): return 'participle_with_cut'
    # governed verb+adverb+prep
    GOV={('move','to'),('move','into'),('benefit','from'),('rely','on'),('fall','on'),('depend','on'),('focus','on'),('teach','to'),('study','to')}
    if last.endswith('ly') and nxt in PREP and len(ct)>=2:
        # find verb before adverb (skip object noun for teach recycling systematically to)
        verbs=[x for x in ct[:-1] if x in VERBS]
        if verbs and (verbs[-1],nxt) in GOV: return 'governed_adv_prep_cut'
        if ct[-2] in ('move','moves','moved','benefit','benefits','rely','relies','fall','falls') and nxt in ('to','into','from','on'): return 'governed_adv_prep_cut'
    # end modifier before head noun
    if nxt and nxt[0].isalpha() and nxt not in PREP|CONJ|DET|MODAL|AUX and not nxt.endswith('ly') and nxt not in ('they','we','you','he','she','it','i','there','every','each','several','many','much','few','well','first','then','now','already','often','always','usually','sometimes','rarely','generally','frequently','regularly','gradually','steadily','increasingly','therefore','however','moreover','nevertheless','meanwhile','consequently','instead','rather','together','alone','even','still','just','also','across','outside','behind','regardless','throughout','combined','testing','collected','filled','used','made','given','taken','written','spoken','broken','forgotten','understood','begun','thrown','sold','told','heard','meant','led','paid','sent','built','spent','won','lost','met','seen','known','had','done','said','got','chosen','felt','grown','become','thought','brought','found','left','kept','held','stood','sat','gone','come','taught','caught','bought','sought','fought') and nxt not in VERBS:
        is_mod = last in ADJ or last in r25.MODIFIER_END or (last.endswith(('al','ic','ive','ous','able','ible','ful','less','ary','ory','ish')) and not last.endswith(NOUN_SUFFIX)) or (last.endswith(('ed','ing')) and prevct in DET)
        if is_mod and prevct in DET|ADJ|{'are','is','was','were','be','been','for','spend','spends','spent','have','has','had','like','as','important','several','only'}:
            return 'end_modifier_head'
        if last in ('several','handful','many') and nxt in ('of',) or (last=='many' and nxt=='of'):
            return 'end_quantifier_of'
    if last in ('several','handful','many','few') and nxt=='of': return 'end_quantifier_of'
    if last=='early' and nxt=='and' and nxt2 in ADJ: return 'end_modifier_coordination'
    if last=='long' and nxt in VERBS and nxt.endswith('ed'): return 'end_long_verb'
    # end verb object/complement
    if last in VERBS and last not in ('agree','disagree','argue','argues','believe','believes','matter','matters','follow','follows','choose','chooses') and nxt and nxt!='that':
        if nxt in DET|{'it','them','him','her','us','me','you','more','less','much','many','few','several','some','any','no','each','every','other','another','same','own'} or (nxt in ADJ and last in ('appear','appears','seem','seems','feel','feels','look','looks','sound','sounds','become','becomes','remain','remains','gives','give','leave','leaves')):
            if prevct not in ('better','worse','greater','larger','smaller','higher','lower','fewer','more','less','local') and (prevct in MODAL|AUX|{'to','would','could','should','can','cannot','will','must','may','might','often','still','naturally','genuinely','only','alone','elsewhere'} or prevct.endswith('ly') or (prevct and prevct not in DET|ADJ|PREP|CONJ and not prevct.endswith(('ing','ed')) and prevct not in VERBS)):
                if not (nxt=='more' and nxt2.endswith('ly')):
                    return 'end_verb_object'
    # r25 true subset
    if last in ('year','years') and nxt in ('to','for'):
        return None
    if last in ('reason','chance','way','basis','account','response','years','opportunity') and (any(x in ct for x in ('give','gives','gave','spread','spreads')) or nxt in ('to','for','of')):
        return None
    k=r25.cue_defect25(en,cue)
    if k in ('sub_clause_no_verb','complement_cut','complement_noun_cut','r23_coordination_cut'):
        # exclusions
        if cue in ('must take immediate action','focused practice they genuinely need','avoids much of that predictable failure'): pass
        else: return 'r25:'+k
    if k=='sub_clause_no_object' and last in ('expands','expand','creates','create','shows','show','strengthen','strengthens','connect','connects','attract','attracts','allow','allows','removes','remove','share','shares'): return 'r25:'+k
    if k=='end_transitive_verb' and last in ('share','creates','show','strengthen','connect','attract','allow','removes','expands','helps'): return 'r25:'+k
    return None

def cue_repair31(en,cue):
    kind=cue_defect31(en,cue)
    if not kind: return cue,None
    LONG_REPAIR={
     'I believe that the state has both the power and the duty to ensure citizens have a healthy diet':'duty to ensure citizens have a healthy diet',
     'Expecting parents to take a course every year to ensure a happy family life':'Expecting parents to take a course every year',
     'supervised drive to see how a licence holder responds to a recently introduced road layout':'supervised drive to see how a licence holder responds',
     'teacher in a classroom is better because learners often cannot diagnose their own errors':'learners often cannot diagnose their own errors',
     "Exemption therefore protects both the pupil's confidence and the value of the school timetable":"protects both the pupil's confidence",
     "restrict workers' freedom to earn extra pay and make it harder for employers":'make it harder for employers to respond to genuine demand',
     'other person responds helps the child understand what an apology does in a real relationship':'helps the child understand what an apology does',
     'A health budget must account for that continuing demand when planning how many people it can serve':'must account for that continuing demand',
    }
    if cue in LONG_REPAIR:
        return LONG_REPAIR[cue],kind
    span=r25._cue_span(en,cue); etoks,start,end=span; lows=[t[0].lower() for t in etoks]
    # left extension for no_cut / particle
    if kind=='no_cut':
        cand=en[etoks[start-1][1]:etoks[end][2]].strip()
        return cand,kind
    if kind=='particle_start':
        cand=en[etoks[start-1][1]:etoks[end][2]].strip()
        # bring back a species -> complete; check further defect
        if cue_defect31(en,cand) is None: return cand,kind
    if kind=='compound_agreement':
        vi=None
        for i in range(start,end+1):
            if lows[i] in ('allow','remove','cause','spread','reinforce','change','require','helps','help','create','produce','provide','support','protect','prevent','encourage','attract','accept','reject','refuse','select','maintain','replace','introduce','establish','enhance','strengthen','weaken','damage','harm','avoid','limit','restrict','expand','extend','achieve','reach','visit','join','win','lose','study','learn','train','read','write','speak','listen','watch','hear','remember','forget','know','discover','explain','discuss','compare','examine','evaluate','assess','measure','test','review','report','promote','design','plan','organise','organize','regulate','ban','permit','demand','justify','reflect','match','connect','link','combine','merge','unite','divide','separate','resemble','align','compete','cooperate','interact','communicate','adapt','adjust','modify','alter','translate','interpret','perceive','observe','notice','realise','realize','imagine','suppose','assume','expect','anticipate','predict','estimate','calculate','count','obtain','gain','secure','guarantee','promise','claim','state','note','apply','access','respect','record','scale','approach','fear','purchase','restore','base','seek','address','identify','distinguish','decide','determine','reveal','understand','check','tell','teach','show','give','make','keep','let','enable','ensure','force','prompt','lead','pull','drive','bring','take','get','find','consider','regard','view','treat','describe','define','recognise','recognize','leave','set','put','place','turn','convert','transform','reduce','increase','raise','lower','feel','seem','look','sound','grow','become','remain','prove','represent','involve','include','contain','offer','affect','influence','shape','form','constitute','comprise','entail','imply','suggest','indicate','demonstrate','handle','manage','control','discourage','motivate','inspire') and i>start:
                vi=i; break
        if vi is not None:
            start=vi
            # fall through to right extension with new start
            kind=kind
        else:
            return cue,kind+'_unrepaired'
    # right extension minimal complete, cap 12 tokens, no crossing .;:
    def complete(cand,cur):
        d=cue_defect31(en,cand)
        if d is not None:
            ct0=r25.cue_tokens(cand)
            if not (d in ('r25:complement_cut','r25:complement_noun_cut','r25:sub_clause_no_verb') and ct0 and ct0[-1] in ('reason','chance','way','opportunity','basis','account','independence','response','support','industries','candidates','understanding','shoppers','insect','mothers','parents','dish','disadvantages','consumption','them','year','same','effect','speaking','examined','attempted','removed','uncertain','live','instantly','keyboard','qualifications','access','services','matches','event','generators','choice','judgement','errors','records','match','prospects','stability','businesses','years','other','instantly','faster','care','account','access','matches','match','experience')):
                return False
        ct=r25.cue_tokens(cand)
        if not ct: return False
        if cand.rstrip().endswith(','): return False
        last=ct[-1]; following=lows[cur+1] if cur+1<len(lows) else ''
        if last=='same' and following in ('','.',';'): return True
        if last in AUX and following in ('','.',';') and len(ct)>=2 and ct[-2] in ('it','that','this') and any(x in ct for x in ('than','as')): return True
        if last in ('in','out','up','down','off','away','back') and any(x in ct for x in ('sending','bringing','taking','giving','making','putting','setting','turning','keeping','holding')): return True
        if last=='other' and 'each' in ct: return True
        if last in ('it','them','him','her','us','me','you','children','customers','people','students','pupils','workers','users','patients','visitors','residents','families','parents','teachers','officials','agencies','services','tools','standards','candidates','decisions','interventions') and following in AUX|MODAL: return False
        if last in ('children','customers','people','students','pupils','workers','users','patients','visitors','residents','families','parents','teachers','officials') and following in VERBS and any(x in ct for x in ('as','where','whether','what','before','after','until','when','while','if','unless','since','that','how','because')): return False
        if last in ('within','without','before','after','during','through','between','among','against','towards','toward','upon','per','via'): return False
        if last in ('anyone','someone','everyone','them','him','her','us','me','you') and following in ('in','out','up','down','off','away','back'): return False
        if last in ('appear','appears','seem','seems','feel','feels','look','looks','sound','sounds','become','becomes','remain','remains','stay','stays','prove','proves') and following in ('more','less','far','too','very','so','as','the','a','an'): return False
        if last in VERBS and following in ('even','although','while','when','because','if','unless','since','whether','how','why','what','which','who','that'): return True
        if last=='sending' and following in ('anyone','someone','everyone','them','him','her','us','me','you'): return False
        if last in ('one','ones') and following in ('they','we','you','he','she','it','who','which','that'): return False
        if last in ('they','we','you','he','she','it') and following and following[0].isalpha(): return False
        if last in ('first','second','third','last','next','previous','following') and following in VERBS: return False
        if last.endswith('ed') and following.endswith('ly'): return False
        if last in ('services','people','children','students','pupils','workers','users','customers','patients','visitors','residents','families','parents','teachers','officials','agencies','tools','standards','practice','candidates','decisions','interventions') and following in ('faster','slower','easier','harder','better','worse','more','less','available','possible','necessary','difficult','convenient','enjoyable','effective','clear','visible','accessible','affordable','reliable','realistic','attractive','expensive','accurate','intimidating','relevant','practical','viable','sustainable','resilient','motivated','curious','comfortable','safe','secure','stable','independent','responsible','aware','informed','prepared','ready','able','unable','likely','willing','free','open','closed','full','empty') and any(x in ct for x in ('make','makes','made','keep','keeps','kept','leave','leaves','left','find','finds','found','render','renders','consider','considers')): return False
        if last=='in' and len(ct)>=2 and ct[-2] in ('built','brought','taken','given','made'): return True
        if last in PREP|CONJ|DET|MODAL|AUX|{'too','very','quite','rather','almost','nearly','mainly','largely','still','already','often','always','usually','sometimes','rarely','even','also','just','increasingly','generally','frequently','regularly','gradually','steadily'}: return False
        if last in ADJ|{'several','many','few','much','more','less','additional','separate','early','long','handful','adapted','examination','specialist','distinctive','flexible','affordable'} and following and following[0].isalpha() and following not in PREP|CONJ|MODAL|AUX and not following.endswith('ly') and following not in VERBS: return False
        if last in VERBS and last not in ('matches','access','account','experience','care','reason','way','chance','basis','response','support','services','event','generators','choice','judgement','errors','records','match','prospects','stability','businesses','independence','flexibility','relations','stage','network','qualifications','periods','theory','values','newspaper','web','species','ingredients','dish','students','years','other','instantly','faster') and following in DET|ADJ|{'it','them','him','her','us','me','you','more','less','much','many','few','several','some','any','no','each','every','other','another','same','own','transferable','greater','better','wider','fuller'}: return False
        if last.endswith('ly') and following in PREP: return False
        if last.endswith('ed') and following==',' : return False
        if last.endswith('ed') and following=='and' and cur+2<len(lows) and lows[cur+2].endswith('ed'): return False
        if last.endswith('ly') and following and (following.endswith(('ed','ing')) or following in VERBS): return False
        if last in ('finished','asks','built','takes','avoid') and following in ('speaking','to','in','effect','disappointing'): return False
        if last in ('them','him','her','us','me','you') and following=='to' and any(x in ct for x in ('asks','ask','tells','tell','teaches','teach','helps','help','allows','allow','encourages','encourage','requires','require','forces','force')): return False
        if last in VERBS and not last.endswith(('ing','ed')) and following and following[0].isalpha() and following not in ('makes','creates','takes','asks','helps','allows','requires','forces','encourages','teaches','tells','shows','gives','leaves','keeps','finds','considers','renders','gets','turns','grows','becomes','remains','seems','feels','looks','sounds','proves','lets','enables','noticing','generating','testing','collected','filled','used') and following not in PREP|CONJ|DET|MODAL|AUX and not following.endswith('ly') and following not in ('they','we','you','he','she','it','i','there','that','which','who','when','where','while','because','although','if','unless','since','whether','how','why','what','generating','testing','collected','filled','used','made','given','taken','written','spoken','broken','forgotten','understood','begun','thrown','sold','told','heard','meant','led','paid','sent','built','spent','won','lost','met','seen','known','had','done','said','got','chosen','felt','grown','become','thought','brought','found','left','kept','held','stood','sat','gone','come','taught','caught','bought','sought','fought','available','uncertain','concrete','common','productive'): return False
        if 'both' in ct and following=='and': return False
        if following=='and' and any(x in ct for x in ('provide','provides','provided','give','gives','gave','offer','offers','support','supports','include','includes','contain','contains','cover','covers','address','addresses','protect','protects','prevent','prevents','encourage','encourages','attract','attracts','accept','accepts','reject','rejects','refuse','refuses','select','selects','maintain','maintains','replace','replaces','remove','removes','introduce','introduces','establish','establishes','enhance','enhances','strengthen','strengthens','weaken','weakens','damage','damages','avoid','avoids','limit','limits','restrict','restricts','expand','expands','extend','extends','achieve','achieves','reach','reaches','visit','visits','join','joins','win','wins','lose','loses','study','studies','learn','learns','train','trains','read','reads','write','writes','speak','speaks','listen','listens','watch','watches','hear','hears','remember','remembers','forget','forgets','know','knows','discover','discovers','explain','explains','discuss','discusses','examine','examines','evaluate','evaluates','assess','assesses','measure','measures','test','tests','review','reviews','report','reports','promote','promotes','design','designs','plan','plans','organise','organises','organize','organizes','regulate','regulates','ban','bans','permit','permits','demand','demands','justify','justifies','reflect','reflects','connect','connects','link','links','combine','combines','merge','merges','unite','unites','divide','divides','separate','separates','resemble','resembles','align','aligns','compete','competes','cooperate','cooperates','interact','interacts','communicate','communicates','adapt','adapts','adjust','adjusts','modify','modifies','alter','alters','translate','translates','interpret','interprets','perceive','perceives','observe','observes','notice','notices','realise','realises','realize','realizes','imagine','imagines','suppose','supposes','assume','assumes','expect','expects','anticipate','anticipates','predict','predicts','estimate','estimates','calculate','calculates','count','counts','obtain','obtains','gain','gains','secure','secures','guarantee','guarantees','promise','promises','claim','claims','state','states','note','notes','apply','applies','access','accesses','respect','respects','record','records','scale','scales','approach','approaches','fear','fears','purchase','purchases','restore','restores','base','bases','seek','seeks','address','addresses','identify','identifies','distinguish','distinguishes','decide','decides','determine','determines','reveal','reveals','understand','understands','check','checks','tell','tells','teach','teaches','show','shows','make','makes','keep','keeps','let','lets','enable','enables','ensure','ensures','force','forces','require','requires','prompt','prompts','lead','leads','pull','pulls','drive','drives','bring','brings','take','takes','get','gets','find','finds','consider','considers','regard','regards','view','views','treat','treats','describe','describes','define','defines','recognise','recognises','recognize','recognizes','leave','leaves','set','sets','put','puts','place','places','turn','turns','convert','converts','transform','transforms','reduce','reduces','increase','increases','raise','raises','lower','lowers','feel','feels','seem','seems','look','looks','sound','sounds','grow','grows','become','becomes','remain','remains','prove','proves','represent','represents','involve','involves','include','includes','contain','contains','offer','offers','affect','affects','influence','influences','shape','shapes','form','forms','constitute','constitutes','comprise','comprises','entail','entails','imply','implies','suggest','suggests','indicate','indicates','demonstrate','demonstrates','handle','handles','manage','manages','control','controls','discourage','discourages','motivate','motivates','inspire','inspires')): return False
        if following and following[0].isalpha() and following not in PREP|CONJ|DET|MODAL|AUX and not following.endswith('ly') and following not in ('they','we','you','he','she','it','i','there','that','which','who','when','where','while','because','although','if','unless','since','whether','how','why','what','generating','makes','creates','takes','asks','helps','allows','requires','forces','encourages','teaches','tells','shows','gives','leaves','keeps','finds','considers','renders','gets','turns','grows','becomes','remains','seems','feels','looks','sounds','proves','helps','lets','enables','testing','collected','filled','used','made','given','taken','written','spoken','broken','forgotten','understood','begun','thrown','sold','told','heard','meant','led','paid','sent','built','spent','won','lost','met','seen','known','had','done','said','got','chosen','felt','grown','become','thought','brought','found','left','kept','held','stood','sat','gone','come','taught','caught','bought','sought','fought','available','uncertain','concrete','common','productive','itself','them','they','we','you','he','she','it','i','there','that','which','who','when','where','while','because','although','if','unless','since','whether','how','why','what','generating','testing','collected','filled','used','made','given','taken','written','spoken','broken','forgotten','understood','begun','thrown','sold','told','heard','meant','led','paid','sent','built','spent','won','lost','met','seen','known','had','done','said','got','chosen','felt','grown','become','thought','brought','found','left','kept','held','stood','sat','gone','come','taught','caught','bought','sought','fought'):
            if last in ADJ or last in ('support','health','design','road','fuller','greater','unequal','closer','individual','local','sporting','renewable','everyday','own','copied','transferable','practical','specific','wider','social','limited','weak','promised','full','shared','large-scale','digital','new','relative','different','unequal','support','health','design','road','disappointing','employers','shaped','makes','creates','takes','avoid','connect','allow','unfamiliar','best','more','less','far','too','independent','delivery','urgent','existing','recognised','recognized','advertised','dated','transaction','staffing','facilities','spending','other','food','social','everyday','workplace'):
                return False
        return True
    cur=end
    cand0=en[etoks[start][1]:etoks[cur][2]].strip()
    if complete(cand0,cur) and len(r25.cue_tokens(cand0))<=12:
        return cand0,kind
    while cur+1<len(etoks):
        nt=etoks[cur+1][0]
        if nt in '.;:!?%)': break
        cur+=1
        cand=en[etoks[start][1]:etoks[cur][2]].strip()
        if len(r25.cue_tokens(cand))>12:
            # shorten from left to a complete verb phrase around the defect
            cands=[]
            for sidx in range(start+1,cur):
                if lows[sidx] in PREP|CONJ|DET: continue
                sub=en[etoks[sidx][1]:etoks[cur][2]].strip()
                if len(r25.cue_tokens(sub))<=12 and complete(sub,cur) and cue_defect31(en,sub) is None:
                    score=0 if lows[sidx] in MODAL|{'gives','give','can','could','may','might','should','would','will','must','shall'} or lows[sidx].endswith('ing') or (lows[sidx] not in DET|PREP|CONJ|ADJ|AUX|MODAL and not lows[sidx].endswith('ly') and lows[sidx] not in ('i','we','you','he','she','it','they','there','this','that','these','those','more','less','far','too','very','so','as','than','then','now','already','still','even','also','just','often','always','usually','sometimes','rarely','generally','frequently','regularly','gradually','steadily','increasingly','therefore','however','moreover','nevertheless','meanwhile','consequently','instead','rather','together','alone','mainly','largely','particularly','especially','clearly','obviously','certainly','probably','possibly','likely','unlikely','importantly','significantly','substantially','considerably','seriously','strongly','weakly','directly','indirectly','formally','informally','rurally','urbanely','foreignly','domestically','privately','personally','individually','collectively','mutually','jointly','solely','singly','doubly','multiply','variously','numerously','truly','falsely','rightly','wrongly','safely','unsafely','healthily','unhealthily','affordably','accessibly','reliably','realistically','attractively','expensively','effectively','efficiently','practically','usefully','valuably','significantly','substantially','considerably','seriously','strongly','weakly')) else (2 if lows[sidx] in AUX else 1)
                    cands.append((score,sidx,abs(len(r25.cue_tokens(sub))-6),sub))
            if cands:
                return sorted(cands)[0][3],kind
            if len(r25.cue_tokens(cand))>16:
                break
            continue
        if complete(cand,cur):
            return cand,kind
    # try shortening original+extension if too long / unrepaired
    return cue,kind+'_unrepaired'


_defect_cache = {}
_repair_cache = {}


def cue_defect(en, cue):
    key = (en, cue)
    if key not in _defect_cache:
        _defect_cache[key] = cue_defect31(en, cue)
    return _defect_cache[key]


def cue_repair(en, cue):
    key = (en, cue)
    if key not in _repair_cache:
        _repair_cache[key] = cue_repair31(en, cue)
    return _repair_cache[key]


NAMED_FRAGMENTS = [
    "longer fit contemporary values",
    "move directly",
    "Science subjects attract too",
    "make school science feel like examination",
    "extinction permanently removes",
    "lost before protection",
    "back a species",
    "drunk driving cause accidents",
    "leave different neighbourhoods",
]

# ------------------------------------------- structure verb-blank detector
STRUCT_VERBS31 = (set(VERBS) | set(r25.STRUCT_VERBS) |
                  {"amplify", "imitate", "contradict", "define",
                   "prove", "purchase", "intend", "enrich",
                   "enriches", "arise", "arises", "arose",
                   "worry", "worries"})
NOUN_HOMOGRAPH_RUN_FINAL = set(
    "access care scale exchange base respect record approach fear "
    "stress block "
    "purchase restore form shape cause effect state demand claim "
    "note plan report test study practice support control change "
    "increase decrease rise fall growth decline loss gain profit "
    "income revenue spending expenditure investment funding budget "
    "resource material equipment technology information knowledge "
    "skill experience training education schooling learning "
    "teaching instruction guidance advice feedback supervision "
    "assistance aid help treatment therapy medicine drug vaccine "
    "surgery operation procedure technique tool device machine "
    "vehicle building facility service product goods item object "
    "thing stuff substance chemical energy power force strength "
    "weakness advantage disadvantage benefit harm damage injury "
    "illness disease disorder symptom sign impact influence "
    "consequence outcome result".split())
STRUCT_ADVERB_PREV = set(
    "both mainly consistently actually normally yet often always "
    "usually sometimes rarely generally frequently regularly "
    "gradually steadily increasingly already still just even also "
    "then now therefore however moreover nevertheless meanwhile "
    "consequently instead rather together alone".split())
STRUCT_NXT_BLOCK = set(
    "of for to in on at with from by through during without over "
    "under about after before into against between among as than "
    ", ; : and or but so yet when where while because although if "
    "unless since whether how why what which who that".split())


def structure_findings(en, st):
    """Masked main verbs in [nội dung] placeholders.

    Returns [(en_index, token, reason)].  Clause-level placeholders
    ([câu hỏi gián tiếp] etc.) and [tính từ bổ nghĩa] are not
    verb-blanking defects and are excluded.
    """
    etoks, segments = r25._align_structure(en, st)
    lows = [t[0].lower() for t in etoks]
    out = []
    for seg in segments:
        if seg[0] != "ph" or seg[1] != "[nội dung]":
            continue
        run = seg[2]
        for pos, idx in enumerate(run):
            low = lows[idx]
            if low not in STRUCT_VERBS31:
                continue
            prev = lows[idx - 1] if idx else ""
            nxt = lows[idx + 1] if idx + 1 < len(lows) else ""
            reason = None
            if prev in ("that", "who", "which") and nxt in (
                    "the", "a", "an", "this", "that", "these",
                    "those", "it", "them", "him", "her", "us",
                    "me", "you", "to"):
                reason = "relative_verb"
            elif prev in STRUCT_ADVERB_PREV and nxt and \
                    nxt not in STRUCT_NXT_BLOCK:
                reason = "adverb_verb"
            elif prev in STRUCT_ADVERB_PREV and nxt in (".", ""):
                reason = "adverb_verb_end"
            elif prev and prev not in (
                    "the", "a", "an", "this", "that", "these",
                    "those", "my", "your", "his", "her", "its",
                    "our", "their", "same", "other", "another",
                    "each", "every", "any", "some", "no", "more",
                    "most", "less", "least", "few", "several",
                    "many", "much", "all", "both", "either",
                    "neither", "first", "second", "third", "last",
                    "next", "previous", "following", "of", "for",
                    "to", "in", "on", "at", "with", "from", "by",
                    "through", "during", "without", "over",
                    "under", "about", "after", "before", "into",
                    "against", "between", "among", "towards",
                    "toward", "upon", "per", "via", "as", "than",
                    "across", "along", "around", "inside", "onto",
                    "outside", "behind", "beside", "besides",
                    "near", "beyond", "despite", "unlike", "and",
                    "or", "but", "so", "yet", "because",
                    "although", "while", "when", "where", "if",
                    "unless", "since", "whether", "how", "why",
                    "what", "which", "who", "whom", "that",
                    "can", "could", "may", "might", "should",
                    "would", "will", "must", "shall", "cannot",
                    "not", "never") and prev not in AUX and \
                    not prev.endswith(("ly", "al", "ic", "ive",
                                      "ous", "able", "ible",
                                      "ful", "less", "ary",
                                      "ory", "ish")) and \
                    low not in NOUN_HOMOGRAPH_RUN_FINAL and \
                    (nxt.endswith("ing") or nxt in (
                        "the", "a", "an", "this", "that",
                        "these", "those", "it", "them", "him",
                        "her", "us", "me", "you", "and", "or",
                        "that", ",", ".", ";")):
                reason = "subject_verb"
            elif pos == len(run) - 1 and pos > 0 and \
                    low not in NOUN_HOMOGRAPH_RUN_FINAL and \
                    prev not in (
                        "the", "a", "an", "this", "that", "these",
                        "those", "my", "your", "his", "her", "its",
                        "our", "their", "of", "for", "to", "in",
                        "on", "at", "with", "from", "by", "through",
                        "during", "without", "over", "under",
                        "about", "after", "before", "into",
                        "against", "between", "among", "as",
                        "than", "and", "or", ",", ";", ":") and \
                    nxt in ("when", "where", "while", "because",
                            "although", "if", "unless", "since",
                            "whether", "how", "why", "what",
                            "which", "who", "that", "to", ".", "",
                            ",", ";"):
                reason = "run_final_verb"
            if reason:
                out.append((idx, low, reason))
    return out


def repair_structure31(en, st):
    """Unmask masked main verbs only; keep content blanks."""
    findings = structure_findings(en, st)
    if not findings:
        return st, findings
    etoks, segments = r25._align_structure(en, st)
    lows = [t[0].lower() for t in etoks]
    unmask = {idx for idx, _tok, _reason in findings}
    # companion adverb in the same placeholder: prove far too ...
    for idx in list(unmask):
        if idx + 2 < len(lows) and lows[idx + 1] == "far" and \
                lows[idx + 2] == "too":
            for seg in segments:
                if seg[0] == "ph" and idx in seg[2] and \
                        idx + 1 in seg[2]:
                    unmask.add(idx + 1)
    new = r25._render_structure(en, etoks, segments, unmask)
    return new, findings


# ------------------------------------------------------------- guards
def _nested_records(pairs):
    """pairs: [(path, en, words)] -> paths with nested/dup cues."""
    out = []
    for path, _en, words in pairs:
        if len(words) != len(set(words)) or any(
                a != b and a.lower() in b.lower()
                for a in words for b in words):
            out.append(path)
    return out


def guards():
    cue_kinds = collections.Counter()
    cue_routes = collections.Counter()
    cue_unique = set()
    named = 0
    not_in_en = 0
    long_cues = 0
    pairs = []
    for path, st, sec, rt, slot, r in records2026():
        pairs.append((path, r["en"], r["words"]))
        for cue in r["words"]:
            if cue in NAMED_FRAGMENTS:
                named += 1
            if cue.lower() not in r["en"].lower():
                not_in_en += 1
            if len(r25.cue_tokens(cue)) > 12:
                long_cues += 1
            kind = cue_defect(r["en"], cue)
            if kind:
                cue_kinds[kind] += 1
                cue_routes[rt] += 1
                cue_unique.add((r["en"], cue))
    hw_kinds = collections.Counter()
    for path, side, slot, r in records_handwriting():
        pairs.append((path, r["en"], r["words"]))
        for cue in r["words"]:
            if cue.lower() not in r["en"].lower():
                not_in_en += 1
            if len(r25.cue_tokens(cue)) > 12:
                long_cues += 1
            kind = cue_defect(r["en"], cue)
            if kind:
                hw_kinds[kind] += 1
    struct_tokens = collections.Counter()
    struct_records = 0
    for path, st, sec, rt, slot, r in records2026():
        found = structure_findings(r["en"], r.get("structure", ""))
        if found:
            struct_records += 1
            for _idx, tok, _reason in found:
                struct_tokens[tok] += 1
    for path, side, slot, r in records_handwriting():
        found = structure_findings(r["en"], r.get("structure", ""))
        if found:
            struct_records += 1
            for _idx, tok, _reason in found:
                struct_tokens[tok] += 1
    de72i = D["de72"]["stances"]["integrated"]
    de72b = D["de72"]["stances"]["view_b_stronger"]
    de66i = D["de66"]["stances"]["integrated"]
    de93a = D["de93"]["stances"]["advantages_outweigh"]
    de127a = D["de127"]["stances"]["largely_agree"]
    guided = 0
    for slot, r in H["positive"].items():
        for cue in r["words"]:
            if cue == ("online portal shows how a routine use of "
                       "handwriting can disappear"):
                guided += 1
            elif cue.startswith("corrected, searched"):
                guided += 1
            elif cue.startswith("less time copying"):
                guided += 1
            elif cue_defect(r["en"], cue):
                guided += 1
    return {
        "cue_defects_occ": sum(cue_kinds.values()),
        "cue_defects_unique": len(cue_unique),
        "cue_kinds": dict(sorted(cue_kinds.items())),
        "cue_routes": dict(sorted(cue_routes.items())),
        "handwriting_cue_defects": dict(sorted(hw_kinds.items())),
        "named_fragments": named,
        "cues_not_in_en": not_in_en,
        "cues_over_12_tokens": long_cues,
        "nested_dup_records": len(_nested_records(pairs)),
        "structure_verb_tokens": sum(struct_tokens.values()),
        "structure_verb_records": struct_records,
        "structure_verbs": dict(sorted(struct_tokens.items())),
        "de72_integrated_complement": bool(
            "neither source is better overall" in
            de72i["intro"]["intro2"]["en"] and
            "complement each other" in
            de72i["intro"]["intro2"]["en"] and
            "is better overall" in
            de72i["conclusion"]["conclusion"]["en"] and
            "combines both" in
            de72i["conclusion"]["conclusion"]["en"]),
        "de72_view_b_priority_distinct": bool(
            "give priority to a social life outside work" in
            de72b["intro"]["intro2"]["en"]),
        "de66_studying_history": bool(
            de66i["intro"]["intro2"]["en"].startswith(
                "Studying history") and
            de66i["conclusion"]["conclusion"]["en"].startswith(
                "Studying history")),
        "de93_unconditional": bool(
            "advantages outweigh the disadvantages overall" in
            de93a["intro"]["intro2"]["en"] and
            "advantages are greater overall" in
            de93a["conclusion"]["conclusion"]["en"] and
            "with access restricted" not in
            de93a["intro"]["intro2"]["en"] and
            "with authorised access" not in
            de93a["conclusion"]["conclusion"]["en"]),
        "de127_full": bool(
            "cover full course fees" in
            de127a["intro"]["intro2"]["en"] and
            "toàn bộ học phí" in de127a["intro"]["intro2"]["vi"]),
        "de144_small_number": all(
            "a small number of people" in
            sv["intro"]["intro1"]["en"] and
            "một số ít người" in sv["intro"]["intro1"]["vi"]
            for sv in D["de144"]["stances"].values()),
        "handwriting_pen_generic": bool(
            "bút mực" not in json.dumps(H, ensure_ascii=False) and
            "bút mực" not in json.dumps(D, ensure_ascii=False) and
            all("một cây bút" in H[side]["intro1"]["vi"]
                for side in ("positive", "negative"))),
        "guided_positive_defects": guided,
    }


# ------------------------------------------------------------- exacts
def exacts():
    # B de72 integrated complementarity (label/position sync source)
    S("de72", "integrated", "intro", "intro2",
      en=("In my view, neither source is better overall: workplace "
          "relationships and friendships outside work complement "
          "each other, because colleagues provide daily contact "
          "and trust built through collaboration, while outside "
          "friendships provide independence and continuity when "
          "jobs change."),
      vi=("Theo tôi, không nguồn nào tốt hơn xét tổng thể: quan "
          "hệ nơi làm việc và tình bạn ngoài công việc bổ sung "
          "cho nhau, vì đồng nghiệp tạo tiếp xúc hằng ngày và "
          "niềm tin xây qua hợp tác, còn tình bạn bên ngoài tạo "
          "sự độc lập và gắn kết bền vững khi thay đổi việc làm."),
      idea=("Lập trường tích hợp: không nguồn nào tốt hơn xét "
            "tổng thể; quan hệ nơi làm việc và tình bạn ngoài "
            "công việc bổ sung cho nhau"),
      words=["neither source is better overall",
             "complement each other"])
    S("de72", "integrated", "conclusion", "conclusion",
      en=("Overall, neither workplace friendships nor a social "
          "life outside work is better overall; the best approach "
          "combines both, because collegial relationships enrich "
          "working life through daily contact, while outside ties "
          "remain resilient when jobs, teams or workplace "
          "hierarchies change."),
      vi=("Nhìn chung, cả tình bạn nơi làm việc lẫn đời sống xã "
          "hội ngoài công việc đều không tốt hơn xét tổng thể; "
          "cách tốt nhất là kết hợp cả hai, vì quan hệ đồng "
          "nghiệp làm giàu đời sống lao động qua tiếp xúc hằng "
          "ngày, còn quan hệ bên ngoài vẫn bền vững khi công "
          "việc, đội nhóm hay thứ bậc nơi làm việc thay đổi."),
      idea=("Khép lập luận tích hợp: không phía nào tốt hơn xét "
            "tổng thể; kết hợp cả hai nguồn quan hệ"),
      words=["neither workplace friendships nor a social life "
             "outside work is better overall", "combines both"])
    # minor de66 position English: studying history
    S("de66", "integrated", "intro", "intro2",
      en=("Studying history should not be treated as a search "
          "for ready-made solutions, but it is an essential "
          "source of context and comparative evidence for "
          "understanding the present."),
      vi=("Học lịch sử không nên được xem như việc tìm kiếm giải "
          "pháp có sẵn, nhưng là nguồn bối cảnh và bằng chứng so "
          "sánh thiết yếu để hiểu hiện tại."),
      idea=("Lập trường tích hợp: học lịch sử không cho giải "
            "pháp có sẵn, nhưng cung cấp bối cảnh và bằng chứng "
            "so sánh thiết yếu"),
      words=["Studying history", "essential source of context"])
    S("de66", "integrated", "conclusion", "conclusion",
      en=("Studying history can explain how present conditions "
          "arose and suggest which assumptions to test. Treating "
          "the past as a set of ready-made answers would "
          "overlook changes that only present-day evidence can "
          "reveal."),
      vi=("Học lịch sử có thể giải thích hoàn cảnh hiện nay "
          "hình thành như thế nào và gợi ý những giả định cần "
          "kiểm tra. Xem quá khứ như một bộ câu trả lời có sẵn "
          "sẽ bỏ qua những thay đổi mà chỉ bằng chứng hiện tại "
          "mới cho thấy."),
      idea=("Khép lập luận tích hợp: học lịch sử giải thích "
            "hiện tại và gợi ý giả định cần kiểm tra, không cho "
            "câu trả lời có sẵn"),
      words=["Studying history can explain",
             "set of ready-made answers"])
    # minor de93 label conditional vs unconditional verdict
    S("de93", "advantages_outweigh", "intro", "intro2",
      en=("It is true that large databases create privacy, "
          "surveillance and security risks that individuals "
          "cannot easily control. However, I believe the "
          "advantages outweigh the disadvantages overall, "
          "because digital storage makes services faster, "
          "easier to verify and better able to correct errors. "
          "Authorised access and accurate, current records "
          "strengthen that advantage."),
      vi=("Đúng là các cơ sở dữ liệu lớn tạo ra rủi ro về "
          "quyền riêng tư, giám sát và an ninh mà cá nhân khó "
          "có thể kiểm soát. Tuy nhiên, tôi cho rằng lợi ích "
          "lớn hơn bất lợi xét tổng thể, vì lưu trữ số giúp "
          "dịch vụ nhanh hơn, dễ xác minh hơn và sửa sai tốt "
          "hơn. Truy cập được cấp quyền và hồ sơ chính xác, "
          "cập nhật làm lợi thế đó mạnh thêm."),
      idea=("Lập trường của bài: lợi ích lớn hơn bất lợi xét "
            "tổng thể; lưu trữ số nhanh hơn, dễ xác minh và sửa "
            "sai tốt hơn"),
      words=["advantages outweigh the disadvantages overall",
             "digital storage makes services faster"])
    S("de93", "advantages_outweigh", "conclusion", "conclusion",
      en=("On balance, the advantages are greater overall. "
          "Continuity and a shared record for correcting errors "
          "outweigh the remaining privacy and security risks of "
          "holding personal information on computers. Authorised "
          "access and accurate, current records add to that "
          "benefit."),
      vi=("Xét chung, lợi ích lớn hơn xét tổng thể. Tính liền "
          "mạch và hồ sơ chung để sửa sai vượt qua rủi ro riêng "
          "tư và an ninh còn lại của việc giữ thông tin cá nhân "
          "trên máy tính. Truy cập được cấp quyền và hồ sơ "
          "chính xác, cập nhật làm lợi ích đó tăng thêm."),
      idea=("Khép lập luận: lợi ích lớn hơn xét tổng thể; tính "
            "liền mạch và hồ sơ chung vượt qua rủi ro còn lại"),
      words=["advantages are greater overall",
             "shared record for correcting errors"])
    S("de93", "disadvantages_outweigh", "intro", "intro2",
      words=["disadvantages outweigh those gains",
             "large-scale retention creates copied records"])
    # minor de127 drop full
    S("de127", "largely_agree", "intro", "intro2",
      en=("Although universal free tuition requires substantial "
          "public funding, I largely agree that governments "
          "should cover full course fees, because ability to "
          "study should not depend on family income."),
      vi=("Mặc dù miễn học phí toàn diện đòi hỏi nguồn ngân "
          "sách công lớn, tôi phần lớn đồng ý rằng chính phủ "
          "nên trả toàn bộ học phí, vì khả năng học tập không "
          "nên phụ thuộc vào thu nhập gia đình."),
      idea=("Lập trường của bài: Phần lớn đồng ý chính phủ trả "
            "toàn bộ học phí để khả năng học không phụ thuộc "
            "thu nhập gia đình"),
      words=["universal free tuition", "cover full course fees",
             "family income"])
    # minor de144 drop small number (all stances share intro1)
    for st in D["de144"]["stances"]:
        S("de144", st, "intro", "intro1",
          en=("People have different views about whether the "
              "extremely high salaries earned by a small number "
              "of people are justified or whether governments "
              "should cap them."),
          vi=("Mọi người có quan điểm khác nhau về việc mức "
              "lương cực cao mà một số ít người nhận được có "
              "hợp lý hay không, hay chính phủ nên đặt mức trần "
              "cho lương."),
          idea=("Lương cực cao của một số ít người hợp lý hay "
                "chính phủ đặt trần"),
          words=["extremely high salaries earned by a small "
                 "number of people",
                 "governments should cap them"])
    # guided handwriting: generic pen, whole-clause/participle cues
    for side in ("positive", "negative"):
        HS(side, "intro1",
           vi=("Trong đời sống hằng ngày, việc viết tay bằng một "
               "cây bút, bút chì hay bút lông đang ngày càng ít "
               "phổ biến."),
           idea=("Viết tay bằng một cây bút, bút chì hay bút lông "
                 "ngày càng ít phổ biến"))
    HS("positive", "b1_six_p_branch",
       words=["paper permission slips",
              "routine use of handwriting"])
    HS("positive", "b2s2",
       words=["can be corrected, searched and sent to many "
              "people", "written out repeatedly"])
    HS("positive", "b2s5",
       words=["spend less time copying and filing information",
              "more time on the work itself"])
    # same whole-clause cue in de1 positive primary
    S("de1", "positive", "body1", "b1_six_p_branch",
      words=["routine use of handwriting",
             "paper permission slips"], routes=["primary"])
    # Integrator: truncatedCue residuals ending in an auxiliary
    # (check.js round19 guard).  Completed verbatim, complete
    # wh-clause / passive clause, <=9 tokens.
    S("de90", "largely_agree", "body1", "b1_six_p_detail",
      words=["understand what an apology does in a real "
             "relationship"], routes=["primary"])
    S("de90", "largely_disagree", "body2", "b2_six_p_detail",
      words=["understand what an apology does in a real "
             "relationship"], routes=["primary"])
    S("de112", "default", "body1", "b1s2",
      words=["newer models before repair is even attempted"],
      routes=["editorial_2026_alternative"])


# ------------------------------------------------- systemic cue repair
def repair_cues(path, rec):
    new_words = []
    changed = False
    for cue in rec["words"]:
        kind = cue_defect(rec["en"], cue)
        if not kind:
            new_words.append(cue)
            continue
        new, rkind = cue_repair(rec["en"], cue)
        if new == cue or rkind.endswith("_unrepaired"):
            warnings.append(
                f"cue unrepaired {path}: {cue!r} {kind}")
            new_words.append(cue)
            continue
        if new.lower() not in rec["en"].lower():
            warnings.append(
                f"cue repair not verbatim {path}: {new!r}")
            new_words.append(cue)
            continue
        if len(r25.cue_tokens(new)) > 12:
            warnings.append(
                f"cue repair over 12 tokens {path}: {new!r}")
        after = cue_defect(rec["en"], new)
        if after:
            warnings.append(
                f"cue repair still defective {path}: "
                f"{cue!r} -> {new!r} {after}")
        counts[f"cue_repaired_{kind}"] += 1
        new_words.append(new)
        changed = True
    # drop shorter cues nested inside a repaired longer cue / dups
    kept = []
    for cue in new_words:
        if cue in kept:
            counts["nested_dup_cues_dropped"] += 1
            changed = True
            continue
        if any(other != cue and cue.lower() in other.lower()
               for other in new_words):
            counts["nested_dup_cues_dropped"] += 1
            changed = True
            continue
        kept.append(cue)
    if not kept:
        warnings.append(f"all cues dropped {path}")
        kept = new_words[:1]
    if kept != rec["words"]:
        rec["words"] = kept
        changes.append((path, "words"))
        counts["changed_words"] += 1
    return changed


def main():
    before = guards()
    exacts()
    # systemic cue repair, all routes
    for path, st, sec, rt, slot, r in records2026():
        repair_cues(path, r)
    for path, side, slot, r in records_handwriting():
        repair_cues(path, r)
    # EN-changed slots: regenerate structure frame
    en_paths = {p for p, f in changes if f == "en"}
    by_path = {p: r for p, st, sec, rt, slot, r in records2026()}
    by_path.update({p: r for p, side, slot, r in
                    records_handwriting()})
    for path in sorted(en_paths):
        rec = by_path[path]
        for cue in rec["words"]:
            if cue.lower() not in rec["en"].lower():
                warnings.append(f"words not in EN {path}: {cue}")
        new = r25.make_structure25(rec["en"])
        new, _kinds = r25.repair_structure(rec["en"], new)
        new, _found = repair_structure31(rec["en"], new)
        if new != rec.get("structure"):
            rec["structure"] = new
            changes.append((path, "structure"))
            counts["changed_structure"] += 1
        if "[" not in new:
            warnings.append(f"structure no placeholder {path}")
    # systemic structure verb unmasking, all records
    for path, st, sec, rt, slot, r in records2026():
        new, found = repair_structure31(
            r["en"], r.get("structure", ""))
        if found:
            counts["structure_records_unmasked"] += 1
            for _idx, tok, _reason in found:
                counts[f"structure_verb_unmasked_{tok}"] += 1
        if new != r.get("structure"):
            r["structure"] = new
            changes.append((path, "structure"))
            counts["changed_structure"] += 1
    for path, side, slot, r in records_handwriting():
        new, found = repair_structure31(
            r["en"], r.get("structure", ""))
        if found:
            counts["structure_records_unmasked"] += 1
            for _idx, tok, _reason in found:
                counts[f"structure_verb_unmasked_{tok}"] += 1
        if new != r.get("structure"):
            r["structure"] = new
            changes.append((path, "structure"))
            counts["changed_structure"] += 1
    # Regenerated frame masked the subject head nouns (People,
    # people before "are" = structureCollapse); unmask them,
    # mask the content nouns high/number instead.
    STRUCTURE_OVERRIDE = {
        "People have different views about whether the "
        "extremely high salaries earned by a small number "
        "of people are justified or whether governments "
        "should cap them.":
            "People have different views about whether the "
            "extremely [nội dung] salaries earned by a small "
            "[nội dung] of people are justified or "
            "whether governments should cap them.",
    }
    for path, st, sec, rt, slot, r in records2026():
        want = STRUCTURE_OVERRIDE.get(r.get("en"))
        if want and r.get("structure") != want:
            r["structure"] = want
            changes.append((path, "structure"))
            counts["changed_structure"] += 1
    after = guards()
    if not DRY:
        for fn in FILES:
            out = json.dumps(DATA[fn], ensure_ascii=False,
                             indent=2) + "\n"
            if (ROOT / fn).read_text(encoding="utf-8") != out:
                (ROOT / fn).write_text(out, encoding="utf-8")
                counts[f"file_written_{fn}"] += 1
    print("guards before:", before)
    print("guards after: ", after)
    print("counts:", dict(sorted(counts.items())))
    by_field = collections.Counter(f for _p, f in changes)
    print(f"slots changed: {len(changes)} {dict(by_field)}")
    for path, field in changes:
        print(f"  {field}: {path}")
    for w in warnings:
        print("WARNING:", w)


if __name__ == "__main__":
    main()
