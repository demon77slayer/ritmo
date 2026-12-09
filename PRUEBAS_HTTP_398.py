import json, tempfile, unittest, importlib.util
from PRUEBAS_HTTP_38 import Test38
import servidor_ritmo as r
class Test398(Test38):
 def test_release398(self):
  for p in ['/pwa/experience398.js','/pwa/experience398.css']:
   status,headers,data=self.get(p);self.assertEqual(status,200);self.assertTrue(data);self.assertIn('camera=()',headers['Permissions-Policy'])
  self.assertIn(b'pwa/experience398.js',self.get('/ABRIR_RITMO.html')[2]);self.assertIn(b'ritmo-static-3.9.13-v1',self.get('/sw.js')[2])
  for p in ['/PRUEBAS_398.cjs','/preparacion398/demo_publicable/index.html','/preparacion398/pruebas/browser.log','/servidor_ritmo.py','/laboratorio395.html']:
   self.assertEqual(self.get(p)[0],404,p)
 def test_optional_metadata398(self):
  data={'name':'Ficticio','routines':[],'history':[],'custom':[],'experience398':{'folders':[{'id':'folder','name':'Ficticio'}],'assignments':[],'recent':[]},'active':{'id':'session','items':[],'timer398':{'length':90,'state':'paused','end':0,'left':42}}}
  self.assertEqual(json.loads(r.validate_snapshot(data)),data)
 def test_native398(self):
  spec=importlib.util.spec_from_file_location('prepare',r.ROOT/'nativo39/preparar.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  with tempfile.TemporaryDirectory() as td:
   p=m.build(td);self.assertTrue((p/'pwa/experience398.js').is_file());self.assertTrue((p/'pwa/experience398.css').is_file());self.assertFalse((p/'servidor_ritmo.py').exists())
if __name__=='__main__':
 suite=unittest.TestSuite(Test398(n) for n in ('test_release398','test_optional_metadata398','test_native398'));result=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not result.wasSuccessful())
