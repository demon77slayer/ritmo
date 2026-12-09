const fs=require('fs'),vm=require('vm'),assert=require('assert'),{webcrypto}=require('crypto');
let code=fs.readFileSync('ABRIR_RITMO.html','utf8').split('<script>').pop().split('</script>')[0].replace(/render\(\);initMedia\(\);\s*$/,'');
let store=new Map(),nodes=new Map(),alerts=[],fail=false;
const storage={getItem:k=>store.get(k)??null,setItem(k,v){if(fail)throw Error('quota');store.set(k,String(v));this[k]=String(v)},removeItem(k){store.delete(k);delete this[k]}};
function el(){return {innerHTML:'',textContent:'',value:'',open:false,hidden:false,children:[],classList:{toggle(){},add(){},remove(){},contains(){return false}},prepend(){},append(){},appendChild(){},insertBefore(){},querySelectorAll(){return[]},querySelector(){return null},showModal(){this.open=true},close(){this.open=false},addEventListener(){},remove(){},style:{},setAttribute(){},removeAttribute(){},getAttribute(){return null},dataset:{},focus(){}}}
const c=vm.createContext({console,location:{protocol:'file:',hostname:''},window:{addEventListener(){},isSecureContext:true},navigator:{onLine:true},AbortSignal,localStorage:storage,document:{getElementById(id){if(!nodes.has(id))nodes.set(id,el());return nodes.get(id)},createElement:el,body:el(),documentElement:el(),activeElement:null},setInterval(){},clearInterval(){},setTimeout(){},clearTimeout(){},alert(x){alerts.push(String(x))},confirm(){return true},prompt(){return 'Variante'},URL,Blob,TextDecoder,TextEncoder,Intl,crypto:webcrypto,btoa,atob});
const run=x=>vm.runInContext(x,c);run(code);for(let f of ['cuenta30.js','pwa/import38.js','pwa/vault38.js'])run(fs.readFileSync(f,'utf8'));let n=0;function ok(v,msg){assert(v,msg);console.log('OK '+msg);n++}

for(let f of ['pwa/ui38.js','pwa/release39.js','pwa/diferencia391.js','pwa/revision394.js','pwa/control397.js','pwa/experience398.js'])run(fs.readFileSync(f,'utf8'));

