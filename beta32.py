"""Private staging utilities. No public registration, payments or real user data."""
import os, re, secrets, time, hmac, smtplib, ssl, json
from email.message import EmailMessage
import servidor_ritmo as r

ADMIN=os.getenv('RITMO_ADMIN_TOKEN','')
SMTP_HOST=os.getenv('RITMO_SMTP_HOST','')
SMTP_FROM=os.getenv('RITMO_SMTP_FROM','')
SMTP_USER=os.getenv('RITMO_SMTP_USER','')
SMTP_PASSWORD=os.getenv('RITMO_SMTP_PASSWORD','')
SMTP_PORT=int(os.getenv('RITMO_SMTP_PORT','465'))
INVITE_REQUIRED=os.getenv('RITMO_INVITE_REQUIRED','1' if r.PUBLIC_ORIGIN else '0')=='1'
if r.PUBLIC_ORIGIN and (not INVITE_REQUIRED or len(ADMIN)<32):
    raise RuntimeError('La beta requiere invitaciones y un secreto administrativo de al menos 32 caracteres.')

def init(c):
    c.executescript('''CREATE TABLE IF NOT EXISTS invites32(code TEXT PRIMARY KEY, expires INTEGER NOT NULL, used INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS emails32(owner TEXT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE, address TEXT NOT NULL, verified INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS codes32(owner TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, purpose TEXT NOT NULL, code TEXT NOT NULL, expires INTEGER NOT NULL, PRIMARY KEY(owner,purpose));
    CREATE TABLE IF NOT EXISTS reports32(id TEXT PRIMARY KEY, owner TEXT REFERENCES users(id) ON DELETE SET NULL, payload TEXT NOT NULL, created INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'pending');''')

def consume_invite(c,key):
    if not INVITE_REQUIRED:return
    if not isinstance(key,str) or len(key)>128:raise r.APIError(403,'Se necesita una invitación válida.')
    res=c.execute('UPDATE invites32 SET used=1 WHERE code=? AND used=0 AND expires>?',(r.digest(key),int(time.time())))
    if res.rowcount!=1:raise r.APIError(403,'Invitación inválida, caducada o ya utilizada.')

def make_invite(c):
    c.execute('DELETE FROM invites32 WHERE expires<=? OR used=1',(int(time.time()),))
    key=secrets.token_urlsafe(24);c.execute('INSERT INTO invites32(code,expires) VALUES(?,?)',(r.digest(key),int(time.time())+7*86400));return key

def email_ready():return bool(r.CIPHER and SMTP_HOST and SMTP_FROM)
def mail(address,purpose,code):
    msg=EmailMessage();msg['From']=SMTP_FROM;msg['To']=address;msg['Subject']='RITMO beta: código de '+('verificación' if purpose=='verify' else 'recuperación');msg.set_content('Código de prueba: '+code+'\nCaduca en 15 minutos. Si no lo solicitaste, ignora el mensaje. No lo compartas.')
    with smtplib.SMTP_SSL(SMTP_HOST,SMTP_PORT,timeout=8,context=ssl.create_default_context()) as s:
        if SMTP_USER:s.login(SMTP_USER,SMTP_PASSWORD)
        s.send_message(msg)

def issue_code(c,owner,address,purpose):
    code=secrets.token_urlsafe(24)
    c.execute('INSERT INTO codes32 VALUES(?,?,?,?) ON CONFLICT(owner,purpose) DO UPDATE SET code=excluded.code,expires=excluded.expires',(owner,purpose,r.digest(code),int(time.time())+900))
    # Roll back both code and pending address if delivery fails.
    mail(address,purpose,code)

def consume_code(c,owner,purpose,code):
    if not isinstance(code,str) or len(code)>128:raise r.APIError(401,'Código no válido o caducado.')
    row=c.execute('DELETE FROM codes32 WHERE owner=? AND purpose=? AND code=? AND expires>?',(owner,purpose,r.digest(code),int(time.time())))
    if row.rowcount!=1:raise r.APIError(401,'Código no válido o caducado.')

def admin(h,c,path,x):
    if not ADMIN or len(ADMIN)<32:raise r.APIError(404,'Administración no configurada.')
    if not hmac.compare_digest(h.headers.get('X-Ritmo-Admin',''),ADMIN):raise r.APIError(403,'Acceso administrativo denegado.')
    if path=='/api/admin/overview':
        users=[dict(row) for row in c.execute('SELECT username,created FROM users ORDER BY created DESC LIMIT 200')]
        reports=[]
        for row in c.execute('SELECT id,payload,created,status FROM reports32 ORDER BY created DESC LIMIT 200'):
            reports.append(dict(id=row['id'],created=row['created'],status=row['status'],**json.loads(r.decode_data('report:'+row['id'],row['payload']))))
        return h.reply(200,{'users':users,'reports':reports,'invites':c.execute('SELECT count(*) FROM invites32 WHERE used=0 AND expires>?',(int(time.time()),)).fetchone()[0]})
    if path=='/api/admin/invite':
        key=make_invite(c);c.commit();return h.reply(201,{'invite':key})
    if path=='/api/admin/report':
        if x.get('status') not in ('pending','reviewed','resolved'):raise r.APIError(400,'Estado incorrecto.')
        res=c.execute('UPDATE reports32 SET status=? WHERE id=?',(x['status'],str(x.get('id',''))));c.commit()
        if not res.rowcount:raise r.APIError(404,'Informe no encontrado.')
        return h.reply(200,{'ok':True})
    if path=='/api/admin/revoke':
        c.execute('DELETE FROM sessions WHERE owner=(SELECT id FROM users WHERE username=?)',(r.user_name(x.get('username')),));c.commit();return h.reply(200,{'ok':True})
    raise r.APIError(404,'No encontrado.')

