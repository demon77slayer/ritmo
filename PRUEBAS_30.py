"""Pruebas HTTP reales contra base temporal. No toca datos de usuarios."""
import tempfile, threading, http.client, json, unittest
from pathlib import Path
import servidor_ritmo as r

class TestAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); r.DB=Path(cls.tmp.name)/'test.sqlite'; r.init()
        cls.server=r.ThreadingHTTPServer(('127.0.0.1',0),r.Handler); cls.port=cls.server.server_port
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join();cls.tmp.cleanup()
    def req(self,path,method='GET',body=None,cookie='',account='',origin=None,host=None):
        c=http.client.HTTPConnection('127.0.0.1',self.port,timeout=10); h={'Host':host or f'127.0.0.1:{self.port}','X-Ritmo-Request':'1','X-Ritmo-Account':account,'Cookie':cookie};
        if body is not None:h.update({'Content-Type':'application/json','Origin':origin or f'http://127.0.0.1:{self.port}'})
        c.request(method,path,body=json.dumps(body) if body is not None else None,headers=h);res=c.getresponse();data=res.read();cookie=res.getheader('Set-Cookie','');status=res.status;headers=dict(res.getheaders());c.close()
        return status, json.loads(data) if 'application/json' in headers.get('Content-Type','') else data,cookie
    def test_01_health_and_static(self):
        self.assertEqual(self.req('/api/health')[1]['version'],'3.9.13');self.assertEqual(self.req('/')[0],200);self.assertEqual(self.req('/cuenta30.js')[0],200);self.assertEqual(self.req('/servidor_ritmo.py')[0],404);self.assertEqual(self.req('/../servidor_ritmo.py')[0],404);self.assertEqual(self.req('/api/health',host='evil.test')[0],403)
    def test_02_account_lifecycle_and_isolation(self):
        passwd='test-only-password-123'; state={'name':'Prueba A','routines':[],'history':[],'custom':[],'active':None,'notes26':{'test':'private'}}
        status,a,ac=self.req('/api/register','POST',{'username':'alias_a','password':passwd});self.assertEqual(status,201);self.assertIn('HttpOnly',ac);self.assertIn('SameSite=Strict',ac); ac=ac.split(';')[0]
        self.assertEqual(self.req('/api/register','POST',{'username':'alias_a','password':passwd})[0],409)
        self.assertEqual(self.req('/api/login','POST',{'username':'alias_a','password':'wrong'})[0],401)
        self.assertEqual(self.req('/api/state')[0],401)
        self.assertEqual(self.req('/api/me',cookie=ac)[1]['id'],a['id'])
        self.assertEqual(self.req('/api/state',cookie=ac,account=a['id'])[1]['revision'],0)
        self.assertEqual(self.req('/api/state','PUT',{'revision':0,'data':state},ac,a['id'],origin='http://evil.test')[0],403)
        self.assertEqual(self.req('/api/state','PUT',{'revision':0,'data':state},ac,a['id'])[1]['revision'],1)
        self.assertEqual(self.req('/api/state',cookie=ac,account=a['id'])[1]['data'],state)
        self.assertEqual(self.req('/api/state','PUT',{'revision':0,'data':dict(state,name='stale')},ac,a['id'])[0],409)
        self.assertEqual(self.req('/api/state','PUT',{'revision':1,'data':dict(state,**{'__proto__':{}})},ac,a['id'])[0],400)
        _,b,bc=self.req('/api/register','POST',{'username':'alias_b','password':passwd});bc=bc.split(';')[0]
        self.assertEqual(self.req('/api/state',cookie=bc,account=a['id'])[0],409)
        self.assertIsNone(self.req('/api/state',cookie=bc,account=b['id'])[1]['data'])
        _,a2,ac2=self.req('/api/login','POST',{'username':'alias_a','password':passwd});ac2=ac2.split(';')[0]
        self.assertEqual(self.req('/api/state',cookie=ac2,account=a2['id'])[1]['data'],state)
        self.assertEqual(self.req('/api/logout','POST',{},ac,a['id'])[0],200);self.assertEqual(self.req('/api/me',cookie=ac)[0],401)
        self.assertEqual(self.req('/api/me',cookie=ac2)[0],200)
        self.assertEqual(self.req('/api/reset','POST',{'username':'alias_a','password':'new-test-password-123','recovery':'bad'})[0],401)
        status,reset,_=self.req('/api/reset','POST',{'username':'alias_a','password':'new-test-password-123','recovery':a['recovery']});self.assertEqual(status,200);self.assertNotEqual(reset['recovery'],a['recovery'])
        self.assertEqual(self.req('/api/me',cookie=ac2)[0],401); self.assertEqual(self.req('/api/login','POST',{'username':'alias_a','password':passwd})[0],401)
        _,a3,ac3=self.req('/api/login','POST',{'username':'alias_a','password':'new-test-password-123'});ac3=ac3.split(';')[0]
        self.assertEqual(self.req('/api/state',cookie=ac3,account=a3['id'])[1]['data'],state)
        self.assertEqual(self.req('/api/delete','POST',{'password':'wrong'},ac3,a['id'])[0],401)
        self.assertEqual(self.req('/api/delete','POST',{'password':'new-test-password-123'},ac3,a['id'])[0],200)
        self.assertEqual(self.req('/api/me',cookie=ac3)[0],401)
        with r.connect() as c:
            self.assertIsNone(c.execute('SELECT * FROM snapshots WHERE owner=?',(a['id'],)).fetchone());self.assertIsNone(c.execute('SELECT * FROM users WHERE id=?',(a['id'],)).fetchone());self.assertIsNotNone(c.execute('SELECT * FROM users WHERE id=?',(b['id'],)).fetchone())
    def test_03_persistence_and_hash(self):
        with r.connect() as c:
            u=c.execute('SELECT * FROM users WHERE username=?',('alias_b',)).fetchone();self.assertIsNotNone(u);self.assertNotEqual(u['password'],'test-only-password-123');self.assertEqual(len(u['salt']),32);self.assertEqual(len(u['recovery']),64)
        r.init();self.assertEqual(self.req('/api/login','POST',{'username':'alias_b','password':'test-only-password-123'})[0],200)
if __name__=='__main__':unittest.main(verbosity=2)