// Synthetic data only. No actual exercise or participant data.
run(`let ex397=base.find(e=>e.kind==='Repeticiones'&&repIndex.get(e.id)?.g==='Pecho');let exB397=base.find(e=>e.kind==='Repeticiones'&&repIndex.get(e.id)?.g==='Espalda');let entry397=(e,sets)=>({...e,sets});let prior397={id:'hist397',name:'Demo',date:'2026-12-01',routineId:'routine397',startedAt:1000,finishedAt:61000,items:[entry397(ex397,[{w:'2',r:'3',kind397:'warm'},{w:'4',r:'2'}]),entry397(exB397,[{w:'0',r:'2'}])]};s.history=[prior397];s.routines=[{id:'routine397',name:'Plantilla',items:plan23(prior397.items)}];s.active={id:'active397',name:'Registro',date:'2026-12-05',routineId:'routine397',clock27:true,startedAt:Date.now(),schema23:true,items:[entry397(ex397,[{w:'',r:'',done:false},{w:'7',r:'2',done:false}])]}`);
ok(run('addFolder398("Archivo de prueba")&&readMeta398().folders.length===1'),'Crear carpeta');
ok(run('let folder398=readMeta398().folders[0].id;assignFolder398("routine397",folder398)&&readMeta398().assignments.length===1'),'Asignar plantilla sin cambiar contenido');
ok(run('renameFolder398(folder398,"Otra carpeta")&&readMeta398().folders[0].name==="Otra carpeta"'),'Renombrar');
ok(run('validateBackup21(copy23(s)).experience398.assignments[0].folder===folder398'),'Metadatos sobreviven copia');
ok(run('removeFolder398(folder398)&&s.routines.length===1&&s.history.length===1&&readMeta398().assignments.length===0'),'Eliminar carpeta conserva todo');
ok(run('!assignFolder398("ausente","x")&&!addFolder398(" ")'),'Rechaza identificadores y nombres inválidos');
run('recent398(ex397.id);recent398(exB397.id);recent398(ex397.id)');ok(run('readMeta398().recent.join()=== [ex397.id,exB397.id].join()'),'Recientes sin duplicados');
ok(run('favorite(ex397.id)&&s.favorites.includes(ex397.id)&&libraryShort398().includes("Favoritos")'),'Favorito persistente');
fail=true;ok(run('!addFolder398("No guardado")&&readMeta398().folders.length===0'),'Rollback ante fallo');fail=false;
ok(run('monthData398("2026-12",[prior397]).current.length===1&&monthData398("2027-01",[prior397]).previous.length===1'),'Informe cruza año correctamente');
ok(run('monthReportHTML398("2026-12").includes("Mes anterior")&&monthReportHTML398("2026-11").includes("Sin registros")'),'Informe y estado vacío');
ok(run('exerciseStats398(ex397.id)[0].count===2&&exerciseStats398(ex397.id)[0].volume===14'),'Cálculo por ejercicio');
ok(run('exStatsHTML398(ex397.id).includes("hist397")&&exStatsHTML398("desconocido").includes("Sin registros")'),'Gráfica interactiva y estado vacío');
ok(run('liveHTML398().includes("Sin registros confirmados")'),'Mapa ignora series sin confirmar');
run('usePrevious23(0,0);done23(0,0,true)');ok(run('liveHTML398().includes("Pecho")&&liveHTML398().includes("100.0")'),'Mapa cambia tras confirmar');
run('value397(0,0,"w","3")');ok(run('liveHTML398().includes("Sin registros confirmados")'),'Mapa se actualiza al quitar confirmación');
ok(run('timerState398({length:90,left:0,end:1000,state:"running"},2000).state==="done"'),'Temporizador vencido al restaurar');
ok(run('timerState398({length:90,left:37,end:0,state:"paused"}).left===37'),'Pausa restaurada');
run('hydrateTimer398();$("rest-length21").value="60";restStart21()');ok(run('s.active.timer398.state==="running"&&s.active.timer398.length===60'),'Guardar reloj en borrador');
run('restPause21()');ok(run('s.active.timer398.state==="paused"&&s.active.timer398.left>0'),'Pausa persistente');
run('let oldTimer398=s.active.timer398.left;s.active=copy23(s.active);rest21={state:"idle",left:0,end:0,length:90};hydrateTimer398()');ok(run('rest21.state==="paused"&&rest21.left===oldTimer398'),'Restaurar reloj tras recarga simulada');
ok(run('validateBackup21(copy23(s)).active.timer398.state==="paused"'),'Reloj sobrevive copia');
run('subtractTimer398()');ok(run('s.active.timer398.left===Math.max(0,oldTimer398-30)'),'Modificar descanso');
run('resetUI398()');ok(run('s.active.timer398.state==="idle"'),'Reiniciar descanso');
run('done23(0,0,true)');ok(run('!Object.hasOwn(checkedCopy23(s.active),"timer398")'),'Reloj no se conserva en sesión terminada');
ok(run('mergePlan398({history:[prior397],custom:[]}).skipped===1'),'Importación no duplica ID');
ok(run('let other398={...prior397,id:"another398"};mergePlan398({history:[other398],custom:[]}).added.length===1'),'Importación añade sesión nueva');
ok(run('mergePlan398({history:[{...prior397,name:"cambio"}],custom:[]}).conflicts===1'),'No sobrescribe conflicto');
ok(run('mergePlan398({history:[{...prior397,id:"new398",items:[{...prior397.items[0],id:"missing398"}]}],custom:[]}).conflicts===1'),'Omite referencias desconocidas');
ok(run('csvRows398().length===4&&csvCell38("=1+1").charCodeAt(1)===39'),'Exportación y protección de fórmulas');
run('go("social")');ok(run('$("view").innerHTML.includes("Mis datos")&&$("nav").innerHTML.includes("Datos")'),'Navegación a datos');
run('communityUI398()');ok(run('$("view").innerHTML.includes("Laboratorio ficticio")'),'Comunidad de demostración conservada');
ok(run('profile().includes("Añadir historial JSON")&&home().includes("Tu resumen del mes")&&train().includes("Mapa muscular en directo")'),'Accesos nuevos');
console.log('TOTAL '+n);
