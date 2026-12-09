const fs=require('fs'),vm=require('vm'),assert=require('assert'),{webcrypto}=require('crypto');
let code=fs.readFileSync('ABRIR_RITMO.html','utf8').split('<script>').pop().split('</script>')[0].replace(/render\(\);initMedia\(\);\s*$/,'');
let store=new Map(),nodes=new Map(),alerts=[],fail=false;
const storage={getItem:k=>store.get(k)??null,setItem(k,v){if(fail)throw Error('quota');store.set(k,String(v));this[k]=String(v)},removeItem(k){store.delete(k);delete this[k]}};
function el(){return {innerHTML:'',textContent:'',value:'',open:false,hidden:false,children:[],classList:{toggle(){},add(){},remove(){},contains(){return false}},prepend(){},append(){},appendChild(){},insertBefore(){},querySelectorAll(){return[]},querySelector(){return null},showModal(){this.open=true},close(){this.open=false},addEventListener(){},remove(){},style:{},setAttribute(){},removeAttribute(){},getAttribute(){return null},dataset:{},focus(){}}}
const c=vm.createContext({console,location:{protocol:'file:',hostname:''},window:{addEventListener(){},isSecureContext:true},navigator:{onLine:true},AbortSignal,localStorage:storage,document:{getElementById(id){if(!nodes.has(id))nodes.set(id,el());return nodes.get(id)},createElement:el,body:el(),documentElement:el(),activeElement:null},setInterval(){},clearInterval(){},setTimeout(){},clearTimeout(){},alert(x){alerts.push(String(x))},confirm(){return true},prompt(){return 'Variante'},URL,Blob,TextDecoder,TextEncoder,Intl,crypto:webcrypto,btoa,atob});
const run=x=>vm.runInContext(x,c);run(code);for(let f of ['cuenta30.js','pwa/import38.js','pwa/vault38.js'])run(fs.readFileSync(f,'utf8'));let n=0;function ok(v,msg){assert(v,msg);console.log('OK '+msg);n++}

for(let f of ['pwa/ui38.js','pwa/release39.js','pwa/diferencia391.js','pwa/revision394.js','pwa/control397.js','pwa/experience398.js','pwa/personal311.js'])run(fs.readFileSync(f,'utf8'));


for(let f of ['pwa/search312-core.js','pwa/search312.js'])run(fs.readFileSync(f,'utf8'));
ok(run('base.length===878 && searchIndex312.size===878'),'878 indexed');
ok(run('repFiltered().length===878 && repFiltered()[0].id==="Pecho0"'),'Editorial default all');
ok(run('new Set(repFiltered().map(x=>x.id)).size===878'),'No duplicate IDs');
ok(run('filter="Pecho";repFiltered().every(e=>e.g==="Pecho")&&repFiltered()[0].id==="Pecho0"'),'Group filter ordered');
ok(run('filter="Todos";repEquipment=repIndex.get("Espalda0").equipment;repFiltered().every(e=>repIndex.get(e.id).equipment===repEquipment)'),'Equipment filter');
ok(run('repEquipment="Todos";q="flexiones";repFiltered().some(e=>e.id==="Pecho8")'),'Spanish synonyms');
ok(run('q="jalno al pecho";repFiltered().some(e=>e.id==="Espalda0")&&fuzzy312'),'Typo transposition');
ok(run('q="curl femoral";repFiltered().some(e=>e.id==="Piernas5")'),'Femoral synonym');
ok(run('q="zzzzzzzzzzzz";repFiltered().length===0'),'Unknown query no false result');
ok(run('q="";sort312="alpha";repFiltered().every((e,i,a)=>i===0||new Intl.Collator("es",{sensitivity:"base",numeric:true}).compare(Search312.norm(a[i-1].n),Search312.norm(e.n))<=0)'),'Alphabetical');
ok(run('sort312="favorites";s.favorites=["Core0"];repFiltered()[0].id==="Core0"'),'Favorites first');
ok(run('favoritesOnly=true;repFiltered().length===1;'),'Only favorites preserved');
ok(run('favoritesOnly=false;sort312="recent";s.experience398={recent:["Core0"]};readMeta398().recent[0]==="Core0"&&repFiltered()[0].id==="Core0"'),'Recent metadata accessible');
ok(run('sort312="personal";s.history=[{items:[{...base.find(e=>e.id==="Core0"),sets:[{r:"2",done:true}]}]}];repFiltered()[0].id==="Core0"'),'Personal history valid');
ok(run('s.history=[{items:[{...base.find(e=>e.id==="Core0"),sets:[{r:"2",done:false}]}]}];repFiltered()[0].id==="Pecho0"'),'Unconfirmed not counted');
ok(run('mode22="advanced";muscleMainFilter=repIndex.get("Pecho0").muscleMain[0];repFiltered().every(e=>repIndex.get(e.id).muscleMain.includes(muscleMainFilter))'),'Advanced muscle filter');
ok(run('muscleMainFilter="Todos";mode22="simple";catalog().includes("sort312")'),'Catalog selector');
ok(run('setSort312("alpha");localStorage.getItem("ritmo312-sort")==="alpha"'),'Persist local preference');
ok(run('setSort312("bad");sort312==="alpha"'),'Invalid order rejected');
ok(run('q="escaladores";repFiltered().some(e=>e.id==="rep-mountain-climbers")'),'Spanish terminology aliases');
ok(run('q="";sort312="popular";mode22="advanced";equipGroupFilter="Polea";repFiltered().every(e=>repIndex.get(e.id).equipmentGroup==="Polea")'),'Advanced material family filter');
ok(run('equipGroupFilter="Todos";historySearch22("flexiones");$("history-search22").innerHTML.includes("Pecho8")'),'History picker search');
ok(run('historySearch22("zzzzzzzzzzzz");$("history-search22").innerHTML.includes("Sin resultados")'),'No results shown correctly');
console.log('TOTAL '+n);
