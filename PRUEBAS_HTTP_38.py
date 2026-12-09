import unittest, http.client, threading
from pathlib import Path
import servidor_ritmo as r
class Test38(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.server=r.ThreadingHTTPServer(('127.0.0.1',0),r.Handler);cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
 @classmethod
 def tearDownClass(cls):
  cls.server.shutdown();cls.server.server_close();cls.thread.join()
 def get(self,path,headers={}):
  c=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=10);c.request('GET',path,headers=headers);q=c.getresponse();data=q.read();h=dict(q.getheaders());code=q.status;c.close();return code,h,data
 def test_new_public_resources(self):
  for path in ['/pwa/import38.js','/pwa/vault38.js','/pwa/ui38.js','/pwa/access38.css','/pwa/landing38.css','/presentacion38.html']:
   status,headers,data=self.get(path);self.assertEqual(status,200,path);self.assertIn("frame-ancestors 'none'",headers['Content-Security-Policy']);self.assertTrue(data)
  for path in ['/PRUEBAS_38.cjs','/AUDITORIA_38.txt','/.env','/ritmo.sqlite3','/pwa/../servidor_ritmo.py']:
   self.assertEqual(self.get(path)[0],404,path)
 def test_image_revalidation(self):
  status,h,data=self.get('/imagenes/0001.webp');self.assertEqual(status,200);self.assertTrue(data);status,h2,data2=self.get('/imagenes/0001.webp',{'If-None-Match':h['ETag']});self.assertEqual(status,304);self.assertEqual(data2,b'');self.assertEqual(h2['ETag'],h['ETag'])
 def test_prices_and_privacy(self):
  text=self.get('/presentacion38.html')[2].decode();self.assertIn('2,99 €',text);self.assertIn('19,99 €',text);self.assertIn('59,99 €',text);self.assertIn('No se realizan cobros',text)
  text=self.get('/privacidad32.html')[2].decode();self.assertIn('AES-GCM',text);self.assertIn('no están cifradas',text)
if __name__=='__main__':unittest.main()
