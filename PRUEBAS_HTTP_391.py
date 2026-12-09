"""New static resources and privacy regression; synthetic data only."""
import unittest, json, importlib.util, tempfile
from pathlib import Path
from PRUEBAS_HTTP_38 import Test38
import servidor_ritmo as r
class Release391(Test38):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();cls.old_db=r.DB;r.DB=Path(cls.tmp.name)/'test.sqlite';r.init();super().setUpClass()
 @classmethod
 def tearDownClass(cls):
  super().tearDownClass();r.DB=cls.old_db;cls.tmp.cleanup()
 def test_new_resources391(self):
  for p in ['/pwa/diferencia391.js','/pwa/diferencia391.css']:
   status,headers,body=self.get(p);self.assertEqual(status,200);self.assertTrue(body);self.assertIn('camera=()',headers['Permissions-Policy']);self.assertIn('no-store',headers['Cache-Control'])
  html=self.get('/ABRIR_RITMO.html')[2].decode();self.assertIn('RITMO 3.9.13',html);self.assertIn('pwa/diferencia391.js',html);self.assertIn('pwa/diferencia391.css',html)
  sw=self.get('/sw.js')[2].decode();self.assertIn('ritmo-static-3.9.13-v1',sw);self.assertIn('/pwa/diferencia391.js',sw)
 def test_private_docs391(self):
  for p in ['/SEGURIDAD_391.txt','/DISENO_391.txt','/PRUEBAS_391.cjs','/PLAN_COMERCIAL_391.txt','/.env','/api/state']:
   self.assertIn(self.get(p)[0],(401,404),p)
 def test_native391(self):
  spec=importlib.util.spec_from_file_location('prepare',r.ROOT/'nativo39/preparar.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  with tempfile.TemporaryDirectory() as td:
   p=m.build(td);self.assertTrue((p/'pwa/diferencia391.js').is_file());self.assertTrue((p/'pwa/diferencia391.css').is_file());self.assertFalse((p/'servidor_ritmo.py').exists())
if __name__=='__main__':
 suite=unittest.TestSuite(Release391(n) for n in ('test_new_resources391','test_private_docs391','test_native391'));result=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not result.wasSuccessful())
