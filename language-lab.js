import { topics } from './lab-topics.js'
const equivalents = {
 'admittedly':'it is true that','more than':'to a greater extent than','in practice':'in real situations','for instance':'for example','as a result':'consequently','this means that':'this implies that','one reason':'one explanation','overall':'on balance','in my view':'in my opinion','the issue of':'the question of','one key point':'one important point'
}
// The workspace owns the plan. Only confirmed sentences enter the lab.
const phrases = `
digital devices|ˈdɪdʒɪtəl dɪˈvaɪsɪz|thiết bị số|electronic devices
can now be typed|kən naʊ bi taɪpt|nay có thể được đánh máy|can now be entered using a keyboard
permission slips|pəˈmɪʃən slɪps|phiếu xin phép|consent forms
identify missing replies|aɪˈdentɪfaɪ ˈmɪsɪŋ rɪˈplaɪz|xác định những phản hồi còn thiếu|spot unanswered requests
little additional work|ˈlɪtəl əˈdɪʃənəl wɜːk|ít việc phát sinh|little extra work
save time|seɪv taɪm|tiết kiệm thời gian|reduce the time needed
personal touch|ˈpɜːsənəl tʌtʃ|dấu ấn cá nhân|a personal element
shared document|ʃeəd ˈdɒkjəmənt|tài liệu dùng chung|a document shared by the team
international news|ˌɪntəˈnæʃənəl njuːz|tin tức quốc tế|news from around the world
opposing view|əˈpəʊzɪŋ vjuː|quan điểm đối lập|contrary position
careful guidance|ˈkeəfəl ˈɡaɪdəns|sự hướng dẫn kỹ lưỡng|close guidance
core skills|kɔː skɪlz|kỹ năng cốt lõi|essential skills
secondary schools|ˈsekəndəri skuːlz|các trường trung học|secondary education
academic time|ˌækəˈdemɪk taɪm|thời gian học tập|time spent studying
writing by hand|ˈraɪtɪŋ baɪ hænd|việc viết tay|handwriting
less and less common|les ən les ˈkɒmən|ngày càng ít phổ biến|increasingly rare
everyday life|ˈevrideɪ laɪf|đời sống thường ngày|daily life
young people|jʌŋ ˈpiːpəl|người trẻ|the younger generation
public transport|ˌpʌblɪk ˈtrænspɔːt|giao thông công cộng|public transit
social media|ˌsəʊʃəl ˈmiːdiə|mạng xã hội|social networking platforms
public health|ˌpʌblɪk ˈhelθ|sức khỏe cộng đồng|population health
higher education|ˌhaɪər edʒuˈkeɪʃən|giáo dục đại học|tertiary education
climate change|ˈklaɪmət tʃeɪndʒ|biến đổi khí hậu|changes in the climate
living standards|ˈlɪvɪŋ ˈstændədz|mức sống|standards of living
economic growth|ˌiːkəˈnɒmɪk ɡrəʊθ|tăng trưởng kinh tế|economic expansion
quality of life|ˈkwɒləti əv laɪf|chất lượng cuộc sống|how well people live
job opportunities|dʒɒb ˌɒpəˈtjuːnətiz|cơ hội việc làm|employment prospects
in the long term|ɪn ðə lɒŋ tɜːm|về lâu dài|over time
for example|fər ɪɡˈzɑːmpəl|chẳng hạn|for instance
as a result|æz ə rɪˈzʌlt|do đó|consequently
`.trim().split('\n').map(line=>line.split('|'))

