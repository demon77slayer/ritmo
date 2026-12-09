const c=require('./core.js'),assert=require('assert/strict');let s=c.initial(),x=c.initial(),now=Date.now();x.active=c.newSession(x.routines[0],now);
c.editTimer398(x.active,'start',60,now);c.editTimer398(x.active,'sub',0,now);assert.equal(c.remaining398(x.active.timer,now),30);console.log('OK Reducir tiempo');
c.editTimer398(x.active,'pause',0,now);c.editTimer398(x.active,'add',0,now);assert.equal(c.remaining398(x.active.timer,now+100000),60);console.log('OK Aumentar pausa persistente');
x.active.items[0].rows[0]={w:'2',r:'3',done:true};x.active.name='=1+1';c.finishState(x,'keep',now+1000);assert.equal(c.mergeDemo398(s,x),1);console.log('OK Añadir sesión');
assert.equal(c.mergeDemo398(s,x),0);console.log('OK No duplicar sesión');assert(c.csvDemo398(s.history).includes("\"'=1+1\""));console.log('OK Protección de fórmulas CSV');console.log('TOTAL 5');
