import unittest
from pagos_lab import entitlement,PLANS

def event(status='active',revision=1,plan='monthly',expires=100,tx='demo-a',event_id=None):
 return dict(environment='local-fixture',synthetic=True,tx=tx,event=event_id or f'demo-event-{tx}-{revision}',status=status,revision=revision,plan=plan,expires=expires)
class PaymentLab(unittest.TestCase):
 def test_no_access_without_fixture(self):self.assertFalse(entitlement([],50)['plus'])
 def test_prices(self):self.assertEqual(PLANS,{'monthly':299,'annual':1999,'lifetime':5999})
 def test_pending_expiration(self):
  self.assertFalse(entitlement([event('pending')],50)['plus']);self.assertTrue(entitlement([event()],50)['plus']);self.assertFalse(entitlement([event()],100)['plus'])
 def test_duplicate_and_out_of_order(self):
  a=event();b=event('refunded',2);self.assertFalse(entitlement([b,a,a,b],50)['plus']);self.assertFalse(entitlement([a,b,a],50)['plus'])
 def test_lifetime_revocation(self):
  a=event(plan='lifetime',expires=None);b=event('revoked',2,plan='lifetime',expires=None);self.assertTrue(entitlement([a],999999)['plus']);self.assertFalse(entitlement([a,b],999999)['plus'])
 def test_conflict_no_fake_real(self):
  with self.assertRaises(ValueError):entitlement([dict(event(),environment='Production')],50)
  with self.assertRaises(ValueError):entitlement([event(),event('refunded')],50)
  with self.assertRaises(ValueError):entitlement([event('refunded',2),event('active',3)],50)
if __name__=='__main__':unittest.main(verbosity=2)
