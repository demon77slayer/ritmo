"""HTTP integration with synthetic data; SMTP transport replaced by a test double."""
import unittest, tempfile, time, json, os, http.client
from pathlib import Path
from unittest.mock import patch
from PRUEBAS_31 import Beta
import servidor_ritmo as r, beta32 as b, copias_programadas32 as backups
class NewBeta(Beta):
    def request(self,path,data,*,admin='',cookie='',owner=''):
        h={'Host':'beta.example.invalid','X-Ritmo-Proxy':r.PROXY_SECRET,'Origin':r.PUBLIC_ORIGIN,'X-Ritmo-Request':'1','X-Ritmo-Admin':admin,'X-Ritmo-Account':owner,'Cookie':cookie,'Content-Type':'application/json'}
        c=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=12);c.request('POST',path,json.dumps(data),h);res=c.getresponse();code=res.status;out=json.loads(res.read());heads=dict(res.getheaders());c.close();return code,out,heads
    def test_invite_and_admin(self):
        self.assertEqual(self.request('/api/admin/overview',{})[0],403)
        status,i,_=self.request('/api/admin/invite',{},admin=b.ADMIN);self.assertEqual(status,201)
        data={'username':'invite_user','password':'testing-only-password'}
        self.assertEqual(self.request('/api/register',data)[0],403)
        self.assertEqual(self.request('/api/register',dict(data,invite=i['invite']))[0],201)
        self.assertEqual(self.request('/api/register',dict(data,username='other_user',invite=i['invite']))[0],403)
        with r.connect() as db:
            expired=b.make_invite(db);db.execute('UPDATE invites32 SET expires=0 WHERE code=?',(r.digest(expired),))
        self.assertEqual(self.request('/api/register',dict(data,username='expired_user',invite=expired))[0],403)
        out=self.request('/api/admin/overview',{},admin=b.ADMIN)[1];self.assertEqual(out['users'][0]['username'],'invite_user');self.assertEqual(set(out['users'][0]),{'username','created'})
    def test_report_and_revoke(self):
        uid,c=self.register();d={'exercise':'abc','type':'Imagen','message':'<script>test</script>'}
        self.assertEqual(self.request('/api/reports/submit',d)[0],401)
        status,o,_=self.request('/api/reports/submit',d,cookie=c,owner=uid);self.assertEqual(status,201)
        with r.connect() as db:self.assertTrue(db.execute('SELECT payload FROM reports32').fetchone()[0].startswith('enc31:'))
        report=self.request('/api/admin/overview',{},admin=b.ADMIN)[1]['reports'][0];self.assertEqual(report['message'],d['message']);self.assertNotIn('owner',report)
        self.assertEqual(self.request('/api/admin/report',{'id':o['id'],'status':'resolved'},admin=b.ADMIN)[0],200)
        self.assertEqual(self.request('/api/admin/overview',{},admin=b.ADMIN)[1]['reports'][0]['status'],'resolved')
        self.assertEqual(self.request('/api/admin/revoke',{'username':'alias_test'},admin=b.ADMIN)[0],200);self.assertEqual(self.req('/api/me',cookie=c)[0],401)
    def test_email_verified_only_and_one_time(self):
        uid,c=self.register();post=lambda path,d:self.request('/api/email/'+path,d,cookie=c,owner=uid)
        messages=[]
        with patch.object(b,'email_ready',return_value=True),patch.object(b,'mail',side_effect=lambda a,p,k:messages.append((a,p,k))):
            d={'email':'test@example.invalid','password':'testing-only-password'}
            self.assertEqual(post('setup',dict(d,password='bad'))[0],401)
            self.assertEqual(post('setup',d)[0],200);verify=messages[-1][2]
            self.assertEqual(post('request',{'username':'alias_test'})[0],200);self.assertEqual(len(messages),1)
            self.assertEqual(post('verify',{'code':'bad'})[0],401);self.assertEqual(post('verify',{'code':verify})[0],200);self.assertEqual(post('verify',{'code':verify})[0],401)
            self.assertEqual(post('request',{'username':'alias_test'})[0],200);code=messages[-1][2]
            with r.connect() as db:self.assertNotIn('test@example.invalid',db.execute('SELECT address FROM emails32').fetchone()[0])
            d={'username':'alias_test','password':'new-test-password-only','code':code};self.assertEqual(post('reset',d)[0],200);self.assertEqual(post('reset',d)[0],401);self.assertEqual(self.req('/api/me',cookie=c)[0],401)
            self.assertEqual(self.req('/api/login','POST',{'username':'alias_test','password':d['password']})[0],200)
    def test_email_delivery_failure_and_backup_rotation(self):
        uid,c=self.register()
        with patch.object(b,'email_ready',return_value=True),patch.object(b,'mail',side_effect=RuntimeError('test failure')):
            self.assertEqual(self.request('/api/email/setup',{'email':'test@example.invalid','password':'testing-only-password'},cookie=c,owner=uid)[0],503)
        with r.connect() as db:self.assertEqual(db.execute('SELECT count(*) FROM emails32').fetchone()[0],0)
        folder=Path(self.tmp.name)/'backups';folder.mkdir();old=folder/'ritmo-20000101-000000-000000.sqlite3';old.write_bytes(b'old');os.utime(old,(time.time()-20*86400,)*2);keep=folder/'manual.sqlite3';keep.write_bytes(b'keep');new=backups.run(folder,14);self.assertTrue(new.exists());self.assertFalse(old.exists());self.assertTrue(keep.exists())
if __name__=='__main__':unittest.main(verbosity=2)
