const a=require('assert/strict'), c=require('./core.js');let s=c.initial(),n=0;function test(t,f){f();n++;console.log('OK',t)}
test('Six unchanged IDs',()=>a.equal(c.demoOrder312(s).rows.length,6));
test('Editorial first',()=>a.equal(c.demoOrder312(s).rows[0].id,0));
test('Material filters',()=>a.deepEqual(c.demoOrder312(s,'','popular','','Barra').rows.map(e=>e.id),[0,3]));
test('Group filters',()=>a.equal(c.demoOrder312(s,'','popular','Espalda').rows.length,2));
test('Synonym',()=>a.equal(c.demoOrder312(s,'treadmill').rows[0].id,5));
test('Misspelling',()=>{let x=c.demoOrder312(s,'jalno');a.equal(x.rows[0].id,1);a.equal(x.fuzzy,true)});
test('Nonmatch',()=>a.equal(c.demoOrder312(s,'zzzzzzzzzz').rows.length,0));
test('Favorite order',()=>{s.experience={folders:[],assign:[],fav:[4],recent:[3]};a.equal(c.demoOrder312(s,'','favorites').rows[0].id,4)});
test('Recent order',()=>a.equal(c.demoOrder312(s,'','recent').rows[0].id,3));
test('Private frequency',()=>{s.history=[{items:[{id:2,rows:[{r:'2',w:'0',done:true}]}]}];a.equal(c.demoOrder312(s,'','personal').rows[0].id,2)});
test('Unconfirmed ignored',()=>{s.history[0].items[0].rows[0].done=false;a.equal(c.demoOrder312(s,'','personal').rows[0].id,0)});
console.log('TOTAL',n);
