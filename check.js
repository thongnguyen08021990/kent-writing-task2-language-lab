import {topics} from './lab-topics.js'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const read=name=>JSON.parse(readFileSync(name+'.json','utf8'))
assert.equal(Object.keys(topics).length,270)
for(const [year,n,p,b] of [[2025,115,283,1407],[2026,155,336,1368]]){
 const data=read(year)
 assert.equal(Object.keys(data).length,n)
 let profiles=0,branches=0
 for(const [id,t] of Object.entries(data)){
  const key=year+'-'+id, pair=topics[key]
  assert(t.question&&pair.length===5&&pair.every(v=>v.trim())&&pair[0]!==pair[3],key)
  for(const s of Object.values(t.stances)){
   profiles++
   for(const k of ['body1','body2']){
    const routes=Object.values(s[k])
    assert(routes.length,key)
    branches+=routes.length
    for(const rows of routes)assert(Object.keys(rows).length&&Object.values(rows).every(r=>r.en&&r.section===k),key)
   }
   assert(s.intro.intro1&&Object.keys(s.conclusion).length,key)
  }
 }
 assert.equal(profiles,p);assert.equal(branches,b)
 console.log({year,n,profiles,branches})
}
for(const k of ['positive','negative'])assert(read('handwriting')[k].intro2.en)
