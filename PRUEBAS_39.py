import json, os, tempfile, unittest, http.client, threading, importlib.util
from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken
import servidor_ritmo as r, respaldo39 as backup, verificar_beta39 as preflight
from PRUEBAS_HTTP_38 import Test38
from PRUEBAS_31 import Beta
# New HTTP tests on a real temporary database via the earlier harness.
class Sync39(Beta):
 def test_ack_retry39(self):
  uid,c=self.register();base={'name':'test','routines':[],'history':[],'custom':[],'active':None}
  def put(rev,state):return self.req('/api/state','PUT',{'revision':rev,'data':state,'retry39':True},cookie=c,owner=uid)
  self.assertEqual(put(0,base)[1]['revision'],1); status,o,_=put(0,base);self.assertEqual(status,200);self.assertTrue(o['replayed']);self.assertEqual(o['revision'],1)
  self.assertEqual(put(0,dict(base,name='different'))[0],409);self.assertEqual(put(1,dict(base,name='new'))[1]['revision'],2);self.assertEqual(put(0,base)[0],409)
 def test_bad_draft39(self):
  uid,c=self.register();base={'name':'test','routines':[],'history':[],'custom':[],'draft27':[]};self.assertEqual(self.req('/api/state','PUT',{'revision':0,'data':base},cookie=c,owner=uid)[0],400)
 def test_offsite39(self):
  uid,c=self.register();base={'name':'fictional data','routines':[],'history':[],'custom':[]};self.assertEqual(self.req('/api/state','PUT',{'revision':0,'data':base},cookie=c,owner=uid)[0],200)
  from unittest.mock import patch
  key=Fernet.generate_key().decode();root=Path(self.tmp.name)
  with patch.dict(os.environ,{'RITMO_BACKUP_KEY':key}):
   archive=backup.create(root/'archives');self.assertNotIn(b'SQLite format',archive.read_bytes());self.assertNotIn(b'fictional data',archive.read_bytes());out=backup.restore(archive,root/'restore.sqlite3');backup.verify(out)
   with self.assertRaises(ValueError):backup.restore(archive,out)
   with self.assertRaises(ValueError):backup.restore(archive,r.DB)
   bad=root/'bad.fernet';bad.write_bytes(archive.read_bytes()[:-2]);dest=root/'bad.sqlite3'
   with self.assertRaises(InvalidToken):backup.restore(bad,dest)
   self.assertFalse(dest.exists())
  with patch.dict(os.environ,{'RITMO_BACKUP_KEY':Fernet.generate_key().decode()}):
   with self.assertRaises(InvalidToken):backup.restore(archive,root/'wrong.sqlite3')
class Static39(Test38):
 @classmethod
 def setUpClass(cls):
  r.PUBLIC_ORIGIN='';r.PROXY_SECRET='';super().setUpClass()
 def test_release_pages(self):
  for p in ['/beta39.html','/creditos39.html','/soporte39.html','/pwa/release39.js','/pwa/release39.css','/mapa_anatomico/ATTRIBUTION.md']:self.assertEqual(self.get(p)[0],200,p)
  for p in ['/respaldo39.py','/verificar_beta39.py','/nativo39/package.json','/imagenes/secret39.txt','/imagenes/../.env']:self.assertEqual(self.get(p)[0],404,p)
  f=r.ROOT/'imagenes/secret39.txt';f.write_text('fictional secret')
  try:self.assertEqual(self.get('/imagenes/secret39.txt')[0],404)
  finally:f.unlink()
 def test_every_image39(self):
  assets=json.loads((r.ROOT/'pwa/assets.json').read_text());self.assertEqual(len(assets),2032);self.assertTrue(all(x[1:] in r.STATIC_ASSETS39 for x in assets))
  for p in assets[::37]:self.assertEqual(self.get(p)[0],200,p)
class Packaging39(unittest.TestCase):
 def test_preflight39(self):
  self.assertFalse(any(x[1] for x in preflight.check({})))
  env={'RITMO_DOMAIN':'beta.example.org','RITMO_PROXY_SECRET':'p'*40,'RITMO_ADMIN_TOKEN':'a'*40,'RITMO_DATA_KEY':Fernet.generate_key().decode(),'RITMO_BACKUP_KEY':Fernet.generate_key().decode(),'BETA_USER':'beta','BETA_HASH':'$2a$12$'+'A'*53};self.assertTrue(all(x[1] for x in preflight.check(env)[:4]));env['RITMO_BACKUP_KEY']=env['RITMO_DATA_KEY'];self.assertFalse(preflight.check(env)[2][1]);env['RITMO_DOMAIN']='beta.example.invalid';self.assertFalse(preflight.check(env)[0][1])
 def test_native_assets39(self):
  spec=importlib.util.spec_from_file_location('prepare',r.ROOT/'nativo39/preparar.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  with tempfile.TemporaryDirectory() as td:
   p=m.build(td);self.assertTrue((p/'index.html').is_file());self.assertIn('const serverMode30=false;', (p/'cuenta30.js').read_text());self.assertFalse((p/'servidor_ritmo.py').exists());self.assertFalse((p/'.env').exists());self.assertFalse((p/'sw.js').exists());self.assertTrue(all((p/x[1:]).is_file() for x in json.loads((r.ROOT/'pwa/assets.json').read_text())))
if __name__=='__main__':
 suite=unittest.TestSuite([Sync39('test_ack_retry39'),Sync39('test_bad_draft39'),Sync39('test_offsite39'),Static39('test_release_pages'),Static39('test_every_image39'),Packaging39('test_preflight39'),Packaging39('test_native_assets39')]);res=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not res.wasSuccessful())
