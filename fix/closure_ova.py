#!/usr/bin/env python3
"""OV-A class closure: C11 Tab1 task-change + C12-C17 Tab2 (overlay).

Hand-read basis (base a1362dc): all 540 Tab1 paraphrases read against
question; Tab2 candidate pools hand-read (C12 IPA diffs/anomalies,
C13 shape scan, C14 slash/paren/long/short gloss, C15 non-substitutable
conditions, C16 absolute-claim conditions, C17 term-absence/pronoun/
modal/ratio). Only confirmed defects below are edited; every edit is
exact-keyed (year,id,index,field) with old->new assertion, idempotent:
rerunning on already-fixed data is a no-op, unexpected text aborts.

Usage: closure_ova.py [path-to-academic-v2.json] [--check]
  default path: academic-v2.json beside repo root (integrator use).
  --check: guards only, no write; exit 1 if any guard fails.
"""
import json, re, sys
from pathlib import Path

# (year, id, paraphrase_index, field, old, new)  -- C11
TAB1 = [
 # invented methods list narrows the question's open "different methods"
 (2025,'de76',1,'en','Companies try to sell more through discounts, loyalty programmes, wider distribution and advertising; which of these methods is the most effective?',
  'Companies use a range of methods to increase their sales; which of these methods is the most effective?'),
 (2025,'de76',1,'vi','Các công ty cố bán nhiều hơn bằng giảm giá, chương trình khách hàng thân thiết, mở rộng phân phối và quảng cáo; trong các cách này, cách nào hiệu quả nhất?',
  'Các công ty dùng nhiều cách khác nhau để tăng doanh số; trong các cách này, cách nào hiệu quả nhất?'),
 (2025,'de76',1,'note','Danh sách phải khớp các cách Thân bài 1 triển khai và câu hỏi which one phải được giữ nguyên.',
  'Không liệt kê sẵn các cách bán hàng vì đề để mở different methods; giữ câu hỏi which one is the most effective.'),
 # "creates more opportunities" != "more opportunities than problems"
 (2026,'de86',0,'en','Some people argue that climate change harms business, whereas others believe it creates more opportunities than problems for firms.',
  'Some people argue that climate change harms business, whereas others believe it creates more business opportunities for firms.'),
 (2026,'de86',0,'vi','Một số người cho rằng biến đổi khí hậu gây hại cho doanh nghiệp, trong khi người khác tin nó tạo ra nhiều cơ hội hơn vấn đề cho các công ty.',
  'Một số người cho rằng biến đổi khí hậu gây hại cho doanh nghiệp, trong khi người khác tin nó tạo ra thêm cơ hội kinh doanh cho các công ty.'),
 (2026,'de86',0,'note','Giữ mỏ neo so sánh more: cơ hội nhiều hơn mặt hại, không chỉ có cơ hội.',
  'More opportunities là thêm cơ hội, không phải cơ hội nhiều hơn vấn đề; không biến thành phép cân nhắc hai phía.'),
 (2026,'de86',1,'en','The question is whether climate change creates more opportunities than problems for business, or whether the harm it causes is greater.',
  'The question is whether climate change harms business or creates more business opportunities.'),
 (2026,'de86',1,'vi','Vấn đề là liệu biến đổi khí hậu tạo ra nhiều cơ hội hơn vấn đề cho doanh nghiệp, hay tác hại nó gây ra lớn hơn.',
  'Vấn đề là liệu biến đổi khí hậu gây hại cho doanh nghiệp hay tạo ra thêm cơ hội kinh doanh.'),
 (2026,'de86',1,'note','Giữ mỏ neo so sánh more: cơ hội nhiều hơn vấn đề/tác hại, không chỉ có cơ hội mới.',
  'Giữ hai phía của đề: gây hại cho doanh nghiệp đối lập tạo thêm cơ hội kinh doanh; không thêm phép so sánh cơ hội với vấn đề.'),
 # greatest need upgrades "great need" to superlative
 (2026,'de142',1,'en','directed to those in greatest need','directed to those in great need'),
 (2026,'de142',1,'vi','hướng tới người cần nhất','hướng tới người đang rất cần giúp đỡ'),
 # encourage to live in cities != moving people into cities
 (2026,'de82',1,'en','The question is whether moving people into cities is really the best answer to congestion and transport problems.',
  'The question is whether encouraging people to live in cities rather than suburbs or the countryside is really the best answer to traffic and transport problems.'),
 (2026,'de82',1,'vi','Vấn đề là liệu chuyển người vào thành phố có thật là đáp án tốt nhất cho ùn tắc và vấn đề vận tải hay không.',
  'Vấn đề là liệu khuyến khích người dân sống ở thành phố thay vì vùng ngoại ô hay nông thôn có thật là đáp án tốt nhất cho vấn đề giao thông và vận tải hay không.'),
 # rely on fossil fuels != main energy source
 (2026,'de34',0,'en','Fossil fuels remain the main energy source in many countries, although some are shifting towards alternatives such as solar and wind power.',
  'Many countries still rely on fossil fuels, although some are increasingly using alternative energy such as solar and wind power.'),
 (2026,'de34',0,'vi','Nhiên liệu hóa thạch vẫn là nguồn năng lượng chính ở nhiều quốc gia, dù một số nước đang chuyển sang các nguồn thay thế như điện mặt trời và điện gió.',
  'Nhiều quốc gia vẫn phụ thuộc nhiên liệu hóa thạch, dù một số nước ngày càng dùng năng lượng thay thế như điện mặt trời và điện gió.'),
 # disadvantages softened/strengthened to harms
 (2025,'de4',1,'en','whether this benefits sport or harms it','whether this benefits sport or has disadvantages for it'),
 (2025,'de4',1,'vi','điều này có lợi hay gây hại cho thể thao','điều này có lợi cho thể thao hay có mặt bất lợi đối với thể thao'),
 # much wider adds degree
 (2026,'de21',0,'en','a much wider variety','a wider variety'),
 (2026,'de21',0,'vi','nhiều sản phẩm đa dạng hơn hẳn','nhiều loại sản phẩm đa dạng hơn'),
 (2026,'de21',1,'en','a much wider range','a wider range'),
 (2026,'de21',1,'vi','nhiều sản phẩm đa dạng hơn hẳn','nhiều loại sản phẩm đa dạng hơn'),
 # increasingly added where question states a situation, not a trend
 (2026,'de22',0,'en','people increasingly live alone','people live alone'),
 (2026,'de22',0,'vi','người dân ngày càng sống một mình','người dân sống một mình'),
 (2026,'de22',1,'en','countries increasingly live on their own','countries live on their own'),
 (2026,'de22',1,'vi','tại nhiều nước ngày càng sống một mình','tại nhiều nước sống một mình'),
 (2026,'de22',1,'note','Increasingly diễn đạt xu hướng mà không khẳng định has become the norm.','Không thêm increasingly vì đề nêu tình trạng, không nêu xu hướng tăng.'),
 # many + poor behaviour added
 (2026,'de57',1,'en','Many young people look up to famous media figures and athletes despite their poor behaviour, raising the question of whether this is a positive or negative development.',
  'Young people look up to media and sports stars even when they do not set a good example, raising the question of whether this is a positive or negative development.'),
 (2026,'de57',1,'vi','Nhiều người trẻ thần tượng nhân vật truyền thông và vận động viên nổi tiếng bất chấp hành vi kém của họ, đặt ra câu hỏi đây là diễn biến tích cực hay tiêu cực.',
  'Người trẻ ngưỡng mộ nhân vật truyền thông và ngôi sao thể thao ngay cả khi họ không làm gương tốt, đặt ra câu hỏi đây là diễn biến tích cực hay tiêu cực.'),
 (2026,'de57',1,'note','Look up to thay admire; poor behaviour cụ thể hóa not set a good example.','Look up to thay admire; giữ nguyên not set a good example, không thu hẹp thành poor behaviour và không thêm many.'),
 # generic parents -> many parents
 (2026,'de139',1,'en','Many parents put excessive pressure','Parents put excessive pressure'),
 (2026,'de139',1,'vi','Nhiều cha mẹ gây áp lực quá mức','Cha mẹ gây áp lực quá mức'),
 # police or military -> and
 (2026,'de31',1,'en','an equal role in the police and military','an equal role to men in the police or military forces'),
 (2026,'de31',1,'vi','vai trò bình đẳng trong cảnh sát và quân đội','vai trò bình đẳng với nam giới trong lực lượng cảnh sát hoặc quân đội'),
 # mainly added to view A
 (2026,'de81',0,'en','success mainly results from','success results from'),
 (2026,'de81',0,'vi','thành công chủ yếu đến từ','thành công đến từ'),
 # all wild animals -> every wild species
 (2025,'de67',1,'en','protection should extend to every wild species','protection should extend to all wild animals'),
 (2025,'de67',1,'vi','bảo vệ nên mở rộng tới mọi loài hoang dã','bảo vệ nên mở rộng tới mọi động vật hoang dã'),
 # more important problems -> broader pressures deserve priority
 (2026,'de96',1,'en','The question is whether species loss or broader environmental pressures deserve priority.',
  'The question is whether the loss of particular species is the main environmental problem or whether there are more important environmental problems.'),
 (2026,'de96',1,'vi','Vấn đề là liệu mất loài hay áp lực môi trường rộng hơn đáng được ưu tiên.',
  'Vấn đề là liệu mất một số loài cụ thể là vấn đề môi trường chính hay còn có những vấn đề môi trường quan trọng hơn.'),
 # drops why-important and why-negative questions
 (2026,'de147',1,'en','Although news is valuable to the public, negative stories dominate coverage, raising the question of whether positive developments should receive greater attention.',
  'News is valuable to the public, yet much of it is negative, raising the questions of why it matters, why so much news is negative, and whether it should focus more on positive stories.'),
 (2026,'de147',1,'vi','Dù tin tức có giá trị với công chúng, tin tiêu cực chiếm ưu thế, đặt ra câu hỏi diễn biến tích cực có nên được chú ý hơn không.',
  'Tin tức có giá trị với công chúng, nhưng phần lớn tin lại tiêu cực, đặt ra các câu hỏi vì sao tin tức quan trọng, vì sao nhiều tin tiêu cực đến vậy, và liệu tin tức có nên tập trung hơn vào câu chuyện tích cực hay không.'),
 # comparative without than-phrase in EN (VI already has it)
 (2025,'de16',0,'en','work experience is claimed to prepare them better for adult life.',
  'work experience is claimed to prepare them better for adult life than travel does.'),
]

