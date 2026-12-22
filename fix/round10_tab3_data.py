#!/usr/bin/env python3
"""Round-10 tab3 DATA fixes for academic-v2.json (branch fix/language-lab-academic-v2).

Scope (parent tasks, 2026-12-21 round5 tab3 DATA + check-fixer supplement):
  A key-phrase fragments in frame/words (function-word, adjective-noun,
    modal, clause-introducer, gerund-object endings) extended to complete
    verbatim phrases; structure/formula synced.
  B assembly chunk cuts mid-phrase/clause (prep|relative, adj-noun,
    conjunction ending, adj coordination, gerund object, participle+prep,
    coordination NP) re-chunked by boundary shift/merge; hand re-chunks
    for the exact sampled records. Movable chunks untouched; precedence
    rebuilt (sequential excluding movable, verified corpus-wide).
  C cloze hint POS mismatches (narrow verb hinted adjective x2, Learning
    gerund subject hinted noun modifier) + truncated hint quotes completed.
  D pre-existing cue mismatch 2026 de39 b2s1 / de79 b2_six_p_detail aligned
    to academic EN.  E 2026 de112 b2s2 truncated idea completed.
  F supplement: because [ba/hai lý do] -> because [mệnh đề lý do: ... lý do
    song song] (de151 + 4 same-pattern), de44 determine-which baked pattern
    and de52 decide when/where duplicate segments cleaned.
  G check-fail repair: movable remap after re-chunking is per-group (the
    first run assigned every movable chunk to every group, duplicating ids
    in 6 two-group records; repair_movable_duplicates restores each group
    to the chunk its variant text names), and R6 no longer swallows a
    by+V-ing means adjunct into the preceding chunk (2025 de8 b2s1
    "academic learning | by improving concentration and classroom
    readiness" is hand-restored; it was the 34th by-gerund derived movable).
Edits academic-v2.json only. No source 2025/2026, no language-lab.js/check.js.
Idempotent: fixed phrases no longer match fragment categories; assembly
rules no longer match re-chunked boundaries; hand/exact fixes are no-ops
once applied. Verify by rerun + md5.
Run: python3 fix/round10_tab3_data.py
"""
import collections
import json
import re
from pathlib import Path

import re
DET=set("the a an this that these those its their his her our your my each every any some no another other such".split())
PREP=set("of to for with on in at from by into through over under between against without within upon about as than toward towards onto among across behind beyond per via until".split())
MODAL=set("can could will would should must may might shall cannot is are was were be been being has have had do does did".split())
CLAUSE=set("that who whom which what when where while whether how why".split())
ADJ=set("""public digital lasting everyday poor real healthy unhealthy social local global personal academic
financial national international environmental alternative different limited repeated stable violent greater wider
healthier idealised promising enforced several individual educational technological main major minor central
general special specific certain available responsible necessary essential important difficult easy hard strong
weak high low long short full free open clear safe secure regular direct indirect formal informal practical
technical political economic cultural natural physical mental emotional professional traditional modern urban
rural domestic foreign private vulnerable illegal cosmetic optional artistic reasonable improved comprehensive
affluent disadvantaged discretionary portable excessive resource-intensive animal additional nutritional extreme
flexible short-term influential continuing medical new young old good bad better best worse worst first last
next previous early late recent current future present past whole single double common rare frequent serious
severe mild slight major minor significant substantial considerable modest narrow broad wide deep shallow
thick thin heavy light bright dark quiet loud soft rough smooth sharp blunt sweet bitter fresh stale clean
dirty rich poor wealthy busy calm active passive creative productive effective efficient reliable accurate
precise exact correct wrong true false certain uncertain likely unlikely possible impossible necessary
unnecessary useful useless valuable worthless harmful harmless dangerous safe risky secure insecure
independent dependent responsible irresponsible aware unaware capable incapable willing unwilling ready
prepared suitable unsuitable appropriate inappropriate relevant irrelevant similar dissimilar equal unequal
superior inferior senior junior internal external upper lower inner outer front back top bottom left right
human animal plant solar lunar coastal inland offshore online offline indoor outdoor""".split())
NOUN_NOT_ADJ=set("activity policy family library journey identity authority security capacity literacy hospital animal general several central local social public digital personal national international environmental financial academic political economic cultural natural physical mental emotional professional traditional modern urban rural domestic foreign private".split())
# al/ic etc suffix adj, excluding noun endings
def is_adj(w):
    if w in ADJ: return True
    if w.endswith(('ive','ous','ful','less','able','ible','ary','ory')): return True
    if w.endswith('al') and w not in ('animal','hospital','general','several','central','local','social','public','digital','personal','national','international','environmental','financial','academic','political','economic','cultural','natural','physical','mental','emotional','professional','traditional','modern','urban','rural','domestic','foreign','private','arrival','approval','refusal','survival','proposal','removal','renewal','denial','trial','material','potential','essential','crucial','initial','official','commercial','industrial','residential','influential','substantial','considerable'): return True
    if w.endswith('ic') and w not in ('public','music','traffic','topic','logic','magic','basic','classic','specific','scientific','economic','politic'): return True
    return False
FUNC=DET|PREP|MODAL|CLAUSE|set("and or but nor rather almost nearly very more most less least so only also even still not".split())
KEEP_EXACT=set("""fit in|move on|fall behind|sleep less|drive less|matters more|matter more|compete more|spend more|
outlives another|reinforce each other|express who they are|work hard|commercial incentive|online portal|
explain the proposal|needs to have|heavily depend on|what their money is paying for|schooling until 18|
until 18|mainly positive|mainly negative|remain essential|remains essential|too simplistic|better able|
leave pupils physically restless|remains valuable|remain valuable|are limited|is limited|not discretionary|
more beneficial|more sustainable|more practical|likely rather than merely possible|directly observable|
commercially viable|primarily educational|education remains central|not inherently negative|separate meal|
becomes unavoidable|mainly positive|mainly negative|largely positive|seems desirable|social approval|
primarily responsible|negotiate turning traffic|revisit detailed material|crowded timetable|a harder topic|
divided by moving traffic|make useful products available|make automated errors traceable|decide what work is necessary|
proves useful|research is genuinely useful|detect a weak signal|family influence remains fundamental|
believe libraries remain valuable|hosting major sporting events is expensive|host only a handful|
trend is positive|time required for dangerous|discussing a story|distinguish a weak signal|a faint signal|
national survival|new vocabulary|make overtime effectively compulsory|dependent relative|likely total|
new appeal|follow a story|entire network free|previously thought promising|conformity is enforced|
gaps in family memory|family history|results are public|spare parts are unavailable|arts also convey moral|
arts remain uniquely able|often require continuing medical|remains physically active|draws on a local story|
did not choose to drive|advantages of universal ownership greater|disadvantages of universal ownership greater|
make the visit enjoyable|making visits enjoyable|primarily responsible|social approval|separate meal|
history remains valuable|believe studying history remains essential|studying history remains valuable|
neither possible nor desirable|family needs vary|content matters more|job satisfaction matters more|
positive only when|move on|reinforce each other|decide how it is cared for|spend more on|
extend well beyond|extends the benefit beyond|take their cues from|make high-stakes decisions without""".replace("\n","").split("|"))
def category(w,en):
    toks=re.findall(r"[A-Za-z][A-Za-z'-]*|\d+",w)
    if not toks: return None
    last=toks[-1].lower()
    m=re.search(r'(?<![A-Za-z])'+re.escape(w)+r'(?![A-Za-z])',en,re.I)
    if not m: return 'notfound'
    after=en[m.end():]
    mm=re.match(r"\s+([A-Za-z][A-Za-z'-]*|\d+)",after)
    nxt=mm.group(1).lower() if mm else '(end)'
    if w.lower() in KEEP_EXACT: return None
    if nxt=='(end)': return None
    if last in DET: return 'det'
    if last in PREP: return 'prep'
    if last in MODAL: return 'modal'
    if last in CLAUSE: return 'clause'
    if last in ('rather','almost','even','also','only','more','less','most','very','not','and','or','but'): return 'advconj'
    if re.search(r'\b(by|through|without|while|before|after|instead of|rather than|for) [A-Za-z-]+ing$',w,re.I) and nxt not in ('and','to','in','for','with','before','after','.',','): return 'gerund'
    if len(toks)>=2 and is_adj(last) and nxt not in FUNC: return 'adj'
    return None
