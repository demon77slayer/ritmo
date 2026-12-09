const fs=require('fs'),vm=require('vm'),assert=require('assert'),{webcrypto}=require('crypto');
let code=fs.readFileSync('ABRIR_RITMO.html','utf8').split('<script>').pop().split('</script>')[0].replace(/render\(\);initMedia\(\);\s*$/,'');
let store=new Map(),nodes=new Map(),alerts=[],fail=false;
const storage={getItem:k=>store.get(k)??null,setItem(k,v){if(fail)throw Error('quota');store.set(k,String(v));this[k]=String(v)},removeItem(k){store.delete(k);delete this[k]}};
function el(){return {innerHTML:'',textContent:'',value:'',open:false,hidden:false,children:[],classList:{toggle(){},add(){},remove(){},contains(){return false}},prepend(){},append(){},appendChild(){},insertBefore(){},querySelectorAll(){return[]},querySelector(){return null},showModal(){this.open=true},close(){this.open=false},addEventListener(){},remove(){},style:{},setAttribute(){},removeAttribute(){},getAttribute(){return null},dataset:{},focus(){}}}
const c=vm.createContext({console,location:{protocol:'file:',hostname:''},window:{addEventListener(){},isSecureContext:true},navigator:{onLine:true},AbortSignal,localStorage:storage,document:{getElementById(id){if(!nodes.has(id))nodes.set(id,el());return nodes.get(id)},createElement:el,body:el(),documentElement:el(),activeElement:null},setInterval(){},clearInterval(){},setTimeout(){},clearTimeout(){},alert(x){alerts.push(String(x))},confirm(){return true},prompt(){return 'Variante'},URL,Blob,TextDecoder,TextEncoder,Intl,crypto:webcrypto,btoa,atob});
const run=x=>vm.runInContext(x,c);run(code);for(let f of ['cuenta30.js','pwa/import38.js','pwa/vault38.js'])run(fs.readFileSync(f,'utf8'));let n=0;function ok(v,msg){assert(v,msg);console.log('OK '+msg);n++}

for(let f of ['pwa/ui38.js','pwa/release39.js','pwa/diferencia391.js','pwa/revision394.js','pwa/control397.js','pwa/experience398.js','pwa/personal311.js'])run(fs.readFileSync(f,'utf8'));

// Synthetic data only. No actual exercise or participant data.
run(`let ex397=base.find(e=>e.kind==='Repeticiones'&&repIndex.get(e.id)?.g==='Pecho');let exB397=base.find(e=>e.kind==='Repeticiones'&&repIndex.get(e.id)?.g==='Espalda');let entry397=(e,sets)=>({...e,sets});let prior397={id:'hist397',name:'Demo',date:'2026-12-01',routineId:'routine397',startedAt:1000,finishedAt:61000,items:[entry397(ex397,[{w:'2',r:'3',kind397:'warm'},{w:'4',r:'2'}]),entry397(exB397,[{w:'0',r:'2'}])]};s.history=[prior397];s.routines=[{id:'routine397',name:'Plantilla',items:plan23(prior397.items)}];s.active={id:'active397',name:'Registro',date:'2026-12-05',routineId:'routine397',clock27:true,startedAt:Date.now(),schema23:true,items:[entry397(ex397,[{w:'',r:'',done:false},{w:'7',r:'2',done:false}])]}`);

