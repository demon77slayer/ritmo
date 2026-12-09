"""RITMO 3.9.13: local o beta privada tras proxy HTTPS. Python 3.10+.
No publicar directamente en Internet. Correo opcional de prueba; no cobra.
"""
import hashlib, hmac, json, os, re, secrets, sqlite3, time, threading, mimetypes
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import urlsplit, unquote
from collections import defaultdict, deque
from contextlib import contextmanager
import socket, sys, math
if __name__=='__main__': sys.modules['servidor_ritmo']=sys.modules[__name__]
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent
DB=Path(os.environ.get('RITMO_DB', str(Path.home()/'.ritmo30'/'ritmo.sqlite3')))
MAX=8*1024*1024
# Local mode remains compatible with 3.0; online mode requires explicit secrets.
PUBLIC_ORIGIN=os.environ.get('RITMO_PUBLIC_ORIGIN','').rstrip('/')
PROXY_SECRET=os.environ.get('RITMO_PROXY_SECRET','')
KEY=os.environ.get('RITMO_DATA_KEY','')
CIPHER=None
if KEY:
    from cryptography.fernet import Fernet
    CIPHER=Fernet(KEY.encode('ascii'))
if PUBLIC_ORIGIN:
    parsed=urlparse(PUBLIC_ORIGIN)
    if parsed.scheme!='https' or not parsed.hostname or parsed.path or parsed.params or parsed.query or parsed.fragment or parsed.username or parsed.password or len(PROXY_SECRET)<32 or CIPHER is None:
        raise RuntimeError('Beta HTTPS: configura origen HTTPS, secreto de proxy y clave de cifrado válidos.')

def encode_data(owner,raw):
    return 'enc31:'+CIPHER.encrypt((owner+'\n'+raw).encode()).decode() if CIPHER else raw

def decode_data(owner,raw):
    if raw.startswith('enc31:'):
        if CIPHER is None: raise RuntimeError('Se requiere la clave de cifrado original.')
        data=CIPHER.decrypt(raw[6:].encode()).decode()
        prefix=owner+'\n'
        if not data.startswith(prefix): raise RuntimeError('Propietario de datos incorrecto.')
        return data[len(prefix):]
    if PUBLIC_ORIGIN: raise RuntimeError('Migra los datos locales antes de activar la beta.')
    return raw

TTL=7*86400
USERNAME=re.compile(r'[a-z0-9_.-]{3,40}\Z')
STATIC={'imagenes','imagenes_art','imagenes_open','mapa_anatomico'}
# Only catalog images and explicit attribution documents, never arbitrary files in asset directories.
STATIC_ASSETS39=frozenset(v.lstrip('/') for v in json.loads((ROOT/'pwa/assets.json').read_text(encoding='utf-8'))) | frozenset(p.relative_to(ROOT).as_posix() for base in ('imagenes_art','mapa_anatomico') for p in (ROOT/base).glob('*.md')) | frozenset({'mapa_anatomico/CAMBIOS.txt'})
BLOCK={'__proto__','constructor','prototype'}
class APIError(Exception):
    def __init__(self,status,msg): self.status=status; self.msg=msg

@contextmanager
def connect():
    c=sqlite3.connect(DB,timeout=10); c.row_factory=sqlite3.Row
    c.execute('PRAGMA foreign_keys=ON'); c.execute('PRAGMA secure_delete=ON')
    try:
        with c: yield c
    finally: c.close()