FUNC |= set("because although though unless whereas before after since if when while whenever wherever".split())
import re as _re
KEEP_PATTERNS=[_re.compile(p,_re.I) for p in [r'\b(trust|rely on) (each other|one another)$',r'\bpass .* on$',r'\bfall behind$',r'\bfalls through$',r'\bphase in$',r'\bfit in$',r'\bmove on$',r'\b(matter|matters|compete|influences people|matter) more$',r'\b(sleep|drive) less$',r'\boutlives another$',r'\breinforce each other$']]
_orig_category=category
def category(w,en):
    if any(p.search(w) for p in KEEP_PATTERNS): return None
    return _orig_category(w,en)
_prev_category=category
def category(w,en):
    c=_prev_category(w,en)
    if c: return c
    if _re.search(r'\b(becoming|than|without) [A-Za-z-]+ly$',w,_re.I):
        m=_re.search(r'(?<![A-Za-z])'+_re.escape(w)+r'(?![A-Za-z])',en,_re.I)
        if m and _re.match(r"\s+[A-Za-z]",en[m.end():]): return 'advend'
    return None

CONJ=set("and or but nor yet so".split())
SUB=set("because although though unless whereas before after since if when while whenever wherever that who which whom what how whether where why".split())
ADV=set("also often always usually sometimes rarely never still already just only even almost nearly very quite rather too more most less least well badly quickly slowly carefully easily hardly scarcely mainly largely generally particularly especially therefore however moreover furthermore nevertheless nonetheless instead meanwhile otherwise finally first second third".split())
VERBS=set("""is are was were be been being has have had do does did can could will would should must may might shall cannot
argue argues argued say says said claim claims believe believes think thinks show shows shown suggest suggests indicate indicates
mean means make makes made take takes took give gives gave get gets got see sees saw know knows known find finds found
help helps helped allow allows allowed enable enables require requires required need needs needed provide provides provided
support supports supported improve improves improved reduce reduces reduced increase increases increased create creates created
develop develops developed build builds built offer offers offered lead leads led cause causes caused produce produces produced
bring brings brought keep keeps kept leave leaves left remain remains remained become becomes became seem seems seemed
appear appears appeared tend tends tended depend depends depended rely relies relied focus focuses focused work works worked
live lives lived play plays played learn learns learned teach teaches taught study studies studied use uses used choose chooses
pay pays paid spend spends spent save saves saved earn earns earned gain gains gained achieve achieves achieved reach reaches
face faces faced meet meets met receive receives received accept accepts accepted reject rejects rejected prefer prefers
consider considers considered regard regards regarded view views viewed treat treats treated judge judges judged value values
protect protects protected prevent prevents prevented avoid avoids avoided encourage encourages encouraged promote promotes
ensure ensures ensured maintain maintains maintained control controls controlled manage manages managed handle handles
address addresses addressed tackle tackles tackled solve solves solved explain explains explained describe describes
discuss discusses discussed examine examines examined assess assesses assessed evaluate evaluates evaluated compare compares
identify identifies identified recognise recognises recognized recognize recognizes understand understands understood
remember remembers remembered forget forgets forgot imagine imagines imagined expect expects expected hope hopes hoped
wish wishes wished want wants wanted like likes liked love loves loved hate hates hated enjoy enjoys enjoyed
start starts started begin begins began continue continues continued stop stops stopped finish finishes finished
try tries tried attempt attempts attempted manage manages managed fail fails failed succeed succeeds succeeded
happen happens happened occur occurs occurred exist exists existed arise arises arose result results resulted
follow follows followed precede precedes preceded include includes included involve involves involved contain contains
consist consists consisted comprise comprises comprised represent represents represented reflect reflects reflected
affect affects affected influence influences influenced determine determines determined decide decides decided
choose chooses chose select selects selected pick picks picked prefer prefers preferred""".split())
def tokens_after(en,end):
    rest=en[end:]
    toks=[]; pos=0
    for m in re.finditer(r"([A-Za-z][A-Za-z'-]*|\d+(?:\.\d+)?)([,;:])?",rest):
        between=rest[pos:m.start()]
        if any(ch in between for ch in ',;:.!?()\"“”'): break
        toks.append((m.group(1),m.group(2) or ''))
        pos=m.end()
        if m.group(2): break
        if len(toks)>=10: break
    return toks
def is_verb(w): return w.lower() in VERBS or w.lower().endswith(('ed','ing')) and w.lower() not in ADJ
def add_np(toks,i=0,maxn=4):
    out=[]
    while i<len(toks) and len(out)<maxn:
        w=toks[i][0]; lw=w.lower()
        if lw in CONJ or lw in SUB or lw in PREP: break
        out.append(w); i+=1
        if toks[i-1][1]: break
        if lw not in DET and not is_adj(lw) and lw not in ADV and not lw.endswith("'s") and '-' not in lw and not lw.endswith('ing'):
            # noun reached; maybe compound noun next
            if i<len(toks) and len(out)<maxn:
                nw=toks[i][0].lower()
                if nw not in CONJ and nw not in SUB and nw not in PREP and nw not in DET and not is_adj(nw) and nw not in VERBS and nw not in ADV and nw not in ('rather','than') and not nw.endswith('ly'):
                    # peek token after next: if prep/conj/punct/verb, compound
                    after=toks[i+1][0].lower() if i+1<len(toks) else ''
                    if i+1>=len(toks) or toks[i][1] or after in CONJ|SUB|PREP|VERBS or after.endswith('ly'):
                        out.append(toks[i][0]); i+=1
            break
    return out,i