ok(run('read311().cards.length===10&&home().includes("Mi panel")'),'Default shortcuts and home');
ok(run('toggleCard311("monthly")&&!read311().cards.includes("monthly")'),'Hide shortcut');
ok(run('toggleCard311("monthly")&&moveCard311("monthly",-1)&&read311().cards.at(-2)==="monthly"'),'Restore and reorder');
ok(run('!toggleCard311("bad")&&!moveCard311("bad",1)'),'Reject invalid cards');
ok(run('diarySave311("2026-12-05","Nota ficticia")&&read311().notes.length===1'),'Private note');
ok(run('diarySave311("2026-12-05","Otra nota")&&read311().notes.length===1'),'Edit without duplicate');
ok(run('!diarySave311("2026-02-30","X")&&!diarySave311("2026-12-05","x".repeat(501))'),'Reject invalid date and length');
ok(run('eventSave311("2026-12-05","routine397")&&eventSave311("2026-12-06","rest")&&read311().events.length===2'),'Manual calendar');
ok(run('!eventSave311("2026-12-05","bad")'),'Reject unknown template');
ok(run('validateBackup21(copy23(s)).personal311.notes[0].text==="Otra nota"'),'Backup preserves metadata');
ok(run('personalMeta311({cards:["bad","monthly","monthly"],notes:[{date:"bad",text:"x"}],events:[{date:"2026-12-05",kind:"routine",routine:"bad"}]}).cards.join()==="monthly"'),'Sanitize restored metadata');
fail=true;ok(run('!diarySave311("2026-12-07","Fallará")&&read311().notes.length===1'),'Rollback when storage fails');fail=false;
ok(run('diarySave311("2026-12-05","")&&read311().notes.length===0'),'Clear note');
ok(run('eventSave311("2026-12-05","")&&read311().events.length===1'),'Clear calendar tag');
ok(run('related311(ex397.id).length>0&&related311(ex397.id).every(e=>e.id!==ex397.id&&e.kind===ex397.kind&&(repIndex.get(e.id)?.g||e.g)===(repIndex.get(ex397.id)?.g||ex397.g))'),'Catalog relation group/type');
ok(run('related311(ex397.id,"not-a-material").length===0'),'No invented match');
ok(run('compareData311(prior397,prior397)[0].records===validRows397(prior397).length'),'Comparison counts actual rows');
ok(run('templateSVG311({name:"secret",items:[{n:"<script>alert(1)</script>",sets:[{w:"SECRET"}]}]}).includes("&lt;script&gt;")&&!templateSVG311({name:"secret",items:[{n:"A",sets:[{w:"SECRET"}]}]}).includes("SECRET")'),'Visual template escapes text and excludes loads');
ok(run('importReview311({source:"CSV",sessions:[prior397],duplicates:0,blocked:0,unknown:[],notes:0,skipped:[]}).possiblyRepeated===1'),'Possible duplicates flagged');
run('diary311("2026-12-05")');ok(run('$("modal").innerHTML.includes("Diario privado")'),'Diary UI');
run('calendar311("2026-12-05")');ok(run('$("modal").innerHTML.includes("Descanso")'),'Calendar UI');
run('academy311()');ok(run('$("modal").innerHTML.includes("Academy 2.0")'),'Academy UI');
run('alternatives311(ex397.id)');ok(run('$("modal").innerHTML.includes("Fichas relacionadas")'),'Alternatives UI');
run('s.active=null; s.draft27=null');ok(run('blankTemplate311(0)&&s.draft27.items.length===0&&s.active===null'),'Blank template no timer');
ok(run('toggleCard311("classic")&&!home().includes("Tu resumen del mes")&&toggleCard311("classic")&&home().includes("Tu resumen del mes")'),'Classic home optional and recoverable');
(async()=>{run(`importHistory38();$('unit38').value='kg';$('dist38').value='km';let slow311,fast311;let csvSlow311='title,start_time,end_time,exercise_title,weight_kg,reps\\nOld,2026-12-01 10:00:00,2026-12-01 10:05:00,Press de banca,2,3';let csvFast311=csvSlow311.replace('Old','New');$('csv38').files=[{size:100,text:()=>new Promise(r=>slow311=r)}];let slowTask311=previewHistory38();$('csv38').files=[{size:100,text:()=>new Promise(r=>fast311=r)}];let fastTask311=previewHistory38();fast311(csvFast311)`);await run('fastTask311');run('slow311(csvSlow311)');await run('slowTask311');ok(run('preview38?.sessions?.[0]?.name==="New"'),'Late CSV preview cannot replace newer file');console.log('TOTAL '+n)})().catch(e=>{console.error(e);process.exitCode=1});
