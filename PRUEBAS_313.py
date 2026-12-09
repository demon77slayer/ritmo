import unittest,tempfile,http.client,threading,hashlib,json
from pathlib import Path
from http.server import ThreadingHTTPServer
from PROBAR_MOVIL import prepare_guest,handler_factory,private_ipv4,ROOT
from PRUEBAS_HTTP_311 import Static311
class Mobile313(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();cls.root=prepare_guest(cls.tmp.name);cls.token='test-private-token';cls.server=ThreadingHTTPServer(('127.0.0.1',0),None);cls.port=cls.server.server_port;cls.server.RequestHandlerClass=handler_factory(cls.root,cls.token,'127.0.0.1',cls.port);cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
 @classmethod
 def tearDownClass(cls):cls.server.shutdown();cls.server.server_close();cls.thread.join();cls.tmp.cleanup()
 def get(self,path,method='GET',host=None):
  c=http.client.HTTPConnection('127.0.0.1',self.port,timeout=4);c.request(method,path,headers={'Host':host or f'127.0.0.1:{self.port}'});r=c.getresponse();data=r.read();out=(r.status,data,dict(r.getheaders()));c.close();return out
 def test_private(self):
  for ip in ['192.168.0.4','10.0.0.2','172.31.0.3']:self.assertTrue(private_ipv4(ip))
  for ip in ['8.8.8.8','127.0.0.1','0.0.0.0','172.32.0.1','::1','169.254.0.1']:self.assertFalse(private_ipv4(ip))
 def test_full_shell(self):
  s,b,h=self.get('/'+self.token+'/ABRIR_RITMO.html');self.assertEqual(s,200);self.assertIn(b'pwa/mobile313.css',b);self.assertIn(b'const repData=',b);self.assertIn(b'Prueba m',b);self.assertEqual(h['Referrer-Policy'],'no-referrer');self.assertIn('camera=()',h['Permissions-Policy'])
  for x in ['pwa/mobile313.css','pwa/search312.js','pwa/experience398.js','pwa/personal311.js','pwa/control397.js']:
   st,body,_=self.get('/'+self.token+'/'+x);self.assertEqual(st,200);self.assertEqual(body,(ROOT/x).read_bytes())
  self.assertIn(b'const serverMode30=false;',self.get('/'+self.token+'/cuenta30.js')[1]);self.assertIn(b'const onlineMode31=false;',self.get('/'+self.token+'/cuenta30.js')[1]);self.assertFalse((self.root/'servidor_ritmo.py').exists())
 def test_all_images(self):
  paths=json.loads((ROOT/'pwa/assets.json').read_text());self.assertEqual(len(paths),2032)
  for p in paths:self.assertEqual(hashlib.sha256((self.root/p[1:]).read_bytes()).digest(),hashlib.sha256((ROOT/p[1:]).read_bytes()).digest())
  for p in paths[::43]:self.assertEqual(self.get('/'+self.token+p)[0],200)
 def test_no_private_routes(self):
  for p in ['/','/ABRIR_RITMO.html','/wrong/ABRIR_RITMO.html','/'+self.token+'/servidor_ritmo.py','/'+self.token+'/api/state','/'+self.token+'/admin32.html','/'+self.token+'/laboratorio395.html','/'+self.token+'/../ABRIR_RITMO.html','/'+self.token+'/%2e%2e/ABRIR_RITMO.html','/'+self.token+'/imagenes/secret.txt','/'+self.token+'/sw.js']:
   self.assertEqual(self.get(p)[0],404,p)
  self.assertEqual(self.get('/'+self.token+'/',host='example.com')[0],403);self.assertEqual(self.get('/'+self.token+'/api/state','POST')[0],405)
class Static313(Static311):
 def test_mobile_shell(self):
  self.assertEqual(self.get('/pwa/mobile313.css')[0],200);self.assertIn(b'pwa/mobile313.css',self.get('/ABRIR_RITMO.html')[2]);self.assertIn(b'/pwa/mobile313.css',self.get('/sw.js')[2]);self.assertEqual(self.get('/PROBAR_MOVIL.py')[0],404)
if __name__=='__main__':
 suite=unittest.TestSuite([*unittest.defaultTestLoader.loadTestsFromTestCase(Mobile313),Static313('test_mobile_shell')]);res=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not res.wasSuccessful())