def extend(w,en,cat):
    m=re.search(r'(?<![A-Za-z])'+re.escape(w)+r'(?![A-Za-z])',en,re.I)
    if not m: return w
    toks=tokens_after(en,m.end())
    if not toks: return w
    added=[]
    if cat=='adj':
        added,_=add_np(toks,0,3)
        # add_np may add compound; limit: if first token noun and second verb-like handled
    elif cat in ('det','prep','gerund'):
        if toks[0][0].lower() in ('which','who','whom','where','when','how','whether','what'):
            added=[toks[0][0]]
            rest,_=add_np(toks,1,3); added+=rest
            # add verb if next
            j=len(added)
            if j<len(toks) and toks[j][0].lower() in VERBS|MODAL: added.append(toks[j][0])
        elif toks[0][0].lower().endswith('ing'):
            added=[toks[0][0]]
            rest,_=add_np(toks,1,3); added+=rest
        elif toks[0][0].lower() in PREP:
            added=[toks[0][0]]
            rest,_=add_np(toks,1,3); added+=rest
        elif toks[0][0].lower() in ('they','it','he','she','we','you','i','there','this','that'):
            added=[toks[0][0]]
            if len(toks)>1: added.append(toks[1][0])
        else:
            added,_=add_np(toks,0,4)
    elif cat=='modal':
        i=0
        while i<len(toks) and toks[i][0].lower() in ADV|{'not','also','often','always','usually','sometimes','rarely','never','still','already','just','only','even','therefore','then','now','clearly','truly','really','highly','extremely','relatively','fairly','almost','nearly','increasingly','mainly','largely','generally','particularly','especially'}:
            added.append(toks[i][0]); i+=1
        if i<len(toks):
            added.append(toks[i][0]); i+=1
            # object NP / predicative adj / to-infinitive
            if i<len(toks):
                lw=toks[i][0].lower()
                if lw=='to' and i+1<len(toks): added+= [toks[i][0],toks[i+1][0]]
                elif lw in DET or is_adj(lw):
                    rest,_=add_np(toks,i,3); added+=rest
                elif lw not in PREP|CONJ|SUB and not lw.endswith('ly'):
                    rest,_=add_np(toks,i,2); added+=rest
    elif cat=='clause':
        # subject + verb
        if toks[0][0].lower() in ('they','it','he','she','we','you','i','there','this','that','these','those','some','many','most','all','both','each','every','any','no','one','two','people','students','children','parents','teachers','governments','companies','residents','workers','users','readers','drivers','patients','visitors','customers','members','leaders','candidates','teenagers','adults','individuals','families','communities','countries','schools','libraries','businesses','organisations','organizations'):
            added=[toks[0][0]]; i=1
            if i<len(toks) and is_adj(toks[i][0].lower()): added.append(toks[i][0]); i+=1
        else:
            added,i=add_np(toks,0,3)
        if i<len(toks) and (toks[i][0].lower() in VERBS|MODAL|ADV or toks[i][0].lower().endswith(('s','ed'))):
            added.append(toks[i][0]); i+=1
            if i<len(toks) and toks[i][0].lower() in MODAL|VERBS:
                added.append(toks[i][0]); i+=1
    elif cat=='advconj':
        last=w.split()[-1].lower()
        if last=='rather':
            if toks[0][0].lower()=='than':
                added=['than']
                if len(toks)>1 and toks[1][0].lower() in PREP:
                    added.append(toks[1][0]); rest,_=add_np(toks,2,3); added+=rest
                elif len(toks)>1 and toks[1][0].lower().endswith('ly'):
                    added.append(toks[1][0])
                    if len(toks)>2: added.append(toks[2][0])
                    rest,_=add_np(toks,3,2); added+=rest
                else:
                    rest,_=add_np(toks,1,3); added+=rest
            else: added,_=add_np(toks,0,2)
        elif last in ('and','or','but'):
            added,_=add_np(toks,0,3)
            if not added and toks: added=[toks[0][0]]
        elif last in ('even','also','only','almost','not','very','more','less','most'):
            # add up to 3 tokens stopping punct/conj
            if toks and toks[0][0].lower() in SUB:
                added=[toks[0][0]]
                rest,i=add_np(toks,1,3); added+=rest
                if i<len(toks) and toks[i][0].lower() in VERBS|MODAL: added.append(toks[i][0])
            else:
                for t,p in toks[:3]:
                    if t.lower() in CONJ or t.lower() in SUB: break
                    added.append(t)
                    if p: break
        else:
            added=[toks[0][0]]
    elif cat=='advend':
        added=[toks[0][0]]
        if toks[0][0].lower().endswith('ing'):
            rest,_=add_np(toks,1,2); added+=rest
    if not added: return w
    return w+' '+' '.join(added)

OVERRIDE={
 'human development by performing':'support human development',
 'environmental damage by making':'reduce some environmental damage',
 'political leaders leaves almost':'a film centred on political leaders',
 'reduce inequality by giving':'reduce inequality',
 'method for deciding':'method for deciding when that verdict is absent',
 'cyclist cannot control how':'cyclist cannot control how closely a vehicle overtakes',
 'school until':'remain at school until the age of 18',
 'skills that firms':'skills that firms can use',
 'where public investment':'where public investment is most needed',
 'whether crime-prevention tools':'whether crime-prevention tools and legal safeguards can keep pace',
 'little idea how institutions':'little idea how institutions or neighbours could respond',
 'disagree that perceived lack of aptitude':'disagree that perceived lack of aptitude is a reason',
 'reveal how candidates':'reveal how candidates think',
 'largely agree that everyone':'largely agree that everyone should be vegetarian',
 'whether shops selling affordable food':'whether shops selling affordable food are within reach',
 'Learning how previous generations':'Learning how previous generations lived',
 'observed that leadership':'leadership positions in organisations',
 'school that funds':'school that funds several low-pressure sports clubs',
 'largely agree that reducing':'reducing the income gap',
 'In units where carrying':'carrying heavy equipment or rescuing colleagues is essential',
 'When gaming repeatedly displaces':'When gaming repeatedly displaces sleep',
 'main format where portability':'main format where portability, search and rapid access matter',
 'Understanding how policies':'Understanding how policies, borders and social attitudes developed',
 'positive only when':'positive only when competition remains bounded',
 'that scientific measurement':'scientific measurement alone does not convey',
 'If workers expect the':'If workers expect the state to replace most of their income',
}
KEEP_ORIGINAL=set("""Those who see artistic ability as developable|Those who value film and video for history|
Those who see housing as a fundamental right|work ethic|continued value for learning|
recognised alternative|added solely for sightseeing""".replace("\n","").split("|"))
TRANS=set("pay visit give gives show make makes limit improve strengthen pursue represent receive prioritise operate relying treat afford borrow examine handle address tackle solve explain describe discuss assess evaluate compare identify understand remember imagine expect start begin continue try attempt produce bring keep leave protect prevent avoid encourage promote ensure maintain control manage achieve reach face meet accept reject prefer consider regard view judge value develop build offer lead cause create reduce increase support provide require enable allow help find know see get take use choose spend save earn gain teach learn study play live work focus depend rely tend appear seem become remain follow include involve contain reflect affect influence determine decide select pick widen narrow broaden deepen strengthen weaken lengthen shorten raise lower lift drop push pull carry hold set put place move turn open close start stop finish complete prepare plan design organise organize arrange conduct perform carry undertake implement introduce establish found create form shape influence affect impact damage harm benefit threaten endanger protect preserve conserve restore repair replace remove eliminate reduce increase expand extend limit restrict control regulate monitor supervise oversee manage administer govern lead direct guide teach train educate inform advise warn remind persuade convince encourage discourage prevent allow permit enable require force compel oblige invite ask tell show teach give offer provide supply deliver send bring take fetch carry transport transfer shift move relocate migrate travel visit tour explore discover invent design build construct manufacture produce create develop improve enhance upgrade update modernise modernize reform transform convert adapt adjust modify change alter revise edit rewrite translate interpret explain describe define illustrate demonstrate prove confirm verify check test measure calculate estimate predict forecast anticipate expect imagine suppose assume believe think know understand realise realize recognise recognize remember forget recall notice observe see hear feel smell taste touch listen watch look seem appear sound remain stay become grow turn prove".split())
EXTRA_ADJ=set("targeted paid polished brief same deeper outside screen teacher car payment combined senior junior".split())
def next_toks(cur,en):
    m=re.search(r'(?<![A-Za-z])'+re.escape(cur)+r'(?![A-Za-z])',en,re.I)
    return tokens_after(en,m.end()) if m else []