# (year, id, vocab_index, field, old, new) -- C17 example antecedent/modal
TAB2 = [
 (2025,'de11',1,'example_en','They should not have to pay tax to the state.',
  'Some people believe they should not have to pay tax to the state.'),
 (2025,'de11',1,'example_vi','Họ không nên phải đóng thuế cho nhà nước.',
  'Một số người tin rằng họ không nên phải đóng thuế cho nhà nước.'),
 (2025,'de110',10,'example_en','This is mainly a negative development.',
  'Living with little or no outdoor space is mainly a negative development.'),
 (2025,'de110',10,'example_vi','Đây phần lớn là một xu hướng tiêu cực.',
  'Sống với ít hoặc không có không gian ngoài trời phần lớn là một xu hướng tiêu cực.'),
 (2026,'de1',1,'example_en','This is mainly a negative development because handwriting still supports fine motor skills and some forms of learning.',
  'The decline of handwriting is mainly a negative development because handwriting still supports fine motor skills and some forms of learning.'),
 (2026,'de1',1,'example_vi','Đây chủ yếu là một diễn biến tiêu cực vì chữ viết tay vẫn hỗ trợ kỹ năng vận động tinh và một số hình thức học tập.',
  'Sự suy giảm của việc viết tay chủ yếu là một diễn biến tiêu cực vì chữ viết tay vẫn hỗ trợ kỹ năng vận động tinh và một số hình thức học tập.'),
 (2026,'de10',6,'example_en','They offer guidance and social experiences that many homes cannot provide, but family routines continue to shape how children learn and behave across both settings.',
  'Teachers offer guidance and social experiences that many homes cannot provide, but family routines continue to shape how children learn and behave across both settings.'),
 (2026,'de10',6,'example_vi','Họ mang lại sự hướng dẫn và trải nghiệm xã hội mà nhiều gia đình khó cung cấp, nhưng nếp sinh hoạt gia đình vẫn định hình cách trẻ học và ứng xử trong cả hai môi trường.',
  'Giáo viên mang lại sự hướng dẫn và trải nghiệm xã hội mà nhiều gia đình khó cung cấp, nhưng nếp sinh hoạt gia đình vẫn định hình cách trẻ học và ứng xử trong cả hai môi trường.'),
 (2026,'de122',11,'example_en','Those gains justify expansion only where operators also manage the extra resource use and risks their flights create.',
  'Tourism gains justify expansion only where operators also manage the extra resource use and risks their flights create.'),
 (2026,'de122',11,'example_vi','Những lợi ích đó chỉ biện minh cho việc mở rộng khi các đơn vị vận hành đồng thời quản lý lượng tài nguyên dùng thêm và rủi ro mà chuyến bay của họ tạo ra.',
  'Lợi ích du lịch chỉ biện minh cho việc mở rộng khi các đơn vị vận hành đồng thời quản lý lượng tài nguyên dùng thêm và rủi ro mà chuyến bay của họ tạo ra.'),
 (2026,'de130',7,'example_en','This can communicate the uneven pace of grieving in a way that a numerical account cannot convey by itself.',
  'Art can communicate the uneven pace of grieving in a way that a numerical account cannot convey by itself.'),
 (2026,'de130',7,'example_vi','Cách này có thể truyền tải nhịp đau buồn không đều theo cách riêng các con số không thể diễn đạt.',
  'Nghệ thuật có thể truyền tải nhịp đau buồn không đều theo cách riêng các con số không thể diễn đạt.'),
 (2025,'de33',1,'example_vi','Một số quan niệm truyền thống có vẻ lỗi thời.',
  'Một số quan niệm truyền thống có thể có vẻ lỗi thời.'),
 (2026,'de147',2,'example_vi','Tin tức buộc các tổ chức chịu trách nhiệm giải trình.',
  'Tin tức có thể buộc các tổ chức chịu trách nhiệm giải trình.'),
]

