"""HTTP and static asset tests with no real user data."""
import gzip,hashlib,http.client,json,threading,unittest,zipfile
from pathlib import Path
from urllib.parse import urlsplit
from PIL import Image
import servidor_ritmo as r
ROOT=Path(__file__).parent
class PWA(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.server=r.ThreadingHTTPServer(('127.0.0.1',0),r.Handler);cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
 @classmethod
 def tearDownClass(cls):
  cls.server.shutdown();cls.server.server_close();cls.thread.join()
 def get(self,path,headers={}):
  c=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=10);c.request('GET',path,headers=headers);q=c.getresponse();data=q.read();h=dict(q.getheaders());code=q.status;c.close();return code,h,data
 def test_manifest(self):
  code,h,data=self.get('/manifest.webmanifest');self.assertEqual(code,200);self.assertEqual(h['Content-Type'],'application/manifest+json');m=json.loads(data);self.assertEqual(m['start_url'],'/ABRIR_RITMO.html');self.assertEqual(m['scope'],'/');self.assertEqual(m['display'],'standalone');self.assertEqual(m['lang'],'es')
  for icon in m['icons']:
   with Image.open(ROOT/icon['src'][1:]) as im:self.assertEqual(im.size,tuple(map(int,icon['sizes'].split('x'))));im.verify()
   self.assertEqual(self.get(icon['src'])[0],200)
 def test_shell_headers_and_compression(self):
  code,h,data=self.get('/ABRIR_RITMO.html',{'Accept-Encoding':'gzip'});self.assertEqual(code,200);self.assertEqual(h['Content-Encoding'],'gzip');self.assertEqual(gzip.decompress(data),(ROOT/'ABRIR_RITMO.html').read_bytes());self.assertLess(len(data),len(gzip.decompress(data)));self.assertIn("worker-src 'self'",h['Content-Security-Policy']);self.assertIn("manifest-src 'self'",h['Content-Security-Policy']);self.assertEqual(h['Cache-Control'],'no-store');print('HTML bytes original/gzip:',len(gzip.decompress(data)),len(data))
  for path in ['/sw.js','/cuenta30.js','/pwa/client.js','/pwa/mobile.css','/pwa/apple-touch-icon.png','/pwa/assets.json']:
   self.assertEqual(self.get(path)[0],200,path)
 def test_assets_and_private_routes(self):
  assets=json.loads((ROOT/'pwa/assets.json').read_text());self.assertEqual(len(assets),2032);self.assertEqual(len(set(assets)),2032)
  for x in assets:self.assertTrue((ROOT/x[1:]).is_file(),x)
  for x in assets[::100]:self.assertEqual(self.get(x)[0],200,x)
  for x in ['/pwa/secret','/servidor_ritmo.py','/.env','/PRUEBAS_35.py','/pwa/../servidor_ritmo.py']:self.assertEqual(self.get(x)[0],404,x)
if __name__=='__main__':unittest.main()