def incomplete_extend(cur,en):
    toks=next_toks(cur,en)
    if not toks: return None
    low=cur.lower(); words=low.split()
    # H1 that/whether/how/where + subject, no verb after marker
    for marker in (' that ',' whether ',' how ',' where ',' when '):
        if marker in ' '+low+' ':
            after=low.rsplit(marker.strip(),1)[-1].split()
            if after and not any(w in VERBS or w in MODAL for w in after):
                added=[]
                for t,p in toks[:5]:
                    added.append(t)
                    if t.lower() in VERBS or t.lower() in MODAL:
                        # add following verb/object short
                        idx=len(added)
                        if idx<len(toks) and toks[idx][0].lower() in VERBS|MODAL|DET or (idx<len(toks) and is_adj(toks[idx][0].lower())):
                            rest,_=add_np(toks,idx,2); added+=rest
                        break
                    if p: break
                if added: return cur+' '+' '.join(added)
    # H3/H4 adj/possessive/compound ending
    last=words[-1].strip('.,')
    if last in EXTRA_ADJ or last.endswith("'s") or (is_adj(last) and toks[0][0].lower() not in PREP|CONJ|SUB|VERBS):
        rest,_=add_np(toks,0,2)
        if rest: return cur+' '+' '.join(rest)
    # H2 transitive verb ending
    if last in TRANS:
        if toks[0][0].lower() in DET or is_adj(toks[0][0].lower()) or toks[0][0].lower() not in PREP|CONJ|SUB:
            rest,_=add_np(toks,0,3)
            if rest: return cur+' '+' '.join(rest)
    # H5 give + person
    if len(words)>=2 and words[-2] in ('give','gives','given','offer','offers','provide','provides','show','shows','teach','teaches') and last in ('adults','children','people','students','teenagers','workers','residents','users','everyone','them','him','her','us'):
        rest,_=add_np(toks,0,3)
        if rest: return cur+' '+' '.join(rest)
    return None
def fix_phrase(w,en):
    if w == 'Some people argue that' and 'rapid development of communication technology' in en:
        return 'the rapid development of communication technology'
    if w == 'I largely agree that' and 'reducing the income gap by raising' in en:
        return 'reducing the income gap'
    if w in OVERRIDE: return OVERRIDE[w]
    if w in KEEP_ORIGINAL: return w
    cur=w
    m=re.match(r'^(?:Some people argue|I (?:largely|completely) agree|argue|completely agree|largely agree) that (.+?) is$',cur)
    if m and len(cur.split())>9:
        return m.group(1)
    for _ in range(6):
        m=re.match(r'^(?:Some people argue|I (?:largely|completely) agree|argue|completely agree|largely agree) that (.+?) is$',cur)
        if m and len(cur.split())>9:
            return m.group(1)
        c=category(cur,en)
        if c and c!='notfound':
            nxt=extend(cur,en,c)
            if nxt!=cur and len(nxt.split())<=12:
                cur=nxt; continue
        nxt=incomplete_extend(cur,en)
        if nxt and nxt!=cur and len(nxt.split())<=12:
            cur=nxt; continue
        break
    return cur

# ---------------- A: key-phrase fragments ----------------
def fix_words_and_frame(slot, tab3, counts):
    en = slot["en"]
    changed = {}
    new_words = []
    for w in slot["words"]:
        c = category(w, en)
        if (c and c != "notfound" and w not in KEEP_ORIGINAL) or w in OVERRIDE or (w in ('Some people argue that','I largely agree that') and fix_phrase(w, en) != w and category(w, en)):
            nw = fix_phrase(w, en)
            if nw != w:
                changed[w] = nw
                counts["A_words_fixed"] += 1
                new_words.append(nw)
                continue
        new_words.append(w)
    # dedupe preserving order (extension may collide with another cue)
    seen = set(); dedup = []
    for w in new_words:
        if w.lower() not in seen:
            seen.add(w.lower()); dedup.append(w)
    slot["words"] = dedup
    for old, new in changed.items():
        if old in slot["structure"]:
            slot["structure"] = slot["structure"].replace(old, new)
            counts["A_structure_synced"] += 1
        if tab3 and old in tab3["formula"]:
            tab3["formula"] = tab3["formula"].replace(old, new)
            counts["A_formula_synced"] += 1
    # frame key phrase not in words (defensive)
    for field_owner, field in ((slot, "structure"), (tab3, "formula") if tab3 else (None, None)):
        if not field_owner:
            continue
        m = re.search(r"cụm then chốt: (.+?)\.?$", field_owner[field])
        if m:
            kp = m.group(1).rstrip(".")
            c = category(kp, en)
            if c and c != "notfound" and kp not in KEEP_ORIGINAL and kp not in changed:
                nw = fix_phrase(kp, en)
                if nw != kp:
                    field_owner[field] = field_owner[field].replace(kp, nw)
                    counts["A_frame_only_fixed"] += 1
    return changed

# ---------------- C: cloze hint POS + quote completion ----------------
def fix_cloze_hint(slot, tab3, counts):
    if not tab3 or not tab3.get("cloze"):
        return
    cloze = tab3["cloze"]; en = slot["en"]; hint = cloze["hintVi"]
    span = cloze["span"]["text"]
    # exact POS mismatches found by corpus scan
    if span == "narrow" and "narrow the results" in en and hint.startswith("Tính từ"):
        cloze["hintVi"] = "Động từ kết hợp với “the results” trong câu mẫu."
        counts["C_pos_fixed"] += 1; return
    if span == "Learning" and hint.startswith("Danh từ bổ nghĩa"):
        cloze["hintVi"] = "Động từ dạng V-ing làm chủ ngữ, kết hợp với “local customs” trong câu mẫu."
        counts["C_pos_fixed"] += 1; return
    # quote completion: quoted phrase after the span that is itself a fragment
    def repl(m):
        q = m.group(1)
        if len(q.split()) < 2:
            return m.group(0)
        idx = en.lower().find(q.lower(), cloze["span"]["end"])
        if idx < 0:
            return m.group(0)
        c = category(q, en)
        QUOTE_OVERRIDE = {"on how": "on how to measure the same outcome",
                          "on without understanding": "on without understanding why the issue mattered",
                          "late into": "late into the evening"}
        if q in QUOTE_OVERRIDE and QUOTE_OVERRIDE[q] in en:
            counts["C_quote_fixed"] += 1
            return "“" + QUOTE_OVERRIDE[q] + "”"
        if c and c != "notfound" and q not in KEEP_ORIGINAL:
            # trim dangling tail if the remaining quote is a complete phrase
            trimmed = q
            while len(trimmed.split()) >= 2 and category(trimmed, en):
                cand = trimmed.rsplit(None, 1)[0]
                if category(cand, en) and cand.split()[-1].lower() not in FUNC | ADV:
                    break
                trimmed = cand
            if trimmed != q and not category(trimmed, en):
                counts["C_quote_fixed"] += 1
                return "“" + trimmed + "”"
            nq = fix_phrase(q, en)
            if nq != q and len(nq.split()) <= 7:
                counts["C_quote_fixed"] += 1
                return "“" + nq + "”"
        # quote ending in determiner/adjective with noun following in en
        last = q.split()[-1].lower()
        after = en[idx + len(q):]
        mm = re.match(r"\s+([A-Za-z][A-Za-z'-]*)", after)
        if mm and (last in DET or is_adj(last)) and mm.group(1).lower() not in PREP | CONJ | SUB | MODAL | VERBS | ADV:
            counts["C_quote_fixed"] += 1
            return "“" + q + " " + mm.group(1) + "”"
        return m.group(0)
    cloze["hintVi"] = re.sub(r"“([^”]+)”", repl, hint)

# ---------------- B: assembly re-chunking ----------------
FALSE_ADJ_LAST = set("""give receive drive perspective activity policy family library journey identity
authority security capacity literacy hospital animal nevertheless laboratory past timetable possible
available aggressive real open near alternative early long vulnerable accountable visible elective
reveal arrive live present correct disadvantaged nevertheless""".split())
PRED_PREV = set("""is are was were be been being become becomes became remain remains remained seem seems
seemed appear appears feel feels look looks sound sounds stay stays kept keep keeps make makes made
falls fall fell grow grows grew turn turns prove proves very more most less least too so quite rather
increasingly mainly largely generally particularly especially undeniably clearly truly really highly
extremely relatively fairly pretty almost nearly just only even still already also often always usually
sometimes rarely never not no longer much far well badly quickly slowly carefully easily hardly scarcely
therefore however moreover furthermore nevertheless nonetheless instead meanwhile otherwise finally first
second third and or but nor yet because although though unless whereas before after since if when while
whenever wherever that who which whom what how whether where why""".split())
NOUN_MODIFIER_LAST = set("""keyword driver supply art bundle household zero skin annually given routine
public sharp environmental common domestic frequent adaptive new global strong practical additional
meaningful national international wider poor successive ordinary workable dependable weak substantial
regular better distinctive personal custodial possible""".split())

