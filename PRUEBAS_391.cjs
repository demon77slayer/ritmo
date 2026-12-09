const fs=require('fs'),vm=require('vm'),assert=require('assert'),{webcrypto}=require('crypto');
let code=fs.readFileSync('ABRIR_RITMO.html','utf8').split('<script>').pop().split('</script>')[0].replace(/render\(\);initMedia\(\);\s*$/,'');
let store=new Map(),nodes=new Map(),alerts=[],fail=false;
const storage={getItem:k=>store.get(k)??null,setItem(k,v){if(fail)throw Error('quota');store.set(k,String(v));this[k]=String(v)},removeItem(k){store.delete(k);delete this[k]}};
function el(){return {innerHTML:'',textContent:'',value:'',open:false,hidden:false,children:[],classList:{toggle(){},add(){},remove(){},contains(){return false}},prepend(){},append(){},appendChild(){},insertBefore(){},querySelectorAll(){return[]},querySelector(){return null},showModal(){this.open=true},close(){this.open=false},addEventListener(){},remove(){},style:{},setAttribute(){},removeAttribute(){},getAttribute(){return null},dataset:{},focus(){}}}
const c=vm.createContext({console,location:{protocol:'file:',hostname:''},window:{addEventListener(){},isSecureContext:true},navigator:{onLine:true},AbortSignal,localStorage:storage,document:{getElementById(id){if(!nodes.has(id))nodes.set(id,el());return nodes.get(id)},createElement:el,body:el(),documentElement:el(),activeElement:null},setInterval(){},clearInterval(){},setTimeout(){},clearTimeout(){},alert(x){alerts.push(String(x))},confirm(){return true},prompt(){return 'Variante'},URL,Blob,TextDecoder,TextEncoder,Intl,crypto:webcrypto,btoa,atob});
const run=x=>vm.runInContext(x,c);run(code);for(let f of ['cuenta30.js','pwa/import38.js','pwa/vault38.js'])run(fs.readFileSync(f,'utf8'));let n=0;function ok(v,msg){assert(v,msg);console.log('OK '+msg);n++}

for(let f of ['pwa/ui38.js','pwa/release39.js','pwa/diferencia391.js'])run(fs.readFileSync(f,'utf8'));
ok(run('base.length===878&&indexed391().length===878'),'Catálogo completo e índice material');
ok(run('indexed391()===indexed391()'),'Índice normalizado reutilizado');
ok(run('searchMachines391("prensa").length>0&&searchMachines391("__proto__").length===0'),'Búsqueda y claves especiales');
ok(run('searchMachines391("",groups391()[0]).every(r=>r.group===groups391()[0])'),'Filtro por material');
ok(run('searchMachines391("inexistente zz").length===0&&searchMachines391("").length===0'),'No inventa coincidencias');
ok(run('lessons391.length===7&&glossaryFor391({n:"Flexión unilateral",steps:[]}).length===2'),'Lecciones y glosario contextual');
ok(run('home().includes("Modo aprendizaje")&&catalog().includes("Buscar por etiqueta")&&profile().includes("Aspecto y accesibilidad")'),'Nuevos accesos en interfaz');
for(let query of ['', 'press','jalón','peso corporal','mancuerna','zzzz']){c.query=query;ok(run('q=query;JSON.stringify(repFiltered().map(x=>x.id))===JSON.stringify(filterBefore391().map(x=>x.id))'),'Búsqueda optimizada coincide con original: '+query)}
ok(run('newRoutine()&&add(base[20].id)&&add(base[1].id)&&!s.active'),'Preparación no inicia sesión');
ok(run('train().includes("Organizar esta plantilla")'),'Controles visibles en borrador');
let before=run('JSON.stringify(s.draft27.items.map(x=>x.id).sort())');ok(run('sortDraft391("nombre")&&!s.active'),'Ordena plantilla sin iniciar');assert.equal(run('JSON.stringify(s.draft27.items.map(x=>x.id).sort())'),before);n++;console.log('OK orden conserva ejercicios');
ok(run('saveDraft27()&&listRoutines391("Nueva").length===1&&!s.active'),'Guardado y búsqueda de rutina');
ok(run('!pref391("accent","azul")&&pref391("contrast","alto")&&pref391("density","amplio")&&pref391("reduced","si")'),'Accesibilidad Free y acento Plus');
ok(run('sanitizePrefs391({contrast:"<x>",accent:"__proto__"}).contrast==="normal"&&!pref391("__proto__","x")'),'Preferencias invalidas rechazadas');
ok(run('planDemo26("monthly");pref391("accent","azul")&&document.documentElement.dataset.r391accent==="azul"'),'Color Plus en dispositivo');
ok(run('JSON.stringify(templateInventory391()).includes("material")&&!JSON.stringify(templateInventory391()).includes("sets")'),'Inventario excluye series e historial');
ok(run('planDemo26(null);applyPrefs391();document.documentElement.dataset.r391accent==="verde"&&document.documentElement.dataset.r391contrast==="alto"'),'Free conserva accesibilidad al volver');
let old=store.get('ritmo391-display');fail=true;ok(run('pref391("contrast","normal")===false&&prefs391.contrast==="alto"'),'Fallo de almacenamiento no cambia preferencias');fail=false;assert.equal(store.get('ritmo391-display'),old);
ok(run('professional391();$("modal").innerHTML.includes("No hay cuentas de clientes")'),'Profesionales no simula cuentas');
ok(run('machines391();$("modal").innerHTML.includes("todavía no disponible")'),'Reconocimiento por foto no simulado');
// Microbenchmark only: compare repeated catalog lookups in the Node test VM.
run('q="press";repFiltered()');let start=process.hrtime.bigint();for(let i=0;i<100;i++)run('filterBefore391()');let oldMs=Number(process.hrtime.bigint()-start)/1e6;start=process.hrtime.bigint();for(let i=0;i<100;i++)run('repFiltered()');let newMs=Number(process.hrtime.bigint()-start)/1e6;console.log('BENCH 100 búsquedas repetidas (VM, ms): anterior '+oldMs.toFixed(1)+' / nueva '+newMs.toFixed(1));console.log('TOTAL '+n);
