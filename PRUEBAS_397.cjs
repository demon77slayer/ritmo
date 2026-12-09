const fs=require('fs'),vm=require('vm'),assert=require('assert'),{webcrypto}=require('crypto');
let code=fs.readFileSync('ABRIR_RITMO.html','utf8').split('<script>').pop().split('</script>')[0].replace(/render\(\);initMedia\(\);\s*$/,'');
let store=new Map(),nodes=new Map(),alerts=[],fail=false;
const storage={getItem:k=>store.get(k)??null,setItem(k,v){if(fail)throw Error('quota');store.set(k,String(v));this[k]=String(v)},removeItem(k){store.delete(k);delete this[k]}};
function el(){return {innerHTML:'',textContent:'',value:'',open:false,hidden:false,children:[],classList:{toggle(){},add(){},remove(){},contains(){return false}},prepend(){},append(){},appendChild(){},insertBefore(){},querySelectorAll(){return[]},querySelector(){return null},showModal(){this.open=true},close(){this.open=false},addEventListener(){},remove(){},style:{},setAttribute(){},removeAttribute(){},getAttribute(){return null},dataset:{},focus(){}}}
const c=vm.createContext({console,location:{protocol:'file:',hostname:''},window:{addEventListener(){},isSecureContext:true},navigator:{onLine:true},AbortSignal,localStorage:storage,document:{getElementById(id){if(!nodes.has(id))nodes.set(id,el());return nodes.get(id)},createElement:el,body:el(),documentElement:el(),activeElement:null},setInterval(){},clearInterval(){},setTimeout(){},clearTimeout(){},alert(x){alerts.push(String(x))},confirm(){return true},prompt(){return 'Variante'},URL,Blob,TextDecoder,TextEncoder,Intl,crypto:webcrypto,btoa,atob});
const run=x=>vm.runInContext(x,c);run(code);for(let f of ['cuenta30.js','pwa/import38.js','pwa/vault38.js'])run(fs.readFileSync(f,'utf8'));let n=0;function ok(v,msg){assert(v,msg);console.log('OK '+msg);n++}

for(let f of ['pwa/ui38.js','pwa/release39.js','pwa/diferencia391.js','pwa/revision394.js','pwa/control397.js'])run(fs.readFileSync(f,'utf8'));

// Synthetic data only. No actual exercise or participant data.
run(`let ex397=base.find(e=>e.kind==='Repeticiones'&&repIndex.get(e.id)?.g==='Pecho');let exB397=base.find(e=>e.kind==='Repeticiones'&&repIndex.get(e.id)?.g==='Espalda');let entry397=(e,sets)=>({...e,sets});let prior397={id:'hist397',name:'Demo',date:'2026-12-01',routineId:'routine397',startedAt:1000,finishedAt:61000,items:[entry397(ex397,[{w:'2',r:'3',kind397:'warm'},{w:'4',r:'2'}]),entry397(exB397,[{w:'0',r:'2'}])]};s.history=[prior397];s.routines=[{id:'routine397',name:'Plantilla',items:plan23(prior397.items)}];s.active={id:'active397',name:'Registro',date:'2026-12-05',routineId:'routine397',clock27:true,startedAt:Date.now(),schema23:true,items:[entry397(ex397,[{w:'',r:'',done:false},{w:'7',r:'2',done:false}])]}`);
ok(run('aggregate397([prior397]).series===3&&aggregate397([prior397]).volume===14&&aggregate397([prior397]).reps===7'),'Suma registros válidos, carga y repeticiones; no cuenta dos veces músculos');
ok(run('aggregate397([prior397]).groups.Pecho===2&&aggregate397([prior397]).groups.Espalda===1'),'Distribución por grupo exacta');
ok(run('aggregate397([s.active],true).series===0'),'La sesión abierta excluye registros sin marcar');
ok(run('aggregate397([prior397]).duration===60'),'Duración conocida en segundos');
ok(run('aggregate397([{date:"2026-12-01",items:[]}]).knownDuration===0'),'No inventa duración');
ok(run('previous23(s.active,0).date==="2026-12-01"&&rows22(s.active.items[0],0,"active").includes("Anterior")'),'Columna anterior y fecha disponibles');
ok(run('s.active.items[0].sets[0].w===""&&usePrevious23(0,0)&&s.active.items[0].sets[0].w==="2"&&!s.active.items[0].sets[0].done'),'Copiar referencia voluntaria no confirma registro');
ok(run('done23(0,0,true),aggregate397([s.active],true).series===1'),'El check actualiza el registro');
ok(run('kindChange397(0,0,"warm")&&safeKind397(s.active.items[0].sets[0])==="warm"&&!kindChange397(0,0,"__proto__")'),'Etiqueta validada');
ok(run('groupChange397(0,"A")&&s.active.items[0].group397==="A"&&!groupChange397(0,"Z")'),'Grupo validado');
ok(run('let cp397=validateBackup21(copy23(s));cp397.active.items[0].group397==="A"&&cp397.active.items[0].sets[0].kind397==="warm"'),'Copia conserva etiquetas');
ok(run('period397(7,new Date("2026-12-05T12:00:00")).current.length===1&&period397(7,new Date("2026-12-05T12:00:00")).previous.length===0'),'Periodo inclusivo y anterior no se solapan');
ok(run('week397("2026-12-05")[0].key==="2026-11-30"&&week397("2026-12-05")[1].rows.length===1'),'Semana empieza lunes y agrupa fechas');
ok(run('distribution397(aggregate397([prior397])).includes("66.7")&&radar397(aggregate397([prior397]),aggregate397([])).includes("polygon")'),'Barras y gráfico comparativo');
ok(run('home().includes("Estadísticas")&&profile().includes("Calendario")&&train().includes("Mapa y distribución")'),'Accesos a paneles en interfaz');
ok(run('sessionDetails22(prior397).includes("Calentamiento")'),'Historial muestra etiquetas');
ok(run('$("session-note397").value="Nota ficticia <texto>";saveSessionNote397(0)&&s.active.items[0].note397==="Nota ficticia <texto>"'),'Nota por sesión guardada');
ok(run('validateBackup21(copy23(s)).active.items[0].note397==="Nota ficticia <texto>"'),'Nota sobrevive a restauración');
fail=true;ok(run('!value397(0,0,"w","99")&&s.active.items[0].sets[0].w==="2"&&s.active.items[0].sets[0].done===true'),'Error de guardado revierte campo y confirmación');fail=false;
ok(run('value397(0,0,"w","3")&&s.active.items[0].sets[0].done===false'),'Editar una serie retira confirmación');
ok(run('finish();$("modal").innerHTML.includes("No hay registros confirmados")&&!!s.active'),'Finalizar vacío permite continuar sin borrar');
run('s.active=null');ok(run('train().includes("Consultar rutina y registros")'),'Vista de rutina sin activar cronómetro');
ok(run('routineChartHTML397([prior397],"reps").includes("7")&&routineChartHTML397([{date:"2026-12-01",items:[]}],"duration").includes("Sin datos")'),'Gráfica de rutina usa datos conocidos');
ok(run('aggregate397([]).series===0&&distribution397(aggregate397([])).includes("Sin registros")'),'Sin datos: estado vacío');
console.log('TOTAL '+n);