def ctoks(text):
    return re.findall(r"[A-Za-z][A-Za-z'-]*|\d+", text)

def rebuild(part):
    ids = [c["id"] for c in part["chunks"]]
    mov = set(x for g in part.get("movable", []) for x in g["ids"])
    part["precedence"] = [[ids[i], ids[i + 1]] for i in range(len(ids) - 1)
                          if ids[i] not in mov and ids[i + 1] not in mov]

def _norm_variant_text(text):
    return re.sub(r"\s+", " ", str(text or "").strip().strip(",;").strip()).lower()

def repair_movable_duplicates(part, counts):
    """Restore movable groups whose ids were duplicated across groups.

    First round-10 run assigned every movable chunk to every group, so a
    two-group part (front + final chunk) ended with ids [c1, cN] in both
    groups while each group's variant text still named its own chunk.
    Reassign each such group to the single chunk its variant initial/final
    text matches; leave anything ambiguous untouched so check.js fails
    loudly instead of blessing a guess. Idempotent: no duplicates, no-op.
    """
    groups = part.get("movable", []) or []
    flat = [cid for g in groups for cid in g.get("ids", [])]
    if len(flat) == len(set(flat)):
        return False
    by_id = {c["id"]: c for c in part["chunks"]}
    changed = False
    for g in groups:
        variants = g.get("variants", {}) or {}
        variant_texts = set()
        for v in variants.values():
            if isinstance(v, dict):
                variant_texts.update(_norm_variant_text(v.get(k))
                                     for k in ("initial", "final"))
        matches = [cid for cid in g.get("ids", [])
                   if cid in by_id
                   and _norm_variant_text(by_id[cid]["text"]) in variant_texts]
        if len(matches) == 1 and g.get("ids") != matches:
            g["ids"] = matches
            if variants:
                g["variants"] = {matches[0]: next(iter(variants.values()))}
            changed = True
    if changed:
        counts["B_movable_duplicate_repaired"] += 1
        rebuild(part)
    return changed

def fix_assembly_part(part, counts, where):
    """Apply boundary rules; return True if changed. Movable chunks untouched."""
    # Per-group movable identity, captured before any re-chunking: each
    # group keeps exactly its own chunk(s) through renumbering.
    movable_groups = []
    for g in part.get("movable", []) or []:
        objs = []
        for cid in g.get("ids", []):
            chunk = next((c for c in part["chunks"] if c["id"] == cid), None)
            if chunk is not None:
                variant = (g.get("variants", {}) or {}).get(cid)
                objs.append((chunk, variant))
        movable_groups.append(objs)
    movable_objs = set(id(c) for objs in movable_groups for c, _ in objs)
    changed_any = False
    for _round in range(8):
        chunks = part["chunks"]
        applied = False
        for i in range(len(chunks) - 1):
            a, b = chunks[i], chunks[i + 1]
            if id(a) in movable_objs or id(b) in movable_objs:
                continue
            at, bt = ctoks(a["text"]), ctoks(b["text"])
            if not at or not bt:
                continue
            last, first = at[-1].lower(), bt[0].lower()
            rule = None
            # R1 prep | which/where/who
            if last in PREP and first in ("which", "where", "who") and len(at) >= 2:
                # move prep word (preserve trailing comma on a? a ends with prep, no comma)
                prep_word = a["text"].rsplit(None, 1)[-1]
                a["text"] = a["text"][: -len(prep_word)].rstrip()
                b["text"] = prep_word + " " + b["text"]
                if b["role"] in ("relative_clause", "part", "complement"):
                    b["role"] = "relative_clause"
                rule = "B_prep_relative"
            # R3 and/or ending -> move conjunction to next chunk
            elif last in ("and", "or") and not a["text"].rstrip().endswith(",") \
                    and first not in ("for", "where", "when", "because", "which", "without",
                                      "to", "in", "by", "whereas", "if", "although"):
                conj = a["text"].rsplit(None, 1)[-1]
                a["text"] = a["text"][: -len(conj)].rstrip()
                b["text"] = conj + " " + b["text"]
                rule = "B_conj_ending"
            # R4 adj | and/or + adj + noun (attributive coordination): merge b into a
            elif is_adj(last) and first in ("and", "or") and len(bt) >= 3 \
                    and is_adj(bt[1].lower()) and bt[2].lower() not in VERBS | MODAL \
                    and a["text"][-1] not in ",;:" \
                    and (len(at) < 2 or at[-2].lower() not in PRED_PREV) \
                    and len(chunks) > 3:
                a["text"] = a["text"] + " " + b["text"]
                del chunks[i + 1]
                rule = "B_adj_coordination"
            # R2 adj/noun-modifier | noun head: move NP head from b into a
            elif (is_adj(last) or last in NOUN_MODIFIER_LAST or last == "such") \
                    and last not in FALSE_ADJ_LAST \
                    and a["text"][-1] not in ",;:" \
                    and (len(at) < 2 or at[-2].lower() not in PRED_PREV) \
                    and first not in PREP | DET | MODAL | VERBS | CONJ | SUB | \
                        {"i", "they", "it", "he", "she", "we", "you", "there", "this",
                         "that", "these", "those", "even", "rather", "so", "then",
                         "before", "after", "near", "instead", "whose"} \
                    and not first.endswith("ly"):
                # take NP head tokens from b: adj*/noun until verb/modal/prep/conj/comma
                words_b = b["text"].split()
                take = 0
                for j, wtok in enumerate(words_b[:3]):
                    wl = wtok.strip(",;:").lower()
                    if j > 0 and (wl in VERBS | MODAL | PREP | CONJ | SUB):
                        break
                    take += 1
                    if wtok.endswith((",", ";", ":")):
                        break
                    if not is_adj(wl) and wl not in DET:
                        # noun reached; compound noun next?
                        if j + 1 < len(words_b):
                            nw = words_b[j + 1].strip(",;:").lower()
                            after = words_b[j + 2].strip(",;:").lower() if j + 2 < len(words_b) else ""
                            if nw not in VERBS | MODAL | PREP | CONJ | SUB | DET and not is_adj(nw) \
                                    and (j + 2 >= len(words_b) or after in VERBS | MODAL | PREP | CONJ | SUB):
                                take += 1
                        break
                if take:
                    moved = " ".join(words_b[:take])
                    rest = " ".join(words_b[take:])
                    a["text"] = a["text"] + " " + moved
                    if rest:
                        b["text"] = rest
                    elif len(chunks) > 3:
                        del chunks[i + 1]
                    else:
                        # would drop below 3 chunks: revert
                        a["text"] = a["text"][: -len(moved)].rstrip()
                        continue
                    rule = "B_adj_noun"
            # R5 non-finite gerund | object NP: move object NP into a
            elif last.endswith("ing") and len(at) >= 2 and at[-2].lower() not in \
                    ("are", "is", "was", "were", "be", "been", "being", "am") \
                    and first in DET and a["role"] in ("part", "complement", "main_clause",
                                                       "adverbial", "that_clause", "subordinate_clause"):
                words_b = b["text"].split()
                take = 0
                for j, wtok in enumerate(words_b[:4]):
                    wl = wtok.strip(",;:").lower()
                    if j > 0 and (wl in VERBS | MODAL | PREP | CONJ | SUB):
                        break
                    take += 1
                    if wtok.endswith((",", ";", ":")):
                        break
                    if j > 0 and not is_adj(wl) and wl not in DET:
                        break
                if take and take < len(words_b):
                    moved = " ".join(words_b[:take])
                    # only if remainder starts with verb/modal/conj (merged clause) or is empty-ish
                    rest_first = words_b[take].strip(",;:").lower() if take < len(words_b) else ""
                    if rest_first in VERBS | MODAL | CONJ | SUB or rest_first.endswith("s"):
                        a["text"] = a["text"] + " " + moved
                        b["text"] = " ".join(words_b[take:])
                        rule = "B_gerund_object"
            # R6 participle/gerund | prep phrase + main verb: move prep phrase into a.
            # Never swallow a by+V-ing means adjunct ("academic learning |
            # by improving concentration and classroom readiness"): it is a
            # complete adverbial chunk (and a derived movable), not the
            # participle's prep complement; "learning" there is a noun.
            elif (last.endswith("ed") or last.endswith("ing") or last in
                  ("built", "centred", "focused", "based", "aimed", "used", "held", "formed",
                   "combined", "informed", "reserved", "dissatisfied", "according")) \
                    and first in PREP and a["role"] in ("part", "complement", "main_clause",
                                                         "relative_clause", "prepositional_phrase",
                                                         "adverbial", "that_clause", "subordinate_clause") \
                    and not (first == "by" and len(bt) >= 2
                             and bt[1].lower().endswith("ing")) \
                    and a["text"][-1] not in ",;:":
                words_b = b["text"].split()
                # prep phrase: prep + det/adj/noun(s) until verb/modal/conj/comma
                take = 1
                for j in range(1, min(len(words_b), 6)):
                    wl = words_b[j].strip(",;:").lower()
                    if wl in VERBS | MODAL | CONJ | SUB:
                        break
                    take += 1
                    if words_b[j].endswith((",", ";", ":")):
                        break
                    if j >= 2 and not is_adj(wl) and wl not in DET:
                        break
                if 1 < take < len(words_b):
                    rest_first = words_b[take].strip(",;:").lower()
                    if rest_first in VERBS | MODAL | CONJ | SUB or rest_first.endswith("s") \
                            or rest_first in ("to", "when", "where", "which", "who"):
                        moved = " ".join(words_b[:take])
                        a["text"] = a["text"] + " " + moved
                        b["text"] = " ".join(words_b[take:])
                        rule = "B_participle_prep"
                elif take == len(words_b) and len(chunks) > 3 and \
                        last in ("centred", "relying", "built", "focused", "based"):
                    a["text"] = a["text"] + " " + b["text"]
                    del chunks[i + 1]
                    rule = "B_participle_prep_merge"
            # R7 coordination NP: noun | and/or + NP (no finite verb in b)
            elif first in ("and", "or") and len(bt) >= 2 \
                    and bt[1].lower() in DET | {"different", "similar", "other", "more", "less"} \
                    and not any(t.lower() in VERBS | MODAL for t in bt) \
                    and a["text"][-1] not in ",;:" and len(chunks) > 3 \
                    and last not in PREP | DET | MODAL | CONJ:
                a["text"] = a["text"] + " " + b["text"]
                del chunks[i + 1]
                rule = "B_coordination_np"
            if rule:
                counts[rule] += 1
                changed_any = True
                applied = True
                break
        if not applied:
            break
    if changed_any:
        # Renumber ids; remap each movable group to its own chunk(s) only.
        # Rules above never merge/delete a movable chunk, so every captured
        # object is still present.
        for i, c in enumerate(part["chunks"]):
            c["id"] = f"c{i + 1}"
        for g, objs in zip(part.get("movable", []) or [], movable_groups):
            present = [(c, v) for c, v in objs
                       if any(c is x for x in part["chunks"])]
            g["ids"] = [c["id"] for c, _ in present]
            if "variants" in g:
                g["variants"] = {c["id"]: v for c, v in present
                                 if v is not None}
        rebuild(part)
    return changed_any

