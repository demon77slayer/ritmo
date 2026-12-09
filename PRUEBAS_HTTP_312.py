import unittest,tempfile,importlib.util
import servidor_ritmo as r
from PRUEBAS_HTTP_311 import Static311
class Beta312(Static311):
 def test_search_static(self):
  for name in ['search312-core.js','search312.js']:
   self.assertEqual(self.get('/pwa/'+name)[0],200)
   self.assertIn(('/pwa/'+name).encode(),self.get('/sw.js')[2])
   self.assertIn(('pwa/'+name).encode(),self.get('/ABRIR_RITMO.html')[2])
  self.assertEqual(self.get('/preparacion312/demo_publicable/index.html')[0],404)
 def test_search_native(self):
  spec=importlib.util.spec_from_file_location('prepare',r.ROOT/'nativo39/preparar.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  with tempfile.TemporaryDirectory() as td:
   p=m.build(td)
   for name in ['search312-core.js','search312.js']:self.assertTrue((p/'pwa'/name).is_file())
   self.assertFalse((p/'preparacion312').exists())
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([Beta312('test_search_static'),Beta312('test_search_native')]));raise SystemExit(not result.wasSuccessful())