const patterns = [
 [/nhượng bộ/i,'Admittedly, [điểm hợp lý của phía còn lại].','admittedly','ədˈmɪtɪdli','phải thừa nhận rằng'],
 [/so sánh/i,'[A] matters more than [B] when [điều kiện].','more than','mɔː ðən','hơn'],
 [/cụ thể hóa/i,'In practice, [đối tượng] can [hành động cụ thể].','in practice','ɪn ˈpræktɪs','trên thực tế'],
 [/minh họa|ví dụ/i,'For instance, [tình huống cụ thể] illustrates how [cơ chế].','for instance','fər ˈɪnstəns','chẳng hạn'],
 [/hệ quả|kết quả|tác động/i,'As a result, [đối tượng] may [hệ quả].','as a result','æz ə rɪˈzʌlt','do đó'],
 [/cơ chế|giải thích/i,'This means that [thay đổi] can [tác động].','this means that','ðɪs miːnz ðæt','điều này có nghĩa là'],
 [/lý do|nguyên nhân/i,'One reason is that [nguyên nhân cụ thể].','one reason','wʌn ˈriːzən','một lý do'],
 [/kết|chốt|tổng hợp/i,'Overall, [nhận định] because [căn cứ chính].','overall','ˌəʊvərˈɔːl','nhìn chung'],
 [/lập trường|quan điểm/i,'In my view, [lập trường] because [căn cứ].','in my view','ɪn maɪ vjuː','theo quan điểm của tôi'],
 [/diễn đạt lại/i,'The issue of [cụm danh từ] has attracted attention.','the issue of','ði ˈɪʃuː əv','vấn đề về'],
 [/.*/,'One key point is that [luận điểm của đoạn].','one key point','wʌn kiː pɔɪnt','một điểm quan trọng']
]
const pattern=r=>patterns.find(([re])=>re.test(r.title))
const css=`
dialog[open]:has(.t2lab){width:min(980px,96vw)!important;max-width:96vw;max-height:92dvh;padding:0!important;border:none;border-radius:15px;overflow:auto}
#panel:has(.t2lab)>.row,dialog:has(.gw-dialog-body .t2lab)>header{display:none}
#panel:has(.t2lab) #content{padding:0;overflow:visible;max-height:none}
.t2lab{font:16px/1.55 Arial,sans-serif;color:#142e47;background:#f4f7fa;overflow-wrap:anywhere;container-type:inline-size;text-align:left}
.t2lab *{box-sizing:border-box}
.t2lab .bar,.t2lab .tabs,.t2lab .strip{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.t2lab .bar{background:#132e48;color:white;padding:14px 18px;justify-content:space-between;position:sticky;top:0;z-index:1}
.t2lab .bar strong{font-size:19px}
.t2lab button,.t2lab select{border:1px solid #cedae6!important;background:white!important;color:#17344e!important;margin:0!important;padding:9px 12px!important;font:bold 14px/1.35 Arial,sans-serif!important;border-radius:8px!important;cursor:pointer;min-height:40px}
.t2lab .tabs button{background:transparent!important;color:#edf6ff!important;border-color:transparent!important}
.t2lab .tabs button:is(:hover,[aria-pressed=true]){background:white!important;color:#132e48!important}
.t2lab .sheet{padding:20px;display:grid;gap:12px}
.t2lab .strip{justify-content:space-between}
.t2lab .strip strong{font-size:18px;flex:1;min-width:160px}
.t2lab .grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.t2lab .tile{background:white;border:1px solid #d6e1eb;padding:16px;border-radius:12px;min-width:0}
.t2lab .tag{color:#126567;font-size:13px;font-weight:bold;letter-spacing:.3px;display:block;margin-bottom:6px}
.t2lab .en{font-size:17px;font-weight:600}
.t2lab .vi{color:#536880;margin-top:6px;font-size:15px}
.t2lab .hint{background:#ecf4fa;padding:10px 13px;border-radius:8px;margin:10px 0}
.t2lab details{margin-top:10px}
.t2lab summary{font-weight:bold;cursor:pointer;color:#125877}
.t2lab button:hover{background:#edf4fa!important}
.t2lab .pieces{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0}
.t2lab button:disabled{opacity:.48}
@container(max-width:810px){.t2lab .tabs{order:3;width:100%;display:grid;grid-template-columns:1fr 1fr;gap:2px}.t2lab .grid{grid-template-columns:1fr}.t2lab .bar{padding:9px 12px}.t2lab .sheet{padding:12px}.t2lab .tile{padding:12px}.t2lab .tabs button{padding:6px!important;font-size:13px!important}}
`