# Hand re-chunks: (year, id, stance, slot, part_index) -> list of (role, text)
HAND_ASSEMBLY = {
 (2025, "de95", "largely_agree", "intro2", 0): [
   ("concession_clause", "While I acknowledge"),
   ("that_clause", "that healthy eating and exercise improve the chances of good health,"),
   ("main_clause", "I largely agree"),
   ("prepositional_phrase", "with the claim only in the narrow sense"),
   ("that_clause", "that they are not absolute prerequisites determining every individual's lifespan;"),
   ("main_clause", "genetics, circumstances and medical care also matter")],
 (2026, "de21", "negative", "intro2", 0): [
   ("subject_np", "International food trade"),
   ("verb_phrase", "expands choice"),
   ("verb_phrase", "and can help during shortages,"),
   ("main_clause", "but I consider the trend mainly negative"),
   ("subordinate_clause", "because very long supply chains can impose"),
   ("complement", "environmental or local-market costs that are often overlooked")],
 (2026, "de21", "negative", "conclusion", 1): [
   ("subject_np", "Long supply chains"),
   ("verb_phrase", "can impose"),
   ("complement", "avoidable environmental or local-market costs,"),
   ("concession_clause", "although the impact of any particular import depends on its production and distribution")],
 (2025, "de4", "view_a_stronger", "b1s5", 0): [
   ("linker", "For example,"),
   ("subject_np", "an athlete required by a sponsor"),
   ("part", "to promote a product they oppose"),
   ("main_clause", "would face a direct conflict"),
   ("prepositional_phrase", "between contractual duties and personal principles")],
 (2025, "de4", "view_b_stronger", "b2s5", 0): [
   ("linker", "For example,"),
   ("subject_np", "an athlete required by a sponsor"),
   ("part", "to promote a product they oppose"),
   ("main_clause", "would face a direct conflict"),
   ("prepositional_phrase", "between contractual duties and personal principles")],
 (2025, "de6", "default", "b1s3", 0): [
   ("subject_np", "A second cause"),
   ("verb_phrase", "is"),
   ("that_clause", "that packaging which local collection systems cannot recycle"),
   ("main_clause", "leaves households discarding more material"),
   ("adverbial", "instead of reusing or recycling it")],
 (2025, "de82", "view_a_stronger", "b1s2", 0): [
   ("main_clause", "Children naturally imitate their parents,"),
   ("part", "so daily routines such as sorting waste and reusing containers"),
   ("main_clause", "build lasting habits at home")],
 (2025, "de82", "view_b_stronger", "b2s2", 0): [
   ("main_clause", "Children naturally imitate their parents,"),
   ("part", "so daily routines such as sorting waste and reusing containers"),
   ("main_clause", "build lasting habits at home")],
 (2025, "de82", "integrated", "b2s2", 0): [
   ("main_clause", "Children naturally imitate their parents,"),
   ("part", "so daily routines such as sorting waste and reusing containers"),
   ("main_clause", "build lasting habits at home")],
 (2026, "de67", "largely_disagree", "b1_six_p_detail", 0): [
   ("subject_np", "A keyword search"),
   ("verb_phrase", "can locate the relevant issue"),
   ("verb_phrase", "and narrow the results"),
   ("prepositional_phrase", "to a particular year or town")],
 (2026, "de67", "largely_agree", "b2_six_p_detail", 0): [
   ("subject_np", "A keyword search"),
   ("verb_phrase", "can locate the relevant issue"),
   ("verb_phrase", "and narrow the results"),
   ("prepositional_phrase", "to a particular year or town")],
 (2025, "de59", "completely_disagree", "b2g7_n10_de59_completely_disagree_body2_docs_voices_s5", 0): [
   ("linker", "For example,"),
   ("subject_np", "letters from domestic workers"),
   ("verb_phrase", "may describe"),
   ("complement", "daily routines"),
   ("relative_clause", "that a film centred on political leaders leaves almost entirely off screen")],
 (2026, "de25", "largely_agree", "b2s2", 0): [
   ("subject_np", "Meals"),
   ("part", "built around legumes, grains, vegetables and suitable fortified foods"),
   ("verb_phrase", "can provide a range of nutrients,"),
   ("concession_clause", "although specific requirements still need attention")],
 (2026, "de112", "default", "b2s2", 0): [
   ("part", "Replacing usable parts"),
   ("verb_phrase", "wastes materials and energy,"),
   ("concession_clause", "while buying another item each time a minor fault occurs"),
   ("verb_phrase", "can also increase household spending")],
 (2026, "de108", "completely_agree", "b2_six_p_result", 0): [
   ("subject_np", "That connection"),
   ("verb_phrase", "can shorten the period"),
   ("relative_clause", "in which the person has neither a job nor a clear route into one,"),
   ("adverbial", "reducing the pressure to offend again")],
 (2025, "de13", "completely_disagree", "conclusion", 0): [
   ("subject_np", "Public budgets"),
   ("verb_phrase", "should fund essential services and infrastructure"),
   ("adverbial", "rather than artworks,"),
   ("concession_clause", "while voluntary private and community funding"),
   ("verb_phrase", "can still support attractive public art"),
   ("adverbial", "without diverting government resources")],
 (2026, "de99", "largely_disagree", "conclusion", 1): [
   ("subject_np", "Similar practical needs and different ways of using the same item"),
   ("verb_phrase", "can produce"),
   ("complement", "the same sales pattern")],
 (2026, "de117", "completely_disagree", "conclusion", 1): [
   ("subject_np", "Graduated licensing"),
   ("part", "and better driver training"),
   ("verb_phrase", "target inexperience"),
   ("adverbial", "without relying on an age ban")],
 (2026, "de44", "completely_disagree", "conclusion", 0): [
   ("main_clause", "Overall, advertising can influence shopping"),
   ("adverbial", "without prompting an immediate sale:"),
   ("main_clause", "it can determine"),
   ("relative_clause", "which brands come to mind"),
   ("part", "and which qualities buyers look for"),
   ("adverbial", "when comparing products")],
 (2025, "de52", "completely_disagree", "b2g7_13_de52_completely_disagree_body2_g7_13_main_s5", 0): [
   ("concession_clause", "Although urgent conditions still require examination,"),
   ("subject_np", "timely guidance"),
   ("verb_phrase", "can help"),
   ("complement", "patients"),
   ("part", "decide when and where to seek treatment")],
 (2025, "de52", "completely_disagree", "b2g7_13_de52_completely_disagree_body2_g7_13_main_s4", 0): [
   ("subject_np", "A patient with a routine question"),
   ("verb_phrase", "can contact a qualified service,"),
   ("verb_phrase", "describe symptoms and learn whether an in-person assessment is necessary")],
 (2026, "de124", "default", "b2_six_p_detail", 0): [
   ("subject_np", "A crossing designed to make cyclists visible"),
   ("verb_phrase", "would give drivers and riders"),
   ("complement", "a clearer idea"),
   ("relative_clause", "of where their paths meet")],
}

