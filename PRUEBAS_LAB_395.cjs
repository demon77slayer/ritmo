const assert=require('node:assert/strict'), lab=require('./laboratorio395-core.js');
let count=0;function test(name,fn){fn();count++;console.log('OK '+name)}
const img=(r,g,b)=>Uint8Array.from(Array.from({length:1024},()=>[r,g,b,255]).flat());const red=lab.describe(img(240,10,10)),blue=lab.describe(img(10,10,240)),white=lab.describe(img(255,255,255));
const refs=[{label:'roja',descriptor:red},{label:'azul',descriptor:blue}];
test('56 componentes finitos',()=>assert(red.length===56&&red.every(Number.isFinite)));
test('identidad descriptor y distancia',()=>assert.equal(lab.distance(red,red),0));
test('coincidencia exacta de referencia',()=>assert.equal(lab.match(red,refs).candidates[0],'roja'));
test('ambigüedad no se vende como identificación',()=>assert.equal(lab.match(red,[refs[0],{label:'otra',descriptor:red}]).status,'uncertain'));
test('referencia no válida rechazada',()=>assert.throws(()=>lab.match(red,[{label:'a',descriptor:[1]}])));
test('sin referencias rechazado',()=>assert.throws(()=>lab.match(red,[])));
const row={source:'healthkit-demo',id:'demo-a',start:'2026-01-01T10:00:00Z',end:'2026-01-01T10:10:00Z',calories:200,location:'ignored',heartRate:70};const packet={format:'ritmo-wearable-lab',version:1,synthetic:true,sessions:[row]};
test('adaptador ficticio normaliza tiempo y descarta campos sensibles',()=>{let [r]=lab.normalizeWatch(packet);assert.equal(r.seconds,600);assert.deepEqual(Object.keys(r).sort(),['end','id','seconds','source','start']);});
test('no duplica origen e id',()=>assert.equal(lab.normalizeWatch({...packet,sessions:[row,row]}).length,1));
test('rechaza registros no ficticios',()=>assert.throws(()=>lab.normalizeWatch({...packet,synthetic:false})));
test('rechaza fuente ajena',()=>assert.throws(()=>lab.normalizeWatch({...packet,sessions:[{...row,source:'healthkit'}]})));
test('rechaza rango inválido',()=>assert.throws(()=>lab.normalizeWatch({...packet,sessions:[{...row,end:row.start}]})));
test('rechaza fechas sin zona o id no sintético',()=>{assert.throws(()=>lab.normalizeWatch({...packet,sessions:[{...row,start:'2026-01-01T10:00:00'}]}));assert.throws(()=>lab.normalizeWatch({...packet,sessions:[{...row,id:'real-a'}]}));});
console.log('TOTAL '+count);
