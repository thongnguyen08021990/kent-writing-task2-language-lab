#!/usr/bin/env python3
"""HT-08: integrate Nam BAN-SUA-9-BLOCKING-HT08.md (24/12/2026) into 906ac2d.
B1 conclusion de144-2026 (source 2026.json + academic-v2 stance/tab3 sync);
B2-B9 Tab2 records (academic-v2 + fragments sync). Idempotent asserts."""
import json, glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f: return json.load(f)
def save(p, d, indent):
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=indent) + '\n')

# ---- B2-B9 vocab edits: (year,id,index1based, {field:(old,new)}) ----
VOCAB = [
 (2025,'de73',10,{
   'pos':('noun [U]','noun [singular, usually the mainstream]'),
   'example_en':('Movements differ from the mainstream.','Some movements remain outside the mainstream.'),
   'example_vi':('Các phong trào khác với dòng chính.','Một số phong trào nằm ngoài dòng chính.')}),
 (2025,'de14',4,{
   'near_synonym_conditions':('Food security là an ninh lương thực hệ thống; access to fresh food là quy mô hộ/cộng đồng.',
     'food security là khái niệm rộng gồm nguồn cung, khả năng tiếp cận, tính ổn định và dinh dưỡng ở cấp cá nhân, hộ, quốc gia hay toàn cầu; access to fresh food chỉ nói khả năng tiếp cận thực phẩm tươi. Không phân biệt hai cụm bằng quy mô hệ thống/hộ.')}),
 (2025,'de16',6,{
   'near_synonym_conditions':('Gần như tương đương trong ngữ cảnh này; intercultural phổ biến hơn trong văn phong học thuật.',
     'cross-cultural communication thường so sánh giao tiếp giữa các nền văn hóa; intercultural communication là tương tác trực tiếp giữa người thuộc các nền văn hóa khác nhau. Trong văn học thuật không thay hai thuật ngữ cho nhau một cách tự do; bối cảnh nơi làm việc quốc tế thuộc intercultural.'),
   'example_en':('Cross-cultural communication matters in international workplaces.',
     'Cross-cultural communication research compares styles across cultures, whereas intercultural communication involves direct interaction in international workplaces.'),
   'example_vi':('Giao tiếp xuyên văn hóa quan trọng trong môi trường làm việc quốc tế.',
     'Nghiên cứu giao tiếp xuyên văn hóa so sánh phong cách giữa các nền văn hóa, trong khi giao tiếp liên văn hóa là tương tác trực tiếp trong môi trường làm việc quốc tế.')}),
 (2026,'de91',7,{
   'vi':('việc làm khả thi, bền vững','việc làm có thể duy trì được, đủ sống (về mặt kinh tế)'),
   'example_vi':('Đô thị vùng cần việc làm khả thi, không chỉ nhà ở.',
     'Đô thị vùng cần việc làm đủ sống, không chỉ nhà ở.')}),
 (2026,'de99',8,{
   'near_synonym_conditions':('Common choice là lựa chọn phổ biến; shared preference nhấn nhiều người cùng thích vì lý do giống nhau.',
     'shared preference là sở thích chung của nhiều người; không hàm ý họ thích vì cùng một lý do.'),
   'example_en':('Fabric and fit account for the shared preference.',
     'Many shoppers show a shared preference for natural fabrics.'),
   'example_vi':('Vải và độ vừa giải thích lựa chọn giống nhau.',
     'Nhiều người mua sắm cùng ưa thích vải tự nhiên.')}),
 (2026,'de28',8,{
   'pos':('verb','verb [I, T]'),
   'vi':('đào tạo lại, học nghề mới','[I] học nghề/kỹ năng mới; [T] đào tạo lại ai cho nghề/kỹ năng mới'),
   'example_vi':('Kỹ năng tư duy có thể chuyển đổi giúp sinh viên tốt nghiệp đào tạo lại khi nghề nghiệp thay đổi.',
     'Kỹ năng tư duy có thể chuyển đổi giúp sinh viên tốt nghiệp học nghề mới khi nghề nghiệp thay đổi.')}),
 (2026,'de147',9,{
   'near_synonym_conditions':('Draw interest nhẹ hơn; attract attention dùng cho mối đe dọa/sự kiện nổi bật.',
     'attract attention = khiến người ta để ý tới; draw/attract interest = khiến người ta quan tâm và muốn tìm hiểu thêm. attract attention là collocation trung tính, không chỉ dùng cho mối đe dọa hay sự kiện nổi bật.'),
   'example_en':('Threats attract attention.','Campaigns like this can attract attention from local media.'),
   'example_vi':('Mối đe dọa thu hút sự chú ý.','Những chiến dịch như thế này có thể thu hút sự chú ý của truyền thông địa phương.')}),
 (2026,'de29',7,{
   'near_synonym_conditions':('Evaluation nhấn phán xét giá trị; assessment nhấn ước lượng mức độ.',
     'Theo ISO 31000, risk assessment là toàn bộ quá trình nhận diện, phân tích và đánh giá rủi ro; risk evaluation là bước đối chiếu mức rủi ro với tiêu chí chấp nhận. Trong dùng phổ thông, hai cụm gần như thay nhau được; không phân biệt bằng ‘phán xét giá trị’ đối lại ‘ước lượng mức độ’.')}),
]

