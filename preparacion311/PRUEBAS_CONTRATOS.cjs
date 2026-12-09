const a=require('node:assert/strict'),l=require('../laboratorio395-core.js'),c=require('./contratos_lab.cjs');let n=0;function test(t,f){f();n++;console.log('OK '+t)}
const img=(r,g,b)=>l.describe(Uint8Array.from(Array.from({length:1024},()=>[r,g,b,255]).flat()));let red=img(240,10,10),blue=img(10,10,240),refs=[{label:'roja',descriptor:red},{label:'azul',descriptor:blue}];
test('Referencia sintética exacta',()=>a.equal(c.evaluateReferences311([{descriptor:red,expected:'roja'}],refs).correct,1));
test('Ambigüedad se contabiliza como abstención',()=>a.equal(c.evaluateReferences311([{descriptor:red,expected:'roja'}],[refs[0],{label:'otra',descriptor:red}]).abstained,1));
test('No se interpreta similitud como probabilidad',()=>a.deepEqual(Object.keys(c.evaluateReferences311([],refs)).sort(),['abstained','cases','correct','incorrect']));
const row={source:'watch-demo',id:'demo-a',start:'2026-01-01T10:00:00Z',end:'2026-01-01T10:05:00Z',heartRate:70};const packet={format:'ritmo-wearable-lab',version:1,synthetic:true,sessions:[row,row]};
test('Reloj: duplicado exacto y descarte biométrico',()=>{let x=c.watchPreview311(packet);a.equal(x.duplicates,1);a.equal(x.records.length,1);a(!('heartRate' in x.records[0]))});
test('Reloj: conflicto de ID bloquea vista previa',()=>a.throws(()=>c.watchPreview311({...packet,sessions:[row,{...row,end:'2026-01-01T10:07:00Z'}]})));
test('Reloj: no acepta sesión real',()=>a.throws(()=>c.watchPreview311({...packet,synthetic:false})));
test('Widget: contrato no contiene datos personales',()=>a.deepEqual(c.widgetFixture311({synthetic:true,diary:'secreto',history:[row]}).actions,['open-routines','open-history','open-library']));
test('Widget: solo datos ficticios',()=>a.throws(()=>c.widgetFixture311({synthetic:false})));
let p={synthetic:true,owner:'lab_a',viewer:'lab_b',scope:'template-title'};
test('Comunidad: privado por defecto',()=>a.equal(c.visibility311(p),false));
test('Profesional: autorización explícita acotada',()=>{a(c.visibility311({...p,approved:true}));for(let scope of ['history','diary','account'])a(!c.visibility311({...p,approved:true,scope}))});
test('Bloqueo y revocación prevalecen',()=>{a(!c.visibility311({...p,approved:true,blocked:true}));a(!c.visibility311({...p,approved:true,revoked:true}))});
test('No admite cuentas reales',()=>a(!c.visibility311({...p,approved:true,viewer:'real'})));console.log('TOTAL '+n)