def public(h,c,path,x):
    if path=='/api/email/request':
        if not email_ready():raise r.APIError(503,'Correo de prueba no configurado. Usa el código de recuperación.')
        r.throttle('email');name=r.user_name(x.get('username'))
        row=c.execute('SELECT u.id,e.address FROM users u JOIN emails32 e ON e.owner=u.id WHERE u.username=? AND e.verified=1',(name,)).fetchone()
        if row:
            try:issue_code(c,row['id'],r.decode_data('email:'+row['id'],row['address']),'reset');c.commit()
            except Exception:c.rollback() # generic response even on delivery failure
        return h.reply(200,{'ok':True,'message':'Si la cuenta tiene correo verificado, recibirá un código.'})
    if path=='/api/email/reset':
        r.throttle('auth');name=r.user_name(x.get('username'));p=r.valid_password(x.get('password'))
        row=c.execute('SELECT u.id FROM users u JOIN emails32 e ON e.owner=u.id WHERE u.username=? AND e.verified=1',(name,)).fetchone()
        if not row:raise r.APIError(401,'Código no válido o caducado.')
        owner=row['id'];consume_code(c,owner,'reset',x.get('code'))
        salt=secrets.token_hex(16);recovery=secrets.token_urlsafe(24)
        c.execute('UPDATE users SET salt=?,password=?,recovery=? WHERE id=?',(salt,r.password_hash(p,salt),r.digest(recovery),owner));c.execute('DELETE FROM sessions WHERE owner=?',(owner,));c.execute('DELETE FROM codes32 WHERE owner=?',(owner,));c.commit();return h.reply(200,{'recovery':recovery},'')
    raise r.APIError(404,'No encontrado.')

def account(h,c,path,x,u):
    owner=u['id']
    if path=='/api/email/setup':
        if not email_ready():raise r.APIError(503,'Correo de prueba no configurado.')
        r.throttle('email');a=x.get('email')
        if not r.check_password(x.get('password'),u):raise r.APIError(401,'Contraseña incorrecta.')
        if not isinstance(a,str) or len(a)>254 or not re.fullmatch(r'[A-Za-z0-9.!#$%&\x27*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,63}',a):raise r.APIError(400,'Dirección de correo no válida.')
        c.execute('INSERT INTO emails32 VALUES(?,?,0) ON CONFLICT(owner) DO UPDATE SET address=excluded.address,verified=0',(owner,r.encode_data('email:'+owner,a)));c.execute('DELETE FROM codes32 WHERE owner=?',(owner,))
        try:issue_code(c,owner,a,'verify')
        except Exception:raise r.APIError(503,'No se pudo enviar el código. Prueba más tarde.')
        c.commit();return h.reply(200,{'ok':True})
    if path=='/api/email/verify':
        r.throttle('email');consume_code(c,owner,'verify',x.get('code'));c.execute('UPDATE emails32 SET verified=1 WHERE owner=?',(owner,));c.commit();return h.reply(200,{'ok':True})
    if path=='/api/email/remove':
        r.throttle('auth')
        if not r.check_password(x.get('password'),u):raise r.APIError(401,'Contraseña incorrecta.')
        c.execute('DELETE FROM codes32 WHERE owner=?',(owner,));c.execute('DELETE FROM emails32 WHERE owner=?',(owner,));c.commit();return h.reply(200,{'ok':True})
    if path=='/api/reports/submit':
        r.throttle('reports');data={}
        for key,limit in [('exercise',150),('type',60),('message',1000)]:
            v=x.get(key,'')
            if not isinstance(v,str) or len(v)>limit:raise r.APIError(400,'Informe no válido.')
            data[key]=v.strip()
        if not data['message'] or not data['type']:raise r.APIError(400,'Completa el informe.')
        if c.execute('SELECT count(*) FROM reports32 WHERE owner=? AND created>?',(owner,int(time.time())-86400)).fetchone()[0]>=10:raise r.APIError(429,'Límite diario de informes alcanzado.')
        rid=secrets.token_hex(16);c.execute('INSERT INTO reports32(id,owner,payload,created) VALUES(?,?,?,?)',(rid,owner,r.encode_data('report:'+rid,json.dumps(data,ensure_ascii=False)),int(time.time())));c.commit();return h.reply(201,{'id':rid})
    raise r.APIError(404,'No encontrado.')
