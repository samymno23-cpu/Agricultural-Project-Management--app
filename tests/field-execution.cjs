const { readFileSync } = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const html = readFileSync(path.join(__dirname,'..','index.html'),'utf8')
const script = html.match(/<script>\s*([\s\S]+?)<\/script>/)[1]
const els = new Map()
const document = { getElementById(id) { if (!els.has(id)) els.set(id,{}); return els.get(id) } }
const { applyOperation, plannedRemainder, details } = new Function('document','localStorage',script+'\nreturn { applyOperation, plannedRemainder, details };')(document,{ getItem:()=>null })
const plan = {t:'تسميد',m:'اختبار',date:'2026-12-21',zone:'15',area:'14',plan:true,basis:'لكل فدان',items:[{n:'Mg',rate:3,q:42}]}
const farm = {logs:[plan],kg:0,stock:{Mg:100},stockLogs:[]}
const actual = {...plan,plan:false,area:'8',items:[{n:'Mg',rate:3,q:24}]}
applyOperation(farm,0,actual,true)
assert.equal(farm.stock.Mg,76)
assert.equal(farm.logs[1].area,'6')
assert.equal(farm.logs[1].items[0].q,18)
assert.equal(farm.logs[1].plan,true)
const before=JSON.stringify(farm)
assert.throws(()=>applyOperation(farm,1,{...actual,area:'7'},true),/لا تتعدى/)
assert.equal(JSON.stringify(farm),before)
applyOperation(farm,1,{...actual,area:'6',items:[{n:'Mg',rate:3,q:18}]},true)
assert.equal(farm.stock.Mg,58)
assert.equal(farm.logs.length,2)
assert.equal(plannedRemainder({...plan,basis:'إجمالي',items:[{n:'Mg',rate:35,q:35}]},actual,true).items[0].q,15)
assert.match(details({tankLitres:1200,tankCount:1.5,contractor:'تجربة',crew:4}),/1,800 لتر.*مقاول: تجربة.*4 عامل/)
console.log('Field execution tests passed')