export function languageLab(root,topic,records,sections,current,year){
 const [term,ipa,meaning,alt,altIpa]=topics[year+'-'+topic.id]
 const topicCard=()=>tile('Cụm theo chủ đề · '+meaning,box('en',term+' /'+ipa+'/'),box('vi','Gần nghĩa · '+alt+' /'+altIpa+'/'))
 const make=(tag,cls='',text='')=>{const el=root.ownerDocument.createElement(tag);el.className=cls;el.textContent=text;return el}
 const box=(cls,text)=>make('div',cls,text)
 const btn=(text,fn)=>{const b=make('button','',text);b.type='button';b.onclick=fn;return b}
 const tile=(title,...parts)=>{const t=box('tile');t.append(box('tag',title),...parts);return t}
 const pairs=r=>[box('en',r.en),box('vi',r.vi||r.idea)]
 const all=[...records.values()].filter(r=>r.en)
 const first=records.get('intro1')?.en?records.get('intro1'):topic.intro?.paraphrase?.primary || {en:topic.question}
 if(!records.get('intro1')?.en&&first?.en)all.unshift({...first,section:'intro',mark:'S1',title:'Diễn đạt lại đề'})
 const bar=box('bar'),tabs=box('tabs'),sheet=box('sheet'),select=make('select')
 root.classList.add('t2lab')
 root.replaceChildren(make('style','',css),bar,sheet)
 bar.append(make('strong','','Language Lab'),tabs)
 if(!root.classList.contains('gw-lab'))bar.append(btn('Đóng',()=>root.closest('dialog')?.close()))
 select.setAttribute('aria-label','Đoạn đã chốt')
 for(const key in sections)if(all.some(r=>r.section===key)){const opt=make('option','',sections[key]);opt.value=key;select.append(opt)}
 if([...select.options].some(o=>o.value===current))select.value=current
 let active=0
 const names=['Diễn đạt lại','Từ vựng','Cấu trúc câu','Liên kết lập luận']
 names.forEach((name,i)=>tabs.append(btn(name,()=>{active=i;draw()})))
 select.onchange=draw
 function draw(){
  root.closest('dialog')?.scrollTo(0,0)
  ;[...tabs.children].forEach((b,i)=>b.setAttribute('aria-pressed',String(active===i)))
  const strip=box('strip'),grid=box('grid')
  strip.append(make('strong','',topic.title))
  if(active)strip.append(select)
  sheet.replaceChildren(strip)
  const rows=all.filter(r=>r.section===select.value)
  if(!active){
   grid.append(tile('ĐỀ GỐC',box('',topic.question)),tile('DIỄN ĐẠT LẠI',...pairs(first)))
   sheet.append(grid,topicCard())
   const intro=records.get('intro1')
   const swaps=phrases.filter(([w,,,alt])=>alt&&first.en.toLowerCase().includes(w))
   if(swaps.length)sheet.append(tile('Cụm gần nghĩa',...swaps.map(([w,,,alt])=>box('',w+' → '+alt))))
   sheet.append(tile('Cách chuyển cấu trúc',box('',intro?.structure||first.note_vi||'Giữ nguyên đối tượng, phạm vi và mức độ của đề.')))
   const stance=records.get('intro2')
   if(stance?.en)sheet.append(tile('Lập trường đã chọn',...pairs(stance)))
   const variants=topic.intro?.paraphrase?.alternatives||[]
   for(const v of variants.filter(v=>v.en&&v.en!==first.en).slice(0,2))sheet.append(tile('Cách viết khác',...pairs(v)))
  }else if(active===1){
   sheet.append(topicCard())
   const seen=new Set([term])
   for(const r of rows){
    const matched=phrases.filter(([word])=>r.en.toLowerCase().includes(word)&&!seen.has(word))
    if(!matched.length){
     const [,,word,ipa,vi]=pattern(r)
     matched.push([word,ipa,vi,equivalents[word],true])
    }
    for(const [word,ipa,vi,syn,extra] of matched){
     seen.add(word)
     const card=tile(r.mark+' · '+r.title,box('en',word),box('vi','/'+ipa+'/'),box('',vi))
     if(syn)card.append(box('vi','Gần nghĩa · '+syn))
     if(extra)card.append(box('vi','Gợi ý dùng khi viết lại câu dưới đây'))
     card.append(box('hint',r.en),box('vi',r.vi||r.idea))
     if(extra)card.append(box('vi','Khung thay thế · '+pattern(r)[1]))
     if(r.words?.length && word===matched[0][0]){
      const cues=r.words.filter(w=>!matched.some(([key])=>w.toLowerCase().includes(key))&&r.en.toLowerCase().includes(w.toLowerCase()))
      if(cues.length)card.append(box('vi','Trong câu · '+cues.join(' · ')))
     }
     grid.append(card)
    }
   }
   sheet.append(grid)
  }else{
   rows.forEach((r,i)=>{
    const prev=rows[i-1]||(r.section==='conclusion'?all.filter(v=>v.section==='body2').at(-1):null)
    const card=tile(r.mark+' · '+r.title)
    if(active===3&&prev)card.append(box('vi',prev.idea||prev.vi),box('hint',r.structure||prev.title+' → '+r.title))
    card.append(box('',r.idea||r.vi))
    if(active===3&&prev){
     const [,,link,,meaning]=pattern(r)
     card.append(box('vi','Gợi ý diễn đạt · '+link+' ('+meaning+')'))
    }
    if(active===2){
     const cue=r.words?.find(w=>w.length>3&&r.en.toLowerCase().includes(w.toLowerCase()))
     const start=cue?r.en.toLowerCase().indexOf(cue.toLowerCase()):-1
     card.append(box('hint',start<0?pattern(r)[1]:r.en.slice(0,start)+'[…]'+r.en.slice(start+cue.length)))
    }
    const details=make('details')
    details.append(make('summary','','Xem câu minh họa'),...pairs(r))
    card.append(details)
    if(active===2)exercise(card,r.en)
    sheet.append(card)
   })
  }
  if(!records.size||select.options.length<4)sheet.append(box('vi','Chốt thêm ý trong Guided Writing để mở ví dụ cho từng đoạn.'))
 }
 function exercise(card,en){
  const chunks=en.trim().split(/\s+/),size=Math.ceil(chunks.length/4),parts=[]
  while(chunks.length)parts.push(chunks.splice(0,size).join(' '))
  if(parts.length<2)return
  const task=make('details'),pieces=box('pieces'),answer=box('hint')
  answer.setAttribute('aria-live','polite')
  task.append(make('summary','','Luyện ghép câu'),pieces,answer)
  const chosen=[]
  for(const part of [...parts.slice(1),parts[0]]){
   const b=btn(part,()=>{
    chosen.push(part);b.disabled=true
    answer.textContent=chosen.join(' ')
    if(chosen.length===parts.length)answer.textContent+=chosen.join(' ')===parts.join(' ')?' ✓ Đúng thứ tự':' · Thử lại theo câu minh họa.'
   })
   pieces.append(b)
  }
  task.append(btn('Làm lại',()=>{chosen.length=0;answer.textContent='';for(const b of pieces.children)b.disabled=false}))
  card.append(task)
 }
 draw()
}