HAND_ASSEMBLY.update({
 # Restores the by-gerund boundary R6 swallowed on the first round-10 run
 # (see G in the module docstring); R6 now guards by+V-ing, so the generic
 # pass after this hand re-chunk leaves it intact.
 (2025, "de8", "completely_disagree", "b2s1", 0): [("subject_np", "Physical activity"), ("verb_phrase", "can support"), ("complement", "academic learning"), ("adverbial", "by improving concentration and classroom readiness")],
 (2025, "de3", "largely_agree", "b1s4", 0): [("subject_np", "Sharp budget cuts"), ("verb_phrase", "could therefore reduce training capacity"), ("verb_phrase", "or compromise the quality of programmes that supply essential professionals")],
 (2025, "de3", "largely_disagree", "b2s4", 0): [("subject_np", "Sharp budget cuts"), ("verb_phrase", "could therefore reduce training capacity"), ("verb_phrase", "or compromise the quality of programmes that supply essential professionals")],
 (2025, "de3", "completely_disagree", "b1s4", 0): [("subject_np", "Sharp budget cuts"), ("verb_phrase", "could therefore reduce training capacity"), ("verb_phrase", "or compromise the quality of programmes that supply essential professionals")],
 (2025, "de3", "completely_agree", "b2s4", 0): [("part", "Expanding vocational places"), ("verb_phrase", "can therefore help school-leavers"), ("part", "move into available jobs sooner")],
 (2025, "de54", "view_a_stronger", "b1s2", 0): [("subject_np", "Global brands, media, and consumer culture"), ("verb_phrase", "often dominate local markets,"), ("adverbial", "displacing traditional products, languages, and customs")],
 (2025, "de54", "view_b_stronger", "b2s2", 0): [("subject_np", "Global brands, media, and consumer culture"), ("verb_phrase", "often dominate local markets,"), ("adverbial", "displacing traditional products, languages, and customs")],
 (2025, "de54", "integrated", "b2s2", 0): [("subject_np", "Global brands, media, and consumer culture"), ("verb_phrase", "often dominate local markets,"), ("adverbial", "displacing traditional products, languages, and customs")],
 (2026, "de19", "view_a_stronger", "b1s2", 0): [("subject_np", "Global brands, media, and consumer culture"), ("verb_phrase", "often dominate local markets,"), ("adverbial", "displacing traditional products, languages, and customs")],
 (2026, "de19", "view_b_stronger", "b2s2", 0): [("subject_np", "Global brands, media, and consumer culture"), ("verb_phrase", "often dominate local markets,"), ("adverbial", "displacing traditional products, languages, and customs")],
 (2026, "de19", "integrated", "b2s2", 0): [("subject_np", "Global brands, media, and consumer culture"), ("verb_phrase", "often dominate local markets,"), ("adverbial", "displacing traditional products, languages, and customs")],
 (2025, "de64", "view_a_stronger", "b2s4", 0): [("subject_np", "Domestic aid"), ("verb_phrase", "often produces"), ("complement", "more visible, immediate, and measurable improvements in people's lives")],
 (2025, "de64", "view_b_stronger", "b1s4", 0): [("subject_np", "Domestic aid"), ("verb_phrase", "often produces"), ("complement", "more visible, immediate, and measurable improvements in people's lives")],
 (2025, "de64", "integrated", "b1s4", 0): [("subject_np", "Domestic aid"), ("verb_phrase", "often produces"), ("complement", "more visible, immediate, and measurable improvements in people's lives")],
 (2025, "de94", "completely_agree", "b2g7_n12_94_completely_agree_body2_youth_health_s3", 0): [("subject_np", "Frequent enjoyable exercise"), ("verb_phrase", "can help children build activity habits"), ("subordinate_clause", "before long periods of inactivity become established")],
 (2025, "de115", "default", "intro1", 0): [("subject_np", "Global demand"), ("prepositional_phrase", "for food"), ("verb_phrase", "is rising")],
 (2026, "de115", "default", "intro1", 0): [("subject_np", "International travel"), ("verb_phrase", "has become far more common"), ("subordinate_clause", "than it was in the past")],
 (2026, "de12", "completely_disagree", "conclusion", 1): [("subject_np", "Its reusable research tools and teaching resources"), ("verb_phrase", "can provide benefits"), ("relative_clause", "that justify the spending")],
 (2026, "de120", "largely_disagree", "b1_six_p_result", 0): [("main_clause", "This gives the graduate a personal return"), ("relative_clause", "that can help justify"), ("part", "contributing a share of the cost of study")],
 (2026, "de134", "default", "b2_six_p_detail", 0): [("part", "Improving a component or offering a better repair service"), ("verb_phrase", "gives the company a difference"), ("relative_clause", "that customers can check")],
 (2026, "de151", "view_b_stronger", "b1_six_p_detail", 0): [("subject_np", "A common custodial rule"), ("verb_phrase", "would make the type of penalty"), ("complement", "easy to predict in both cases")],
 (2026, "de151", "integrated", "b1_six_p_detail", 0): [("subject_np", "A common custodial rule"), ("verb_phrase", "would make the type of penalty"), ("complement", "easy to predict in both cases")],
 (2026, "de151", "view_a_stronger", "b2_six_p_detail", 0): [("subject_np", "A common custodial rule"), ("verb_phrase", "would make the type of penalty"), ("complement", "easy to predict in both cases")],
})