def init():
    DB.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    with connect() as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, username TEXT UNIQUE NOT NULL, salt TEXT NOT NULL, password TEXT NOT NULL, recovery TEXT NOT NULL, created INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, owner TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, expires INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS snapshots(owner TEXT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE, revision INTEGER NOT NULL, data TEXT NOT NULL, updated INTEGER NOT NULL);''')
        import beta32
        beta32.init(c)
        import laboratorio395
        if laboratorio395.enabled(sys.modules[__name__]): laboratorio395.init(c)
        # Fail closed: verify the encryption key before serving existing records.
        rows=c.execute('SELECT owner,data FROM snapshots').fetchall()
        for row in rows:
            if row['data'].startswith('enc31:'): decode_data(row['owner'],row['data'])
            elif CIPHER:
                c.execute('UPDATE snapshots SET data=? WHERE owner=?',(encode_data(row['owner'],row['data']),row['owner']))
        for owner,raw in c.execute('SELECT owner,address FROM emails32'):
            decode_data('email:'+owner,raw)
        for rid,raw in c.execute('SELECT id,payload FROM reports32'):
            if raw.startswith('enc31:'):decode_data('report:'+rid,raw)
            elif CIPHER:c.execute('UPDATE reports32 SET payload=? WHERE id=?',(encode_data('report:'+rid,raw),rid))
    try: os.chmod(DB,0o600)
    except OSError: pass

def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def password_hash(p,salt):
    with _auth_gate:
        return hashlib.scrypt(p.encode(),salt=bytes.fromhex(salt),n=2**15,r=8,p=1,maxmem=64*1024*1024).hex()
def valid_password(p):
    if not isinstance(p,str) or not 12<=len(p)<=128: raise APIError(400,'La contraseña debe tener entre 12 y 128 caracteres.')
    return p

def user_name(v):
    if not isinstance(v,str) or not USERNAME.fullmatch(v.strip().lower()): raise APIError(400,'Usuario: 3–40 letras sin tilde, números, punto, guion o guion bajo.')
    return v.strip().lower()

def check_password(p,row):
    return isinstance(p,str) and len(p)<=128 and hmac.compare_digest(password_hash(p,row['salt']),row['password'])

def new_token(c,owner):
    token=secrets.token_urlsafe(32); now=int(time.time()); c.execute('DELETE FROM sessions WHERE expires<?',(now,)); c.execute('INSERT INTO sessions VALUES(?,?,?)',(digest(token),owner,now+TTL)); return token

def validate_snapshot(s):
    if not isinstance(s,dict) or not isinstance(s.get('name'),str) or len(s['name'])>100: raise APIError(400,'Copia de datos no válida.')
    for key in ('routines','history','custom'):
        if not isinstance(s.get(key),list) or len(s[key])>30000: raise APIError(400,'Lista de datos no válida.')
    if any(s.get(k) is not None and not isinstance(s[k],dict) for k in ('active','draft27')): raise APIError(400,'Sesión no válida.')
    for h in s['routines']+s['history']+([s['active']] if s.get('active') is not None else [])+([s['draft27']] if s.get('draft27') is not None else []):
        if not isinstance(h,dict) or not isinstance(h.get('items'),list) or len(h['items'])>1000: raise APIError(400,'Registro de sesión no válido.')
        for e in h['items']:
            if not isinstance(e,dict) or not isinstance(e.get('sets'),list) or len(e['sets'])>5000 or any(not isinstance(t,dict) for t in e['sets']): raise APIError(400,'Registro de ejercicio no válido.')
    # Identifiers are used by legacy inline action handlers; reject metacharacters.
    def safe_id(v): return isinstance(v,str) and 0<len(v)<=120 and all(ch.isalnum() or ch in '_ -' for ch in v)
    for h in s['routines']+s['history']+([s['active']] if s.get('active') is not None else [])+([s['draft27']] if s.get('draft27') is not None else []):
        if 'id' in h and not safe_id(h['id']): raise APIError(400,'Identificador de sesión no válido.')
        if h.get('editId') is not None and not safe_id(h['editId']): raise APIError(400,'Identificador de plantilla no válido.')
        for e in h['items']:
            if 'id' in e and not safe_id(e['id']): raise APIError(400,'Identificador de ejercicio no válido.')
    for e in s['custom']:
        if not isinstance(e,dict) or ('id' in e and not safe_id(e['id'])): raise APIError(400,'Ejercicio personalizado no válido.')
    # New optional metadata: bounded private notes, calendar tags and dashboard shortcuts.
    if 'personal311' in s:
        from datetime import date
        x=s['personal311']; allowed={'routines','library','data','profile','monthly','calendar','diary','academy','compare','classic'}
        def valid_date(v):
            try: return isinstance(v,str) and len(v)==10 and date.fromisoformat(v).isoformat()==v
            except (ValueError,TypeError): return False
        def fail(): raise APIError(400,'Metadatos personales no válidos.')
        if not isinstance(x,dict) or set(x)!={'cards','notes','events'}: fail()
        cards=x['cards'];notes=x['notes'];events=x['events']
        if not isinstance(cards,list) or len(cards)>10 or any(not isinstance(k,str) or k not in allowed for k in cards) or len(set(cards))!=len(cards): fail()
        if not isinstance(notes,list) or len(notes)>1000 or not isinstance(events,list) or len(events)>1000: fail()
        for n in notes:
            if not isinstance(n,dict) or set(n)!={'date','text'} or not valid_date(n['date']) or not isinstance(n['text'],str) or not n['text'].strip() or len(n['text'])>500: fail()
        for e in events:
            if not isinstance(e,dict) or set(e)!={'date','kind','routine'} or not valid_date(e['date']) or not (e['kind']=='rest' and e['routine']=='' or e['kind']=='routine' and safe_id(e['routine'])): fail()
        if len({n['date'] for n in notes})!=len(notes) or len({e['date'] for e in events})!=len(events): fail()
    # Reject prototype-pollution keys, excessive nesting and non-finite numbers.
    todo=[(s,0)]
    while todo:
        v,depth=todo.pop()
        if depth>20: raise APIError(400,'Datos demasiado anidados.')
        if isinstance(v,dict):
            if BLOCK.intersection(v): raise APIError(400,'Clave de datos no válida.')
            todo.extend((x,depth+1) for x in v.values())
        elif isinstance(v,list): todo.extend((x,depth+1) for x in v)
    try: raw=json.dumps(s,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    except (ValueError,TypeError): raise APIError(400,'Datos no válidos.')
    try: size=len(raw.encode('utf-8',errors='strict'))
    except UnicodeError: raise APIError(400,'Texto Unicode no válido.')
    if size>MAX-1024: raise APIError(413,'Copia demasiado grande. Exporta una copia local.')
    return raw

def validate_limits(new,old):
    old=old or {'routines':[]}
    # Demo entitlement only: not evidence of purchase. Future billing must be server-owned.
    plus=new.get('plus') is True and new.get('plan26') in ('monthly','annual','lifetime')
    # Free retains existing over-quota templates but cannot add new ones above the cap.
    old_ids={r.get('id') for r in old.get('routines',[])}
    if not plus and len(new['routines'])>5 and (len(new['routines'])>len(old_ids) or any(r.get('id') not in old_ids for r in new['routines'])):
        raise APIError(400,'El plan Free admite cinco rutinas nuevas guardadas. Conserva una copia de las anteriores.')
    def count(r): return sum(max(1,len(e['sets'])) for e in r['items'])
    existing={r.get('id'):count(r) for r in old.get('routines',[])}
    ids=set()
    for r in new['routines']:
        rid=r.get('id')
        if not isinstance(rid,str) or not rid or rid in ids: raise APIError(400,'Identificador de rutina no válido o duplicado.')
        ids.add(rid)
        if count(r)>max(300,existing.get(rid,0)): raise APIError(400,'Capacidad técnica de rutina excedida.')

_attempts=defaultdict(deque); _lock=threading.Lock(); _auth_gate=threading.BoundedSemaphore(2)
DUMMY_SALT=secrets.token_hex(16)
def throttle(key):
    with _lock:
        q=_attempts[key]; now=time.monotonic()
        while q and q[0]<now-60: q.popleft()
        if len(q)>=20: raise APIError(429,'Demasiados intentos. Prueba dentro de un minuto.')
        q.append(now)

def strict_pairs394(pairs):
    out={}
    for key,value in pairs:
        if key in out: raise ValueError('Clave repetida')
        out[key]=value
    return out

def accepts_gzip(header):
    for item in header.split(','):
        parts=[p.strip().lower() for p in item.split(';')]
        if parts[0]!='gzip': continue
        try: return all(0<float(p[2:])<=1 for p in parts[1:] if p.startswith('q='))
        except ValueError: return False
    return False

class Handler(BaseHTTPRequestHandler):
    server_version='RITMO/3.9.13'; sys_version=''
    def setup(self):
        super().setup(); self.connection.settimeout(15)
    def end_headers(self):
        self.send_header('Permissions-Policy','camera=(), microphone=(), geolocation=(), payment=(), usb=()')
        if PUBLIC_ORIGIN: self.send_header('Strict-Transport-Security','max-age=31536000')
        super().end_headers()
    def log_message(self,*args): pass # no logs with account details
    def reply(self,status,data,cookie=None):
        raw=json.dumps(data,ensure_ascii=False,allow_nan=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(raw))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','no-referrer'); self.send_header('X-Frame-Options','DENY')
        if cookie is not None: self.send_header('Set-Cookie',f'ritmo_session={cookie}; Path=/; HttpOnly; SameSite=Strict; Max-Age={TTL if cookie else 0}'+('; Secure' if PUBLIC_ORIGIN else ''))
        self.end_headers(); self.wfile.write(raw)
    def host_check(self):
        if PUBLIC_ORIGIN:
            if self.headers.get('Host')!=urlsplit(PUBLIC_ORIGIN).netloc or not hmac.compare_digest(self.headers.get('X-Ritmo-Proxy',''),PROXY_SECRET): raise APIError(403,'Proxy no autorizado.')
            return
        port=self.server.server_port
        if self.headers.get('Host') not in (f'127.0.0.1:{port}',f'localhost:{port}'): raise APIError(403,'Host no permitido.')
    def token(self):
        try:
            c=SimpleCookie(self.headers.get('Cookie','')); return c['ritmo_session'].value if 'ritmo_session' in c else ''
        except Exception: return ''
    def owner(self,c,expected=True):
        row=c.execute('SELECT u.* FROM users u JOIN sessions s ON u.id=s.owner WHERE s.token=? AND s.expires>?',(digest(self.token()),int(time.time()))).fetchone()
        if not row: raise APIError(401,'Inicia sesión de nuevo.')
        if expected and self.headers.get('X-Ritmo-Account')!=row['id']: raise APIError(409,'La cuenta de este navegador ha cambiado. Recarga antes de continuar.')
        return row
    def body(self):
        origin=self.headers.get('Origin'); expected=PUBLIC_ORIGIN or 'http://'+self.headers['Host']
        if origin!=expected or self.headers.get('X-Ritmo-Request')!='1': raise APIError(403,'Solicitud de otro origen rechazada.')
        if self.headers.get('Transfer-Encoding') or len(self.headers.get_all('Content-Length',[]))!=1: raise APIError(400,'Longitud de solicitud no válida.')
        if self.headers.get_content_type()!='application/json': raise APIError(415,'Se requiere JSON.')
        try: n=int(self.headers.get('Content-Length','0'))
        except ValueError: raise APIError(400,'Longitud inválida.')
        if n<1 or n>MAX: raise APIError(413,'Solicitud demasiado grande.')
        try:
            raw=self.rfile.read(n)
            if len(raw)!=n: raise ValueError('Solicitud incompleta')
            x=json.loads(raw,object_pairs_hook=strict_pairs394,parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
        except (ValueError,RecursionError): raise APIError(400,'JSON no válido.')
        if not isinstance(x,dict): raise APIError(400,'JSON no válido.')
        # JSON may contain escaped lone surrogates or exponent overflow even when it parses.
        todo=[(x,0)]
        while todo:
            v,depth=todo.pop()
            if depth>24: raise APIError(400,'JSON demasiado anidado.')
            if isinstance(v,str):
                try: v.encode('utf-8',errors='strict')
                except UnicodeError: raise APIError(400,'Texto Unicode no válido.')
            elif isinstance(v,float) and not math.isfinite(v): raise APIError(400,'Número no válido.')
            elif isinstance(v,dict): todo.extend((part,depth+1) for pair in v.items() for part in pair)
            elif isinstance(v,list): todo.extend((part,depth+1) for part in v)
        return x
    def do_GET(self): self.run_request('GET')
    def do_POST(self): self.run_request('POST')
    def do_PUT(self): self.run_request('PUT')
    def run_request(self,method):
        try:
            self.host_check(); path=urlsplit(self.path).path
            if path.startswith('/api/'): self.api(method,path)
            elif method=='GET': self.static(path)
            else: raise APIError(405,'Método no permitido.')
        except APIError as e: self.reply(e.status,{'error':e.msg})
        except (BrokenPipeError,ConnectionResetError,socket.timeout): pass
        except Exception: self.reply(500,{'error':'Error interno. Los datos no confirmados deben exportarse antes de cerrar.'})
    def static(self,path):
        p=unquote(path).lstrip('/') or 'ABRIR_RITMO.html'; parts=Path(p).parts
        import laboratorio395
        lab_asset=p in ('laboratorio395.html','laboratorio395.js','laboratorio395-core.js') and laboratorio395.enabled(sys.modules[__name__])
        if ('..' in parts or not parts or (p not in ('ABRIR_RITMO.html','cuenta30.js','admin32.html','admin32.js','privacidad32.html','manifest.webmanifest','sw.js','pwa/mobile.css','pwa/client.js','pwa/import38.js','pwa/vault38.js','pwa/ui38.js','pwa/access38.css','pwa/landing38.css','presentacion38.html','pwa/assets.json','pwa/icon-192.png','pwa/icon-512.png','pwa/icon-maskable.png','pwa/apple-touch-icon.png','pwa/release39.js','pwa/release39.css','beta39.html','creditos39.html','soporte39.html','pwa/diferencia391.js','pwa/diferencia391.css','pwa/revision394.js','pwa/revision394.css','pwa/control397.js','pwa/control397.css','pwa/experience398.js','pwa/experience398.css','pwa/personal311.js','pwa/search312-core.js','pwa/search312.js','pwa/mobile313.css','licencias_repdb/LICENSE-DATA.md','licencias_repdb/ATTRIBUTION.md','LICENCIA_OPEN.txt') and p not in STATIC_ASSETS39 and not lab_asset)): raise APIError(404,'No encontrado.')
        f=(ROOT/p).resolve()
        if not f.is_relative_to(ROOT) or not f.is_file(): raise APIError(404,'No encontrado.')
        # Conditional transfer for immutable-in-this-release image assets.
        image=f.suffix.lower() in ('.png','.jpg','.jpeg','.gif','.webp','.svg'); tag=None
        if image:
            st=f.stat(); tag='"'+format(st.st_size,'x')+'-'+format(st.st_mtime_ns,'x')+'"'
            if self.headers.get('If-None-Match')==tag:
                self.send_response(304); self.send_header('ETag',tag); self.send_header('Cache-Control','public, max-age=86400'); self.end_headers(); return
        data=f.read_bytes(); self.send_response(200);
        if tag:self.send_header('ETag',tag)
        self.send_header('Content-Type','application/manifest+json' if f.suffix=='.webmanifest' else mimetypes.guess_type(f.name)[0] or 'application/octet-stream'); self.send_header('Vary','Accept-Encoding');
        if f.suffix in ('.html','.js','.json','.css','.webmanifest') and accepts_gzip(self.headers.get('Accept-Encoding','')):
            import gzip
            data=gzip.compress(data,compresslevel=3,mtime=0); self.send_header('Content-Encoding','gzip')
        self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','no-store' if f.suffix in ('.html','.js','.webmanifest','.json','.css') else 'public, max-age=86400'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('X-Frame-Options','DENY'); self.send_header('Referrer-Policy','no-referrer'); self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' data: blob:; connect-src 'self'; worker-src 'self'; manifest-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"); self.end_headers(); self.wfile.write(data)
    def api(self,method,path):
        if method=='GET' and path=='/api/health': return self.reply(200,{'version':'3.9.13','mode':'private-beta' if PUBLIC_ORIGIN else 'local','encrypted_snapshots':bool(CIPHER)})
        import beta32
        if method=='GET' and path=='/api/beta': return self.reply(200,{'invite_required':beta32.INVITE_REQUIRED,'email_enabled':beta32.email_ready()})
        import laboratorio395
        if path.startswith('/api/lab395/') and not laboratorio395.enabled(sys.modules[__name__]): raise APIError(404,'No encontrado.')
        x=self.body() if method!='GET' else {}
        with connect() as c:
            if method=='POST' and path.startswith('/api/admin/'): return beta32.admin(self,c,path,x)
            if method=='POST' and path in ('/api/email/request','/api/email/reset'): return beta32.public(self,c,path,x)
            if path=='/api/register' and method=='POST':
                throttle('auth'); name=user_name(x.get('username')); p=valid_password(x.get('password')); salt=secrets.token_hex(16); owner=secrets.token_hex(16); recovery=secrets.token_urlsafe(24)
                beta32.consume_invite(c,x.get('invite'))
                try: c.execute('INSERT INTO users VALUES(?,?,?,?,?,?)',(owner,name,salt,password_hash(p,salt),digest(recovery),int(time.time())))
                except sqlite3.IntegrityError: raise APIError(409,'Ese usuario ya existe.')
                token=new_token(c,owner); c.commit(); return self.reply(201,{'id':owner,'username':name,'recovery':recovery},token)
            if path=='/api/login' and method=='POST':
                throttle('auth'); name=user_name(x.get('username')); row=c.execute('SELECT * FROM users WHERE username=?',(name,)).fetchone()
                if not row:
                    p=x.get('password'); password_hash(p if isinstance(p,str) and len(p)<=128 else 'invalid',DUMMY_SALT)
                    raise APIError(401,'Usuario o contraseña incorrectos.')
                if not check_password(x.get('password'),row): raise APIError(401,'Usuario o contraseña incorrectos.')
                token=new_token(c,row['id']); c.commit(); return self.reply(200,{'id':row['id'],'username':name},token)
            if path=='/api/reset' and method=='POST':
                throttle('auth'); name=user_name(x.get('username')); p=valid_password(x.get('password')); key=x.get('recovery'); row=c.execute('SELECT * FROM users WHERE username=?',(name,)).fetchone()
                if not row or not isinstance(key,str) or not hmac.compare_digest(digest(key),row['recovery']): raise APIError(401,'Usuario o código de recuperación incorrectos.')
                salt=secrets.token_hex(16); recovery=secrets.token_urlsafe(24); c.execute('UPDATE users SET salt=?,password=?,recovery=? WHERE id=?',(salt,password_hash(p,salt),digest(recovery),row['id'])); c.execute('DELETE FROM sessions WHERE owner=?',(row['id'],)); c.execute('DELETE FROM codes32 WHERE owner=?',(row['id'],)); c.commit(); return self.reply(200,{'recovery':recovery},'')
            if path=='/api/me' and method=='GET':
                u=self.owner(c,False); return self.reply(200,{'id':u['id'],'username':u['username']})
            u=self.owner(c); owner=u['id']
            if path.startswith('/api/lab395/'): return laboratorio395.route(sys.modules[__name__],self,c,method,path,x,u)
            if method=='POST' and (path.startswith('/api/email/') or path=='/api/reports/submit'): return beta32.account(self,c,path,x,u)
            if path=='/api/state' and method=='GET':
                row=c.execute('SELECT * FROM snapshots WHERE owner=?',(owner,)).fetchone(); return self.reply(200,{'revision':row['revision'] if row else 0,'data':json.loads(decode_data(owner,row['data'])) if row else None,'updated':row['updated'] if row else None})
            if path=='/api/state' and method=='PUT':
                revision=x.get('revision'); raw=validate_snapshot(x.get('data'))
                if type(revision) is not int or revision<0: raise APIError(400,'Revisión no válida.')
                c.execute('BEGIN IMMEDIATE'); row=c.execute('SELECT revision,data FROM snapshots WHERE owner=?',(owner,)).fetchone(); current=row['revision'] if row else 0
                if current!=revision:
                    # Retry after an interrupted acknowledgement: accept only the exact existing snapshot,
                    # never overwrite or merge it. Existing clients retain strict revision semantics.
                    if x.get('retry39') is True and row and current==revision+1 and json.dumps(json.loads(decode_data(owner,row['data'])),sort_keys=True,ensure_ascii=False)==json.dumps(x['data'],sort_keys=True,ensure_ascii=False):
                        c.commit(); return self.reply(200,{'revision':current,'replayed':True})
                    raise APIError(409,'Hay una versión más reciente. Exporta tus cambios antes de cargarla.')
                validate_limits(x['data'],json.loads(decode_data(owner,row['data'])) if row else None)
                now=int(time.time()); c.execute('INSERT INTO snapshots VALUES(?,?,?,?) ON CONFLICT(owner) DO UPDATE SET revision=excluded.revision,data=excluded.data,updated=excluded.updated',(owner,current+1,encode_data(owner,raw),now)); c.commit(); return self.reply(200,{'revision':current+1,'updated':now})
            if path=='/api/logout' and method=='POST':
                c.execute('DELETE FROM sessions WHERE token=?',(digest(self.token()),)); c.commit(); return self.reply(200,{'ok':True},'')
            if path=='/api/delete' and method=='POST':
                throttle('auth')
                if not check_password(x.get('password'),u): raise APIError(401,'Contraseña incorrecta.')
                c.execute('DELETE FROM reports32 WHERE owner=?',(owner,)); c.execute('DELETE FROM users WHERE id=?',(owner,)); c.commit(); return self.reply(200,{'ok':True},'')
            raise APIError(404,'No encontrado.')

class BoundedHTTPServer(ThreadingHTTPServer):
    request_queue_size=32
    daemon_threads=True
    def __init__(self,*args):
        self.slots=threading.BoundedSemaphore(16); super().__init__(*args)
    def process_request(self,request,address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request); return
        try: super().process_request(request,address)
        except Exception: self.slots.release(); raise
    def process_request_thread(self,request,address):
        try: super().process_request_thread(request,address)
        finally: self.slots.release()

def serve(port=8765,open_browser=True):
    init(); server=BoundedHTTPServer(('0.0.0.0' if PUBLIC_ORIGIN else '127.0.0.1',port),Handler); url=(PUBLIC_ORIGIN or f'http://127.0.0.1:{server.server_port}')+'/ABRIR_RITMO.html'; print('RITMO 3.9.13 — '+url+'\nBeta privada tras proxy.' if PUBLIC_ORIGIN else 'RITMO 3.9.13 — '+url+'\nDeja abierta esta ventana. Ctrl+C para terminar. Servidor local.',flush=True)
    if PUBLIC_ORIGIN: open_browser=False
    if open_browser:
        import webbrowser; webbrowser.open(url)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
if __name__=='__main__': serve()
