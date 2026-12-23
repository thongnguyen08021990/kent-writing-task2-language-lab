import json,re
files=['academic-v2.json','2025.json','2026.json','handwriting.json']
repls=[
 ("bút mực, bút chì hay cọ vẽ","bút, bút chì hay bút lông"),
 ("some students' advocates","some people"),
 ("Chính quyền có thể đặt làm tượng lớn.","Chính quyền địa phương có thể phải lựa chọn giữa đặt làm một bức tượng lớn và sửa chữa các cơ sở vật chất."),
 ("It is often argued that schools should not force","Schools should not force"),
 ("It is sometimes argued that children should be encouraged","Parents should encourage children"),
 ("không clearly","không nói quá mức độ"),
 ("only own country","chỉ đất nước của mình"),
]
def walk(x):
 if isinstance(x,str):
  for a,b in repls: x=x.replace(a,b)
  return x
 if isinstance(x,dict): return {k:walk(v) for k,v in x.items()}
 if isinstance(x,list): return [walk(v) for v in x]
 return x
for fn in files:
 d=walk(json.load(open(fn)))
 # specific fixes in academic
 if fn=='academic-v2.json':
  for pr in d['prompts']:
   for st in pr.get('stances',{}).values():
    for t in st.get('tab3_sentence_structure',[]):
     # movable split subject / parallel By list: remove movable if chunk contains comma list subject or starts By ...ing,
     for a in (t.get('assembly') if isinstance(t.get('assembly'),list) else [t.get('assembly')]):
      if a and isinstance(a,dict) and a.get('movable'):
       chunks={c['id']:c['text'] for c in a['chunks']}
       keep=[]
       for g in a['movable']:
        ids=g.get('ids',[]) if isinstance(g,dict) else g
        txt=' '.join(chunks.get(i,'') for i in ids)
        if 'writing by hand with a pen' in txt or re.match(r'By \w+ing .*,$',txt): continue
        keep.append(g)
       a['movable']=keep
     c=t.get('cloze')
     if c and c.get('span',{}).get('text')=='plans': c['hintVi']='Danh từ làm chủ ngữ, đi với động từ change.'
     if c and c.get('span',{}).get('text')=='caused': c['hintVi']='Động từ ở dạng phân từ quá khứ sau has previously.'
 json.dump(d,open(fn,'w'),ensure_ascii=False,indent=1)
print('round4 done')
