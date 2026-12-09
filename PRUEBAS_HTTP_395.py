"""Synthetic lab integration, using an isolated temporary database. No real data or payments."""
import os, tempfile, threading, unittest, http.client, json
from pathlib import Path
import servidor_ritmo as r
class Lab395(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.temp=tempfile.TemporaryDirectory();cls.original_db=r.DB;cls.env={k:os.environ.get(k) for k in ('RITMO_DB','RITMO_LAB395')};r.DB=Path(cls.temp.name)/'ritmo-lab.sqlite3';os.environ['RITMO_DB']=str(r.DB);os.environ['RITMO_LAB395']='1';r.init();cls.s=r.ThreadingHTTPServer(('127.0.0.1',0),r.Handler);cls.t=threading.Thread(target=cls.s.serve_forever,daemon=True);cls.t.start();cls.port=cls.s.server_port
 @classmethod
 def tearDownClass(cls):
  cls.s.shutdown();cls.s.server_close();cls.t.join();r.DB=cls.original_db;cls.temp.cleanup()
  for k,v in cls.env.items():
   if v is None:os.environ.pop(k,None)
   else:os.environ[k]=v
 def call(self,path,data=None,user=None,origin=None,extra=None):
  h={'X-Ritmo-Request':'1'}
  if data is not None:h.update({'Origin':origin or f'http://127.0.0.1:{self.port}','Content-Type':'application/json'})
  if user:h.update({'Cookie':user['cookie'],'X-Ritmo-Account':user['id']})
  if extra:h.update(extra)
  c=http.client.HTTPConnection('127.0.0.1',self.port,timeout=8);c.request('GET' if data is None else 'POST',path,None if data is None else json.dumps(data),h);q=c.getresponse();raw=q.read();v=json.loads(raw) if 'application/json' in q.getheader('Content-Type','') else raw;hdr=dict(q.getheaders());code=q.status;c.close();return code,v,hdr
 def account(self,alias):
  status,d,h=self.call('/api/register',{'username':alias,'password':'fictitious-test-only-395'});self.assertEqual(status,201,d);return {'id':d['id'],'cookie':h['Set-Cookie'].split(';')[0]}
 def post(self,action,data,user):return self.call('/api/lab395/'+action,data,user)
 def test_01_experimental_isolation(self):
  self.assertEqual(self.call('/laboratorio395.html')[0],200);self.assertEqual(self.call('/laboratorio395-core.js')[0],200);self.assertEqual(self.call('/laboratorio395.py')[0],404);self.assertEqual(self.call('/api/lab395/state')[0],401)
  html=self.call('/presentacion38.html')[1];self.assertNotIn(b'laboratorio395',html);self.assertNotIn(b'laboratorio395',self.call('/sw.js')[1]);self.assertNotIn(b'laboratorio395',self.call('/ABRIR_RITMO.html')[1]);
  os.environ.pop('RITMO_LAB395');
  try:
   for path in ['/laboratorio395.html','/laboratorio395-core.js','/api/lab395/state']:self.assertEqual(self.call(path)[0],404)
  finally:os.environ['RITMO_LAB395']='1'
  old=r.PUBLIC_ORIGIN;r.PUBLIC_ORIGIN='https://beta.example.invalid'
  try:
   import laboratorio395;self.assertFalse(laboratorio395.enabled(r))
  finally:r.PUBLIC_ORIGIN=old
 def test_02_permissions_invitation_revocation(self):
  a,b,c=(self.account(n) for n in ('lab_coach','lab_client','lab_outside'))
  self.assertEqual(self.post('invite',{'alias':'lab_client'},a)[0],403)
  self.assertEqual(self.post('coach',{},a)[0],400);self.assertEqual(self.post('coach',{'synthetic':True},a)[0],200)
  status,inv,_=self.post('invite',{'alias':'lab_client'},a);self.assertEqual(status,201);code=inv['code']
  self.assertEqual(self.post('accept',{'coach':'lab_coach','code':code,'consent':True},c)[0],400)
  self.assertEqual(self.post('accept',{'coach':'lab_coach','code':code,'consent':False},b)[0],400)
  self.assertEqual(self.post('accept',{'coach':'lab_wrong','code':code,'consent':True},b)[0],400)
  self.assertEqual(self.post('accept',{'coach':'lab_coach','code':code,'consent':True},b)[0],200)
  self.assertEqual(self.post('accept',{'coach':'lab_coach','code':code,'consent':True},b)[0],400)
  self.assertEqual(self.post('assign',{'side':'coach','alias':'lab_client','title':'Plantilla demo'},a)[0],200)
  self.assertEqual(self.post('assign',{'side':'client','alias':'lab_coach','title':'No'},b)[0],403)
  self.assertEqual(self.post('assign',{'side':'coach','alias':'lab_client','title':'No'},c)[0],404)
  self.assertEqual(self.call('/api/lab395/state',user=b)[1]['links'][0]['templates'][0]['title'],'Plantilla demo')
  self.assertEqual(self.call('/api/lab395/state',user=c)[1]['links'],[])
  self.assertEqual(self.call('/api/state',user={**a,'id':b['id']})[0],409)
  self.assertEqual(self.post('revoke',{'side':'client','alias':'lab_coach'},b)[0],200)
  self.assertEqual(self.call('/api/lab395/state',user=a)[1]['links'],[])
  with r.connect() as db:self.assertEqual(db.execute('SELECT count(*) FROM lab395_templates').fetchone()[0],0)
  status,inv,_=self.post('invite',{'alias':'lab_client'},a);self.assertEqual(status,201)
  with r.connect() as db:db.execute('UPDATE lab395_invites SET expires=0')
  self.assertEqual(self.post('accept',{'coach':'lab_coach','code':inv['code'],'consent':True},b)[0],400)
  self.assertEqual(self.call('/api/lab395/coach',{'synthetic':True},a,origin='https://wrong.invalid')[0],403)
 def test_03_gzip(self):
  for h,expected in [('gzip;q=0',False),('gzip;q=0.8',True),('gzip',True),('br',False),('gzip;q=bad',False)]:self.assertEqual(r.accepts_gzip(h),expected,h)
  _,_,hdr=self.call('/ABRIR_RITMO.html',extra={'Accept-Encoding':'gzip;q=0.8'});self.assertEqual(hdr.get('Content-Encoding'),'gzip')
if __name__=='__main__':unittest.main(verbosity=2)
