const a=require('node:assert/strict'),c=require('./core.js');let s=c.initial(),n=0;function test(t,f){f();n++;console.log('OK '+t)}
test('Compatible con datos 398 anteriores',()=>{a(c.validate(s));a.equal(c.demoMeta311(s).cards.length,6)});
test('Ocultar y volver a mostrar acceso',()=>{c.cardDemo311(s,'catalog');a(!c.demoMeta311(s).cards.includes('catalog'));c.cardDemo311(s,'catalog');a(c.demoMeta311(s).cards.includes('catalog'))});
test('Reordenar accesos',()=>{c.cardDemo311(s,'catalog',-1);a.equal(c.demoMeta311(s).cards.at(-2),'catalog')});
test('Notas guardadas por fecha, sin duplicar',()=>{c.noteDemo311(s,'2026-12-05','Ejemplo');c.noteDemo311(s,'2026-12-05','Editado');a.deepEqual(c.demoMeta311(s).notes,[{date:'2026-12-05',text:'Editado'}])});
test('Borrar nota',()=>{c.noteDemo311(s,'2026-12-05','');a.equal(c.demoMeta311(s).notes.length,0)});
test('Rechazar fecha y longitud inválidas',()=>{a.throws(()=>c.noteDemo311(s,'2026-02-30','x'));a.throws(()=>c.noteDemo311(s,'2026-12-05','x'.repeat(301)))});
test('Agenda manual y descanso',()=>{c.agendaDemo311(s,'2026-12-05','sample');c.agendaDemo311(s,'2026-12-06','rest');a.equal(c.demoMeta311(s).events.length,2)});
test('Rechazar plantilla inexistente',()=>a.throws(()=>c.agendaDemo311(s,'2026-12-05','bad')));
test('Fichas relacionadas según grupo y material',()=>{a.deepEqual(c.demoRelated311(1),[2]);a.deepEqual(c.demoRelated311(1,'Barra'),[])});
test('Comparar sesiones guardadas sin recomendaciones',()=>{s.active=c.newSession(s.routines[0]);s.active.items[0].rows[0]={w:'3',r:'4',done:true};c.finishState(s);a.equal(c.comparisonDemo311(s.history[0],s.history[0])[0].count,1)});
test('Tarjeta excluye nombre privado, datos y registros',()=>{let x=c.svgDemo311({name:'SECRET',items:[0,1]});a(x.includes('Press de banca'));a(!x.includes('SECRET'));a(!x.includes('repeticiones'))});
test('Metadatos sobreviven recarga en mismo origen',()=>{let store={getItem:k=>k===c.KEY?JSON.stringify(s):null};a.equal(c.load(store).state.personal311.events.length,2)});
test('Metadatos inválidos no restaurados',()=>a.throws(()=>c.validate({...s,personal311:{cards:['bad'],notes:[],events:[]}})));
console.log('TOTAL '+n)
