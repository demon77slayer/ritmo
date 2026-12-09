// A DOM double checks rendered markup and event wiring. It is not a browser or mobile test.
const vm=require('vm'),fs=require('fs'),a=require('assert/strict');let listeners={},windowListeners={},store=new Map(),nodes=new Map(),alerts=[];
const element=()=>({innerHTML:'',textContent:'',value:'',classList:{toggle(){},remove(){}},dataset:{},setAttribute(){},focus(){}});
const get=id=>{if(!nodes.has(id))nodes.set(id,element());return nodes.get(id)};
const document={querySelector:s=>get(s.slice(1)),getElementById:get,querySelectorAll:()=>[],body:element(),addEventListener:(k,fn)=>listeners[k]=fn};const window={scrollTo(){},addEventListener:(k,fn)=>windowListeners[k]=fn};
let c=vm.createContext({document,window,localStorage:{getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v)},confirm:()=>true,setInterval(){},prompt:()=> 'Carpeta ficticia',console});vm.runInContext(fs.readFileSync(__dirname+'/core.js','utf8')+'\n'+fs.readFileSync(__dirname+'/ui.js','utf8'),c);
let n=0;function test(t,f){f();n++;console.log('OK',t)}function click(act,d={}){listeners.click({target:{closest:()=>({dataset:{act,...d}})}})}function input(id,value,d={}){listeners.input({target:{id,value,dataset:d}})}function state(){return JSON.parse(store.get('ritmo_demo_ficticia_2'))}function html(){return get('view').innerHTML}
test('Inicio muestra panel personal',()=>{a.match(html(),/Mi panel personal/)});
test('Personalizar accesos en vista y estado',()=>{click('go-personal311');click('card311',{id:'catalog'});a(!state().personal311.cards.includes('catalog'));click('card311',{id:'catalog'});click('up311',{id:'catalog'});a.equal(state().personal311.cards.at(-2),'catalog')});
test('Guardar nota ficticia y agenda',()=>{listeners.change({target:{id:'date311',value:'2026-12-05',dataset:{}}});get('note311').value='Nota de muestra';click('note311');a.equal(state().personal311.notes[0].text,'Nota de muestra');get('event311').value='rest';click('agenda311');a.equal(state().personal311.events[0].kind,'rest')});
test('Academy accesible',()=>{click('go-academy311');a.match(html(),/Academy 2.0/)});
test('Biblioteca y borrador vacío sin reloj',()=>{click('go-routines');a.match(html(),/Biblioteca de plantillas vacías/);click('blank311',{i:'0'});a.deepEqual(state().draft.items,[]);a.equal(state().active,null);click('draft-cancel')});
test('Comparación en datos',()=>{click('go-data');a.match(html(),/Comparación descriptiva/)});
test('Consulta de fichas relacionadas',()=>{click('go-catalog');click('related311',{i:'1'});a.match(get('status').textContent,/Remo sentado/)});
test('Selector de orden y filtros visible',()=>{a.match(html(),/sortDemo312/);a.match(html(),/groupDemo312/);a.match(html(),/matDemo312/)});
test('Filtro material actualiza lista',()=>{listeners.change({target:{id:'matDemo312',value:'Barra',dataset:{}}});a.match(get('results').innerHTML,/Press de banca/);a.doesNotMatch(get('results').innerHTML,/Jalón al pecho/)});
test('Error tipográfico con aviso',()=>{listeners.change({target:{id:'matDemo312',value:'',dataset:{}}});input('query','jalno');a.match(get('results').innerHTML,/Coincidencias aproximadas/);a.match(get('results').innerHTML,/Jalón al pecho/)});
test('Preferencia persistente',()=>{listeners.change({target:{id:'sortDemo312',value:'alpha',dataset:{}}});a.equal(store.get('ritmo-demo-sort312'),'alpha')});console.log('TOTAL',n);
