const fs=require('fs'),vm=require('vm'),assert=require('assert'),{webcrypto}=require('crypto');
let code=fs.readFileSync('ABRIR_RITMO.html','utf8').split('<script>').pop().split('</script>')[0].replace(/render\(\);initMedia\(\);\s*$/,'');
let store=new Map(),nodes=new Map(),alerts=[],fail=false;
const storage={getItem:k=>store.get(k)??null,setItem(k,v){if(fail)throw Error('quota');store.set(k,String(v));this[k]=String(v)},removeItem(k){store.delete(k);delete this[k]}};
function el(){return {innerHTML:'',textContent:'',value:'',open:false,hidden:false,children:[],classList:{toggle(){},add(){},remove(){},contains(){return false}},prepend(){},append(){},appendChild(){},insertBefore(){},querySelectorAll(){return[]},querySelector(){return null},showModal(){this.open=true},close(){this.open=false},addEventListener(){},remove(){},style:{},setAttribute(){},removeAttribute(){},getAttribute(){return null},dataset:{},focus(){}}}
const c=vm.createContext({console,location:{protocol:'file:',hostname:''},window:{addEventListener(){},isSecureContext:true},navigator:{onLine:true},AbortSignal,localStorage:storage,document:{getElementById(id){if(!nodes.has(id))nodes.set(id,el());return nodes.get(id)},createElement:el,body:el(),documentElement:el(),activeElement:null},setInterval(){},clearInterval(){},setTimeout(){},clearTimeout(){},alert(x){alerts.push(String(x))},confirm(){return true},prompt(){return 'Variante'},URL,Blob,TextDecoder,TextEncoder,Intl,crypto:webcrypto,btoa,atob});
const run=x=>vm.runInContext(x,c);run(code);for(let f of ['cuenta30.js','pwa/import38.js','pwa/vault38.js'])run(fs.readFileSync(f,'utf8'));let n=0;function ok(v,msg){assert(v,msg);console.log('OK '+msg);n++}

for(let f of ['pwa/ui38.js','pwa/release39.js','pwa/diferencia391.js','pwa/revision394.js'])run(fs.readFileSync(f,'utf8'));
// Synthetic records; no workout recommendations or real account data.
ok(run('home().includes("Consultar historial")&&profile().includes("Texto grande")'),'Accesos Free simplificados');
ok(run('historyRows394().length===0'),'Historial vacío');
run('s.history=[{id:"test1",name:"Registro alfa",date:"2026-01-03",items:[{id:base[0].id,n:"Prueba de máquina",sets:[]}]},{id:"test2",name:"Registro beta",date:"2026-01-04",items:[]}]');
ok(run('historyRows394()[0].h.id==="test2"'),'Orden por fecha');
ok(run('historyRows394("MAQUINA").length===1&&historyRows394("alfa 2026")[0].h.id==="test1"'),'Búsqueda normalizada y por fecha');
ok(run('historyRows394("no encontrado").length===0'),'No inventa resultados');
ok(run('textSize394("grande")&&localStorage.getItem("ritmo38-large")==="1"&&textSize394("normal")'),'Texto grande gratuito y persistente');
ok(run('!textSize394("invalido")'),'Preferencia desconocida rechazada');
fail=true;ok(run('!textSize394("grande")&&localStorage.getItem("ritmo38-large")==="0"'),'Error de cuota no modifica preferencia');fail=false;
run('s.routines=[{id:"a",name:"=Prueba A",items:[base[0],base[1]]},{id:"b",name:"Prueba B",items:[base[1],base[2]]}]');
ok(run('templateRows394(s.routines[0],s.routines[1]).length===3'),'Comparación sin duplicar ejercicios compartidos');
ok(run('templateRows394(s.routines[0],s.routines[1]).filter(x=>x.a&&x.b).length===1'),'Presencia en ambas plantillas');
ok(run('!compare394()&&!s.active'),'Free no abre comparación ni inicia cronómetro');
run('planDemo26("annual")');
ok(run('compare394()===true&&!s.active&&!s.draft27'),'Plus abre herramienta sin iniciar sesión');
run('$("comp-a394").value="0";$("comp-b394").value="1"');
ok(run('selection394().rows.length===3&&comparisonCSV394(selection394()).includes("\'=Prueba A")'),'CSV protege fórmulas en nombre personalizado');
ok(run('!comparisonCSV394(selection394()).includes("Registro alfa")'),'CSV no incluye historial personal');
run('$("comp-b394").value="0"');ok(run('selection394()===null'),'No compara una plantilla consigo misma');
run('planDemo26(null)');ok(run('selection394()===null&&s.routines.length===2'),'Volver a Free conserva plantillas');
console.log('TOTAL '+n);
