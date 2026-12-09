"""New synthetic integration tests. No real account data."""
import http.client,json,unittest,tempfile
from pathlib import Path
from PRUEBAS_HTTP_391 import Release391
import servidor_ritmo as r
class Test394(Release391):
 def test_resources394(self):
  for p in ['/pwa/revision394.js','/pwa/revision394.css','/licencias_repdb/LICENSE-DATA.md','/licencias_repdb/ATTRIBUTION.md','/LICENCIA_OPEN.txt']:
   self.assertEqual(self.get(p)[0],200,p)
  for p in ['/PRUEBAS_HTTP_394.py','/PRUEBAS_394.cjs','/SEGURIDAD_394.txt','/AUDITORIA_394.txt','/.env','/api/state']:
   self.assertIn(self.get(p)[0],(401,404),p)
 def post_raw(self,data):
  c=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=8)
  c.request('POST','/api/login',data,{'Origin':f'http://127.0.0.1:{self.server.server_port}','X-Ritmo-Request':'1','Content-Type':'application/json'})
  q=c.getresponse();q.read();code=q.status;c.close();return code
 def test_strict_json394(self):
  for payload in [b'{"username":"a","username":"b"}',b'{"x":{"k":1,"k":2}}',b'{"x":NaN}',b'{"x":"\xff"}']:
   self.assertEqual(self.post_raw(payload),400)
 def test_identifiers394(self):
  state={'name':'test','routines':[],'history':[],'custom':[],'active':None}
  for key,val in [('history',[{'id':"bad'",'items':[]}]),('custom',[{'id':'<bad>'}]),('active',{'id':'valid','items':[{'id':'bad"','sets':[]}]}),('draft27',{'id':'valid','editId':{},'items':[]})]:
   with self.assertRaises(r.APIError) as e:r.validate_snapshot(dict(state,**{key:val}))
   self.assertEqual(e.exception.status,400)
  ok=dict(state,history=[{'id':'registro-1','items':[{'id':'prueba 1','sets':[]}]}]);self.assertEqual(json.loads(r.validate_snapshot(ok)),ok)
 def test_native394(self):
  import importlib.util
  spec=importlib.util.spec_from_file_location('prepare',r.ROOT/'nativo39/preparar.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  with tempfile.TemporaryDirectory() as td:
   p=m.build(td);self.assertTrue((p/'pwa/revision394.js').is_file());self.assertTrue((p/'pwa/revision394.css').is_file());self.assertFalse((p/'servidor_ritmo.py').exists())
if __name__=='__main__':
 suite=unittest.TestSuite(Test394(n) for n in ('test_resources394','test_strict_json394','test_identifiers394','test_native394'));res=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not res.wasSuccessful())