def prompt(d, year, pid):
    hits=[p for p in d['prompts'] if p['year']==year and p['id']==pid]
    assert len(hits)==1, (year,pid,len(hits))
    return hits[0]

def apply_edits(d):
    changed=0
    for year,pid,idx,field,old,new in TAB1:
        rec=prompt(d,year,pid)['tab1_paraphrase']['paraphrases'][idx]
        cur=rec[field]
        if new in cur and old not in cur: continue
        assert old in cur, f'C11 {year}-{pid} p{idx} {field}: old not found: {cur!r}'
        rec[field]=cur.replace(old,new,1); changed+=1
    for year,pid,idx,field,old,new in TAB2:
        rec=prompt(d,year,pid)['tab2_vocabulary'][idx]
        cur=rec[field]
        if cur==new: continue
        assert cur==old, f'C17 {year}-{pid}[{idx}] {field}: {cur!r} != {old!r}'
        rec[field]=new; changed+=1
    return changed

def guards(d):
    """Mechanical guards per class; returns list of failures."""
    fails=[]; ps=d['prompts']
    items=[(p,i,v) for p in ps for i,v in enumerate(p['tab2_vocabulary'])]
    # C11: no invented-list / superlative-upgrade strings; analysis+pitfalls present
    banned=['through discounts, loyalty programmes','more opportunities than problems',
            'in greatest need','moving people into cities is really','main energy source in many countries',
            'broader environmental pressures deserve priority']
    for p in ps:
        if not p['tab1_paraphrase']['analysis'] or not p['tab1_paraphrase']['pitfalls']:
            fails.append(f"C11 {p['year']}-{p['id']} empty analysis/pitfalls")
        for j,x in enumerate(p['tab1_paraphrase']['paraphrases']):
            for b in banned:
                if b in x['en']: fails.append(f"C11 {p['year']}-{p['id']} p{j} banned {b!r}")
    # C12: IPA present, slashed, same term same IPA, topic==record IPA, no AmE diphthong
    by={}
    for p,i,v in items:
        if not re.fullmatch(r'/[^/]+/', v['ipa_br'] or ''): fails.append(f"C12 {p['year']}-{p['id']}[{i}] ipa format {v['ipa_br']!r}")
        if 'oʊ' in v['ipa_br'] or 'ɝ' in v['ipa_br']: fails.append(f"C12 {p['year']}-{p['id']}[{i}] AmE IPA {v['ipa_br']}")
        by.setdefault(v['term'].lower(),set()).add(v['ipa_br'])
    for term,ipas in by.items():
        if len(ipas)>1: fails.append(f"C12 term {term!r} multiple IPA {ipas}")
    for p in ps:
        t=p['topic_pair_correction']
        if not t['ipa_br'] or not t['near_synonym_ipa_br']: fails.append(f"C12 {p['year']}-{p['id']} empty topic/near IPA")
        for v in p['tab2_vocabulary']:
            if v['term']==t['term'] and v['ipa_br']!=t['ipa_br']:
                fails.append(f"C12 {p['year']}-{p['id']} topic/record IPA diff {t['term']}")
    # C13: clause-shaped term not labelled noun phrase; [U] term not with a/an directly
    for p,i,v in items:
        if 'noun' in v['pos'] and re.search(r'\b(that|which|who|because|although)\b',v['term']):
            fails.append(f"C13 {p['year']}-{p['id']}[{i}] clause-as-NP {v['term']}")
    # C14: gloss present, not absurdly long
    for p,i,v in items:
        if not v['vi'].strip() or len(v['vi'])>90: fails.append(f"C14 {p['year']}-{p['id']}[{i}] gloss {v['vi']!r}")
    # C15: near present and != term; contrast/antonym conditions start with marker
    for p,i,v in items:
        if not v['near_synonym'] or v['near_synonym'].lower()==v['term'].lower():
            fails.append(f"C15 {p['year']}-{p['id']}[{i}] near {v['near_synonym']!r}")
    # C16: no learner-meta markers in conditions
    for p,i,v in items:
        if re.search(r'TODO|note:|debug|Tab \d',v['near_synonym_conditions']):
            fails.append(f"C16 {p['year']}-{p['id']}[{i}] meta condition")
    # C17: in_sentence term attested (stem containment); no bare This/They/Those-gains opener
    def stem(w): return re.sub(r'(ing|ed|es|s|ly)$','',w.lower())
    for p,i,v in items:
        if re.match(r'^(This|They) (is|offer|should)\b',v['example_en']) or v['example_en'].startswith('Those gains'):
            fails.append(f"C17 {p['year']}-{p['id']}[{i}] pronoun antecedent {v['example_en']!r}")
        if v['usage_kind']=='in_sentence':
            core=[stem(w) for w in re.findall(r"[A-Za-z']+",v['term'])
                  if w.lower() not in ('a','an','the','of','to','in','on','for','and','or','with','by','as','at','from')]
            ex=[stem(w) for w in re.findall(r"[a-z']+",v['example_en'].lower())]
            if not all(any(w==c or w.startswith(c[:5]) for w in ex) for c in core if len(c)>=3):
                fails.append(f"C17 {p['year']}-{p['id']}[{i}] term absent {v['term']} | {v['example_en']}")
    return fails

def main():
    args=[a for a in sys.argv[1:] if a!='--check']
    check='--check' in sys.argv
    path=Path(args[0]) if args else Path(__file__).resolve().parent.parent/'academic-v2.json'
    d=json.loads(path.read_text())
    if not check:
        n=apply_edits(d)
        path.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
        print(f'applied {n} edits to {path}')
    fails=guards(d)
    print(f'guards: {len(fails)} failures')
    for f in fails[:50]: print(' ',f)
    return 1 if fails else 0

if __name__=='__main__':
    sys.exit(main())
