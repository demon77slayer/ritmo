import json, tempfile, threading, unittest, http.client
from pathlib import Path
from cryptography.fernet import Fernet
import servidor_ritmo as r
import copia_servidor as b
import beta32 as beta

class Beta(unittest.TestCase):
    def setUp(self):
        beta.INVITE_REQUIRED=True;beta.ADMIN='test-admin-'+'z'*32;self.tmp=tempfile.TemporaryDirectory(); r.DB=Path(self.tmp.name)/'db.sqlite'; r.CIPHER=Fernet(Fernet.generate_key());r.PUBLIC_ORIGIN='https://beta.example.invalid';r.PROXY_SECRET='test-proxy-secret-'+'a'*32;r.init();r._attempts.clear()
        self.server=r.BoundedHTTPServer(('127.0.0.1',0),r.Handler);self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join();self.tmp.cleanup()
    def req(self,path,method='GET',data=None,proxy=True,origin=None,host='beta.example.invalid',cookie='',owner=''):
        h={'Host':host,'X-Ritmo-Request':'1','X-Ritmo-Account':owner,'Cookie':cookie};
        if proxy: h['X-Ritmo-Proxy']=r.PROXY_SECRET
        if data is not None:h.update({'Content-Type':'application/json','Origin':origin or r.PUBLIC_ORIGIN})
        c=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=10);c.request(method,path,body=json.dumps(data) if data is not None else None,headers=h);res=c.getresponse();out=json.loads(res.read());heads=dict(res.getheaders());code=res.status;c.close();return code,out,heads
    def register(self,name='alias_test'):
        with r.connect() as db: invite=beta.make_invite(db)
        status,u,h=self.req('/api/register','POST',{'username':name,'password':'testing-only-password','invite':invite});self.assertEqual(status,201);self.assertIn('Secure',h['Set-Cookie']);self.assertIn('HttpOnly',h['Set-Cookie']);self.assertIn('SameSite=Strict',h['Set-Cookie']);return u['id'],h['Set-Cookie'].split(';')[0]
    def test_proxy_cookie_and_origins(self):
        self.assertEqual(self.req('/api/health',proxy=False)[0],403);self.assertEqual(self.req('/api/health',host='other.test')[0],403);status,o,h=self.req('/api/health');self.assertEqual(status,200);self.assertTrue(o['encrypted_snapshots']);self.assertIn('Strict-Transport-Security',h);self.assertEqual(self.req('/api/register','POST',{'username':'alias_test','password':'testing-only-password'},origin='http://beta.example.invalid')[0],403);self.register()
    def test_cipher_revision_backup_restore(self):
        uid,c=self.register();state={'name':'registro privado de prueba','routines':[],'history':[],'custom':[],'active':None}
        status,o,_=self.req('/api/state','PUT',{'revision':0,'data':state},cookie=c,owner=uid);self.assertEqual(status,200)
        with r.connect() as db: raw=db.execute('SELECT data FROM snapshots').fetchone()[0]
        self.assertTrue(raw.startswith('enc31:'));self.assertNotIn(state['name'],raw);self.assertEqual(json.loads(r.decode_data(uid,raw)),state)
        with self.assertRaises(RuntimeError):r.decode_data('otro',raw)
        self.assertEqual(self.req('/api/state','PUT',{'revision':0,'data':state},cookie=c,owner=uid)[0],409)
        new,beta=self.register('alias_other');self.assertEqual(self.req('/api/state',cookie=beta,owner=new)[1]['revision'],0)
        dest=b.backup(Path(self.tmp.name)/'copies');self.assertTrue(dest.exists());old=r.DB;r.DB=dest
        try:r.init();self.assertEqual(self.req('/api/state',cookie=c,owner=uid)[1]['data'],state)
        finally:r.DB=old
        key=r.CIPHER;r.CIPHER=Fernet(Fernet.generate_key())
        try:
            with self.assertRaises(Exception):r.init()
        finally:r.CIPHER=key
    def test_limits(self):
        uid,c=self.register(); base={'name':'test','routines':[],'history':[],'custom':[],'active':None}
        def plan(n,rows=1):return [{'id':f'r{i}','items':[{'sets':[{}]*rows}]} for i in range(n)]
        def put(rev,state):return self.req('/api/state','PUT',{'revision':rev,'data':state},cookie=c,owner=uid)[0]
        self.assertEqual(put(0,dict(base,routines=plan(6))),400);self.assertEqual(put(0,dict(base,routines=plan(1,301))),400)
        self.assertEqual(put(0,dict(base,routines=plan(6),plus=True,plan26='annual')),200)
        self.assertEqual(put(1,dict(base,routines=plan(6),plus=False)),200);self.assertEqual(put(2,dict(base,routines=plan(7),plus=False)),400)
    def test_migration(self):
        uid,c=self.register();state={'name':'legacy','routines':[],'history':[],'custom':[]}
        with r.connect() as db:db.execute('INSERT INTO snapshots VALUES(?,?,?,?)',(uid,1,json.dumps(state),1))
        r.init();self.assertEqual(self.req('/api/state',cookie=c,owner=uid)[1]['data'],state)
        with r.connect() as db:self.assertTrue(db.execute('SELECT data FROM snapshots').fetchone()[0].startswith('enc31:'))
if __name__=='__main__':unittest.main(verbosity=2)
