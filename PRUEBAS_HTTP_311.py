import json,unittest, tempfile,importlib.util
import servidor_ritmo as r
from PRUEBAS_31 import Beta
from PRUEBAS_HTTP_38 import Test38
class Connect311(Beta):
 def test_two_clients311(self):
  owner,c1=self.register('alias_311');status,u,h=self.req('/api/login','POST',{'username':'alias_311','password':'testing-only-password'});self.assertEqual(status,200);c2=h['Set-Cookie'].split(';')[0];self.assertNotEqual(c1,c2)
  s={'name':'Ficticio','routines':[],'history':[],'custom':[],'personal311':{'cards':['diary','calendar'],'notes':[{'date':'2026-12-05','text':'Prueba ficticia'}],'events':[{'date':'2026-12-06','kind':'rest','routine':''}]}}
  self.assertEqual(self.req('/api/state','PUT',{'revision':0,'data':s},cookie=c1,owner=owner)[0],200)
  self.assertEqual(self.req('/api/state',cookie=c2,owner=owner)[1]['data'],s)
  self.assertEqual(self.req('/api/state','PUT',{'revision':0,'data':dict(s,name='stale')},cookie=c2,owner=owner)[0],409)
  other,c3=self.register('alias_311_other');self.assertEqual(self.req('/api/state',cookie=c3,owner=other)[1]['revision'],0)
  self.assertEqual(self.req('/api/state',cookie=c3,owner=owner)[0],409)
 def test_metadata311(self):
  x={'name':'Ficticio','routines':[],'history':[],'custom':[]};self.assertEqual(json.loads(r.validate_snapshot(x)),x)
  for bad in [{'cards':['bad'],'notes':[],'events':[]},{'cards':['diary'],'notes':[{'date':'2026-02-30','text':'x'}],'events':[]},{'cards':[],'notes':[{'date':'2026-12-05','text':'x'*501}],'events':[]},{'cards':[[]],'notes':[],'events':[]},{'cards':[],'notes':[],'events':[{'date':'2026-12-05','kind':'routine','routine':'<bad>'}]}]:
   with self.assertRaises(r.APIError) as e:r.validate_snapshot(dict(x,personal311=bad))
   self.assertEqual(e.exception.status,400)
class Static311(Test38):
 @classmethod
 def setUpClass(cls):
  r.PUBLIC_ORIGIN='';r.PROXY_SECRET='';super().setUpClass()
 def test_assets311(self):
  self.assertEqual(self.get('/pwa/personal311.js')[0],200)
  self.assertIn(b'pwa/personal311.js',self.get('/ABRIR_RITMO.html')[2]);self.assertIn(b'ritmo-static-3.9.13-v1',self.get('/sw.js')[2])
  for p in ['/preparacion311/contratos_lab.cjs','/preparacion311/demo_publicable/index.html','/laboratorio395.html']:self.assertEqual(self.get(p)[0],404)
 def test_native311(self):
  spec=importlib.util.spec_from_file_location('prepare',r.ROOT/'nativo39/preparar.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  with tempfile.TemporaryDirectory() as td:
   p=m.build(td);self.assertTrue((p/'pwa/personal311.js').is_file());self.assertFalse((p/'preparacion311').exists());self.assertFalse((p/'servidor_ritmo.py').exists())
if __name__=='__main__':
 suite=unittest.TestSuite([Connect311('test_two_clients311'),Connect311('test_metadata311'),Static311('test_assets311'),Static311('test_native311')]);res=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not res.wasSuccessful())
