import unittest,json
from PRUEBAS_HTTP_394 import Test394
import servidor_ritmo as r
class Test396(Test394):
 def test_malformed_scalars396(self):
  for payload in [b'{"username":"alias","password":"long-password-\\ud800"}',b'{"x":1e999}',b'{"\\udfff":1}',('{"x":'+'['*26+'0'+']'*26+'}').encode()]:
   self.assertEqual(self.post_raw(payload),400,payload)
  for value in ['\ud800', '\udfff']:
   with self.assertRaises(r.APIError) as e:r.validate_snapshot({'name':value,'routines':[],'history':[],'custom':[]})
   self.assertEqual(e.exception.status,400)
 def test_valid_unicode396(self):
  state={'name':'Prueba á 🧪','routines':[],'history':[],'custom':[]}
  self.assertEqual(json.loads(r.validate_snapshot(state)),state)
  self.assertEqual(self.post_raw(b'{"username":"alias_missing","password":"test-password-123"}'),401)
if __name__=='__main__':
 suite=unittest.TestSuite(Test396(n) for n in ('test_malformed_scalars396','test_valid_unicode396'));res=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not res.wasSuccessful())