def apply_vocab(rec, edits, where, force=False):
    for field,(old,new) in edits.items():
        cur = rec.get(field)
        if cur == new: continue
        if force and where.endswith('de28#8') and field=='example_vi':
            rec[field] = 'Tư duy giúp học sinh học nghề mới.'; continue
        if not force:
            assert cur == old, f'{where} {field}: {cur!r} != {old!r}'
        elif cur != old:
            print(f'fragment diverge {where} {field}: {cur!r} -> {new!r}')
        rec[field] = new

# academic-v2
av = load('academic-v2.json')
for year,pid,idx,edits in VOCAB:
    p = [x for x in av['prompts'] if x['year']==year and x['id']==pid]
    assert len(p)==1, (year,pid)
    apply_vocab(p[0]['tab2_vocabulary'][idx-1], edits, f'academic-v2 {year}/{pid}#{idx}')

# fragments sync: same prompt/index where present
frag_changed = []
for path in sorted(glob.glob(os.path.join(ROOT,'fragments','batch-*.json'))):
    d = load(os.path.relpath(path, ROOT)); dirty=False
    for p in d.get('prompts',[]):
        for year,pid,idx,edits in VOCAB:
            if p.get('year')==year and p.get('id')==pid and 'tab2_vocabulary' in p:
                before = json.dumps(p['tab2_vocabulary'][idx-1],ensure_ascii=False)
                apply_vocab(p['tab2_vocabulary'][idx-1], edits, f'{path} {year}/{pid}#{idx}', force=True)
                if json.dumps(p['tab2_vocabulary'][idx-1],ensure_ascii=False)!=before: dirty=True
    if dirty:
        save(os.path.relpath(path, ROOT), d, 1); frag_changed.append(os.path.basename(path))
print('fragments synced:', frag_changed)