def apply_hand_assembly(year, de, stance, slot, tab3, counts):
    if not tab3 or not tab3.get("assembly"):
        return
    parts = tab3["assembly"] if isinstance(tab3["assembly"], list) else [tab3["assembly"]]
    for idx, part in enumerate(parts):
        key = (year, de, stance, slot, idx)
        if key not in HAND_ASSEMBLY:
            continue
        new_chunks = [{"id": f"c{i + 1}", "role": r, "text": t}
                      for i, (r, t) in enumerate(HAND_ASSEMBLY[key])]
        if [c["text"] for c in part["chunks"]] == [c["text"] for c in new_chunks]:
            continue
        # preserve movable by matching old movable chunk text
        movable_texts = []
        for g in part.get("movable", []):
            for cid in g["ids"]:
                old = next((c for c in part["chunks"] if c["id"] == cid), None)
                if old:
                    movable_texts.append((old["text"], g))
        part["chunks"] = new_chunks
        for text, g in movable_texts:
            match = next((c for c in new_chunks if c["text"] == text), None)
            if match:
                old_ids = list(g.get("variants", {}).keys())
                g["ids"] = [match["id"]]
                if "variants" in g and old_ids:
                    g["variants"] = {match["id"]: list(g["variants"].values())[0]}
        rebuild(part)
        counts["B_hand_rechunk"] += 1

# ---------------- D/E/supplement exact ----------------
def exact_fixes(year, de, stance, slot, tab3, counts):
    key = (year, de, stance, slot["slot"])
    if key == (2026, "de39", "default", "b2s1"):
        slot["words"] = ["expands everyday choice", "traditional dress"]
        slot["idea"] = "Xu hướng chỉ tích cực nếu trang phục phương Tây mở rộng lựa chọn hằng ngày mà không đẩy trang phục truyền thống khỏi các dịp văn hóa"
        slot["structure"] = slot["structure"].replace(
            "Western clothing expands everyday", "expands everyday choice")
        if tab3:
            tab3["formula"] = tab3["formula"].replace(
                "Western clothing expands everyday", "expands everyday choice")
        counts["D_cue_aligned"] += 1
    if key == (2026, "de79", "default", "b2_six_p_detail"):
        slot["words"] = ["narrowly defined exception", "handle its harvest peak"]
        counts["D_cue_aligned"] += 1
    if key == (2026, "de112", "default", "b2s2"):
        slot["idea"] = "Lý do trực tiếp: Thay thế linh kiện còn dùng được làm lãng phí vật liệu và năng lượng, đồng thời mua món khác mỗi khi có lỗi nhỏ cũng làm tăng chi tiêu hộ gia đình"
        counts["E_idea_completed"] += 1
    # supplement: because [ba/hai lý do] -> full reason clause label
    for owner, field in ((slot, "structure"), (tab3, "formula") if tab3 else (None, None)):
        if not owner:
            continue
        new = re.sub(r"because \[(ba|hai|bốn|năm) lý do\]",
                     r"because [mệnh đề lý do: \1 lý do song song]", owner[field])
        if new != owner[field]:
            owner[field] = new
            counts["F_because_reason_clause"] += 1
    if key == (2026, "de44", "completely_disagree", "conclusion"):
        old = "determine which + danh từ + to V [câu hỏi gián tiếp rút gọn] + which [câu hỏi gián tiếp]"
        new = "determine which [danh từ + mệnh đề: câu hỏi gián tiếp đầy đủ] + and which [danh từ + mệnh đề: câu hỏi gián tiếp đầy đủ]"
        for owner, field in ((slot, "structure"), (tab3, "formula") if tab3 else (None, None)):
            if owner and old in owner[field]:
                owner[field] = owner[field].replace(old, new)
                counts["F_baked_pattern"] += 1
    if key == (2025, "de52", "completely_disagree",
               "b2g7_13_de52_completely_disagree_body2_g7_13_main_s5"):
        old = "decide when + danh từ + to V [câu hỏi gián tiếp rút gọn] + where + to V [câu hỏi gián tiếp rút gọn]"
        new = "decide when and where + to V [câu hỏi gián tiếp rút gọn]"
        for owner, field in ((slot, "structure"), (tab3, "formula") if tab3 else (None, None)):
            if owner and old in owner[field]:
                owner[field] = owner[field].replace(old, new)
                counts["F_baked_pattern"] += 1

def main():
    root = Path(__file__).resolve().parent.parent
    path = root / "academic-v2.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    counts = collections.Counter()
    before_cloze = sum(1 for p in data["prompts"] for st in p["stances"].values()
                       for t in st["tab3_sentence_structure"] if t.get("cloze"))
    before_parts = sum(len(t["assembly"]) if isinstance(t.get("assembly"), list)
                       else (1 if t.get("assembly") else 0)
                       for p in data["prompts"] for st in p["stances"].values()
                       for t in st["tab3_sentence_structure"])
    before_chunks = sum(len(part["chunks"])
                        for p in data["prompts"] for st in p["stances"].values()
                        for t in st["tab3_sentence_structure"]
                        for part in (t["assembly"] if isinstance(t.get("assembly"), list)
                                     else ([t["assembly"]] if t.get("assembly") else [])))
    for p in data["prompts"]:
        for stance, st in p["stances"].items():
            tab3_by_slot = {t["slot"]: t for t in st["tab3_sentence_structure"]}
            for slot in st["slots"]:
                tab3 = tab3_by_slot.get(slot["slot"])
                exact_fixes(p["year"], p["id"], stance, slot, tab3, counts)
                fix_words_and_frame(slot, tab3, counts)
                fix_cloze_hint(slot, tab3, counts)
                apply_hand_assembly(p["year"], p["id"], stance, slot["slot"], tab3, counts)
                if tab3 and tab3.get("assembly"):
                    parts = tab3["assembly"] if isinstance(tab3["assembly"], list) else [tab3["assembly"]]
                    for part in parts:
                        repair_movable_duplicates(part, counts)
                        fix_assembly_part(part, counts,
                                          f"{p['year']}/{p['id']}/{stance}/{slot['slot']}")
    after_cloze = sum(1 for p in data["prompts"] for st in p["stances"].values()
                      for t in st["tab3_sentence_structure"] if t.get("cloze"))
    after_parts = sum(len(t["assembly"]) if isinstance(t.get("assembly"), list)
                      else (1 if t.get("assembly") else 0)
                      for p in data["prompts"] for st in p["stances"].values()
                      for t in st["tab3_sentence_structure"])
    after_chunks = sum(len(part["chunks"])
                       for p in data["prompts"] for st in p["stances"].values()
                       for t in st["tab3_sentence_structure"]
                       for part in (t["assembly"] if isinstance(t.get("assembly"), list)
                                    else ([t["assembly"]] if t.get("assembly") else [])))
    data["counts"]["cloze"] = after_cloze
    data["counts"]["assembly_parts"] = after_parts
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("counts", dict(counts))
    print(f"cloze {before_cloze}->{after_cloze} assembly_parts {before_parts}->{after_parts} "
          f"chunks {before_chunks}->{after_chunks}")

if __name__ == "__main__":
    main()
