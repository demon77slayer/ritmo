"""Experimental local-only test accounts, with explicit invitation and revocation.
Not a production professional service. No access to snapshots or health data.
"""
import os, time, secrets, hashlib
from pathlib import Path

def enabled(r):
    return (not r.PUBLIC_ORIGIN and os.environ.get('RITMO_LAB395')=='1'
            and bool(os.environ.get('RITMO_DB'))
            and Path(os.environ['RITMO_DB']).resolve()==r.DB.resolve()
            and r.DB.name=='ritmo-lab.sqlite3')

def init(c):
    c.executescript('''
    CREATE TABLE IF NOT EXISTS lab395_roles(owner TEXT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE);
    CREATE TABLE IF NOT EXISTS lab395_invites(token TEXT PRIMARY KEY,coach TEXT NOT NULL REFERENCES lab395_roles(owner) ON DELETE CASCADE, client TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, expires INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS lab395_links(coach TEXT NOT NULL REFERENCES lab395_roles(owner) ON DELETE CASCADE,client TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,PRIMARY KEY(coach,client));
    CREATE TABLE IF NOT EXISTS lab395_templates(id TEXT PRIMARY KEY,coach TEXT NOT NULL,client TEXT NOT NULL,title TEXT NOT NULL,FOREIGN KEY(coach,client) REFERENCES lab395_links(coach,client) ON DELETE CASCADE);
    ''')

def digest(x):return hashlib.sha256(x.encode()).hexdigest()

def route(r,h,c,method,path,x,u):
    if not enabled(r) or not u['username'].startswith('lab_'):raise r.APIError(404,'No encontrado.')
    owner=u['id']; action=path.removeprefix('/api/lab395/')
    if method=='GET' and action=='state':
        rows=c.execute('SELECT l.coach,l.client,a.username coach_alias,b.username client_alias FROM lab395_links l JOIN users a ON a.id=l.coach JOIN users b ON b.id=l.client WHERE l.coach=? OR l.client=?',(owner,owner)).fetchall()
        links=[{'alias':v['client_alias'] if v['coach']==owner else v['coach_alias'],'side':'coach' if v['coach']==owner else 'client','templates':[dict(t) for t in c.execute('SELECT id,title FROM lab395_templates WHERE coach=? AND client=? ORDER BY title,id',(v['coach'],v['client']))]} for v in rows]
        return h.reply(200,{'coach':bool(c.execute('SELECT 1 FROM lab395_roles WHERE owner=?',(owner,)).fetchone()),'links':links,'experimental':True})
    if method!='POST':raise r.APIError(404,'No encontrado.')
    c.execute('BEGIN IMMEDIATE')
    if action=='coach':
        if x.get('synthetic') is not True:raise r.APIError(400,'Solo cuentas ficticias.')
        c.execute('INSERT OR IGNORE INTO lab395_roles VALUES(?)',(owner,))
    elif action=='leave-coach':
        c.execute('DELETE FROM lab395_roles WHERE owner=?',(owner,))
    elif action=='invite':
        if not c.execute('SELECT 1 FROM lab395_roles WHERE owner=?',(owner,)).fetchone():raise r.APIError(403,'Activa el rol experimental.')
        alias=r.user_name(x.get('alias')); client=c.execute('SELECT id FROM users WHERE username=?',(alias,)).fetchone()
        if not alias.startswith('lab_') or not client or client['id']==owner:raise r.APIError(400,'Cuenta ficticia no válida.')
        c.execute('DELETE FROM lab395_invites WHERE expires<=? OR (coach=? AND client=?)',(int(time.time()),owner,client['id']))
        if c.execute('SELECT 1 FROM lab395_links WHERE coach=? AND client=?',(owner,client['id'])).fetchone():raise r.APIError(409,'Ya existe una relación.')
        token=secrets.token_urlsafe(24);c.execute('INSERT INTO lab395_invites VALUES(?,?,?,?)',(digest(token),owner,client['id'],int(time.time())+900));c.commit();return h.reply(201,{'code':token,'expires_in':900})
    elif action=='accept':
        code=x.get('code'); alias=r.user_name(x.get('coach'))
        if not isinstance(code,str) or len(code)>100 or x.get('consent') is not True:raise r.APIError(400,'Confirma el alias del profesional y el consentimiento de prueba.')
        inv=c.execute('SELECT i.*,u.username FROM lab395_invites i JOIN users u ON u.id=i.coach WHERE token=? AND client=? AND expires>?',(digest(code),owner,int(time.time()))).fetchone()
        if not inv or inv['username']!=alias:raise r.APIError(400,'Invitación inválida o caducada.')
        c.execute('INSERT OR IGNORE INTO lab395_links VALUES(?,?)',(inv['coach'],owner));c.execute('DELETE FROM lab395_invites WHERE token=?',(digest(code),))
    elif action in ('revoke','assign','remove-template'):
        side=x.get('side');alias=r.user_name(x.get('alias')); other=c.execute('SELECT id FROM users WHERE username=?',(alias,)).fetchone()
        if side not in ('coach','client') or not other:raise r.APIError(404,'Relación no encontrada.')
        coach,client=(owner,other['id']) if side=='coach' else (other['id'],owner)
        if not c.execute('SELECT 1 FROM lab395_links WHERE coach=? AND client=?',(coach,client)).fetchone():raise r.APIError(404,'Relación no encontrada.')
        if action=='revoke':
            c.execute('DELETE FROM lab395_links WHERE coach=? AND client=?',(coach,client));c.execute('DELETE FROM lab395_invites WHERE coach=? AND client=?',(coach,client))
        elif side!='coach':raise r.APIError(403,'Solo el profesional puede gestionar etiquetas de plantilla.')
        elif action=='assign':
            title=x.get('title')
            if not isinstance(title,str) or not 1<=len(title.strip())<=80 or any(ord(a)<32 for a in title):raise r.APIError(400,'Título no válido.')
            if c.execute('SELECT count(*) FROM lab395_templates WHERE coach=? AND client=?',(coach,client)).fetchone()[0]>=20:raise r.APIError(400,'Capacidad de prueba alcanzada.')
            c.execute('INSERT INTO lab395_templates VALUES(?,?,?,?)',(secrets.token_hex(12),coach,client,title.strip()))
        else:
            tid=x.get('id');
            if not isinstance(tid,str):raise r.APIError(400,'Identificador no válido.')
            c.execute('DELETE FROM lab395_templates WHERE id=? AND coach=? AND client=?',(tid,coach,client))
    else:raise r.APIError(404,'No encontrado.')
    c.commit();return h.reply(200,{'ok':True})