# ---- B1 conclusion de144-2026 ----
OLD_EN='Exceptional salaries should be left to employers and shareholders to judge; a government cap, review or special tax would punish defensible rewards together with unjustified ones.'
NEW_EN='Exceptional salaries should be left to employers and shareholders to judge, because a government cap would also restrict rewards that reflect scarce expertise and exceptional value.'
OLD_VI='Lương đặc biệt nên để người sử dụng lao động và cổ đông đánh giá; trần, rà soát hay thuế đặc biệt của chính phủ sẽ phạt cả khoản thưởng bảo vệ được lẫn khoản thiếu căn cứ.'
NEW_VI='Lương đặc biệt nên để người sử dụng lao động và cổ đông đánh giá, vì trần của chính phủ cũng sẽ hạn chế những khoản thưởng phản ánh chuyên môn khan hiếm và giá trị đặc biệt.'
OLD_IDEA='Khép lập luận A: để doanh nghiệp/cổ đông đánh giá, không trần/rà soát/thuế đặc biệt'
NEW_IDEA='Khép lập luận A: để doanh nghiệp/cổ đông đánh giá; trần chính phủ cũng hạn chế thưởng phản ánh chuyên môn khan hiếm'
OLD_WORDS=['left to employers and shareholders to judge','punish defensible rewards together with unjustified ones']
NEW_WORDS=['left to employers and shareholders to judge','restrict rewards that reflect scarce expertise and exceptional value']
OLD_STRUCT='Exceptional salaries should be left to employers and shareholders to [nội dung]; a government cap, review or special tax would punish defensible rewards together with unjustified [nội dung].'
NEW_STRUCT='Exceptional salaries should be left to employers and shareholders to [nội dung], because a government cap would also restrict rewards that reflect scarce expertise and exceptional [nội dung].'

def fix_conclusion(c, where):
    for field,old,new in [('en',OLD_EN,NEW_EN),('vi',OLD_VI,NEW_VI),('idea',OLD_IDEA,NEW_IDEA),('structure',OLD_STRUCT,NEW_STRUCT)]:
        if c.get(field)==new: continue
        assert c.get(field)==old, f'{where} {field}: {c.get(field)!r}'
        c[field]=new
    if c.get('words')!=NEW_WORDS:
        assert c.get('words')==OLD_WORDS, f'{where} words: {c.get("words")!r}'
        c['words']=NEW_WORDS

# source 2026.json: find de144 conclusion with OLD_EN
src = load('2026.json'); hits=0
def walk(o):
    global hits
    if isinstance(o,dict):
        if o.get('en') in (OLD_EN,NEW_EN) and o.get('section')=='conclusion':
            fix_conclusion(o,'2026.json de144'); hits+=1
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(src); assert hits>=1, 'source conclusion not found'
print('source conclusions fixed:',hits)
save('2026.json', src, 2)

# academic-v2 stance sentence + tab3
p=[x for x in av['prompts'] if x['year']==2026 and x['id']=='de144'][0]
sent_hits=tab3_hits=0
for st in p['stances'].values():
    for s in st.get('slots',[]):
        if s.get('slot')=='conclusion' and s.get('en') in (OLD_EN,NEW_EN):
            fix_conclusion(s,'academic-v2 de144 sentence'); sent_hits+=1
    for t in st.get('tab3_sentence_structure',[]):
        if t.get('slot')=='conclusion' and t.get('example_en') in (OLD_EN,NEW_EN):
            assert t['formula'] in (OLD_STRUCT,NEW_STRUCT), t['formula']
            t['formula']=NEW_STRUCT; t['example_en']=NEW_EN
            asm=t.get('assembly') or {}
            for ch in asm.get('chunks',[]):
                if ch['text']=='to employers and shareholders to judge;':
                    ch['text']='to employers and shareholders to judge,'
                elif ch['text']=='a government cap, review or special tax would punish defensible rewards together with unjustified ones.':
                    ch['text']='because a government cap would also restrict rewards that reflect scarce expertise and exceptional value.'
                    ch['role']='subordinate_clause'
            joined=' '.join(ch['text'] for ch in asm.get('chunks',[]))
            assert joined==NEW_EN, joined
            tab3_hits+=1
for st in p['stances'].values():
    concl=[x for x in st['slots'] if x.get('slot')=='conclusion' and x.get('en')==NEW_EN]
    if concl:
        st['tab4_argument_chain'][-1]='Kết bài: '+NEW_VI.rstrip('.')+'.'
print('academic-v2 sentences:',sent_hits,'tab3:',tab3_hits)
assert sent_hits>=1 and tab3_hits>=1
save('academic-v2.json', av, 1)
print('OK ht08 9 blocking integrated')
